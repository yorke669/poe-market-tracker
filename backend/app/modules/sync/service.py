"""同步管理模块服务层。

负责后台价格同步调度器（APScheduler）的管理，以及后台同步开关/周期的配置读写。
单物品/批量抓价逻辑在 price 模块（PriceService.sync_items）。
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.log import get_logger
from app.modules.sync.dao import AppSettingDao
from app.modules.sync.dto import SyncSettingsRsp

logger = get_logger(__name__)

# app_settings 键名
KEY_ENABLED = "price_sync_enabled"
KEY_INTERVAL = "price_sync_interval_seconds"

# 调度器作业 id
JOB_ID = "price_sync_background"

_scheduler = None


class SyncService:
    """后台同步调度与配置。"""

    @staticmethod
    def get_settings(session: Session) -> SyncSettingsRsp:
        """读取后台同步配置（开关 + 周期）。"""
        enabled = AppSettingDao.get_bool(session, KEY_ENABLED, default=False)
        interval = AppSettingDao.get_int(session, KEY_INTERVAL, default=3600)
        return SyncSettingsRsp(enabled=enabled, interval_seconds=interval)

    @staticmethod
    def _run_sync_job() -> None:
        """后台同步作业：遍历全部 items 同步价格（含限流）。"""
        from app.core.database import SessionLocal
        from app.modules.price.service import PriceService

        session = SessionLocal()
        try:
            rsp = PriceService.sync_items(session, server="en")
            session.commit()  # 显式提交，确保 price_history 与 last_sync_time 持久化
            logger.info(
                "后台定时同步完成: total=%s succeeded=%s skipped=%s failed=%s",
                rsp.get("total"), rsp.get("succeeded"),
                rsp.get("skipped"), rsp.get("failed"),
            )
        except Exception as exc:  # noqa: BLE001  调度器隔离单次异常
            session.rollback()
            logger.error("后台定时同步异常: %s", exc)
        finally:
            session.close()

    @staticmethod
    def apply_settings(session: Session, enabled: bool | None, interval_seconds: int | None) -> SyncSettingsRsp:
        """写入同步配置并即时应用到调度器。"""
        if interval_seconds is not None:
            AppSettingDao.set(session, KEY_INTERVAL, str(int(interval_seconds)))
        if enabled is not None:
            AppSettingDao.set(session, KEY_ENABLED, "1" if enabled else "0")
        session.flush()  # 确保立即读到最新值

        settings = SyncService.get_settings(session)
        SyncService._sync_scheduler(settings.enabled, settings.interval_seconds)
        return settings

    @staticmethod
    def _sync_scheduler(enabled: bool, interval_seconds: int) -> None:
        """按配置增删/调整后台同步作业。"""
        global _scheduler
        from apscheduler.schedulers.background import BackgroundScheduler

        if _scheduler is None:
            _scheduler = BackgroundScheduler(timezone="UTC")
            _scheduler.start()
            logger.info("APScheduler 已启动")

        if enabled:
            # 已存在则调整周期，否则新增
            job = _scheduler.get_job(JOB_ID)
            if job is not None and job.trigger.interval.total_seconds() != interval_seconds:
                _scheduler.reschedule_job(JOB_ID, trigger="interval", seconds=interval_seconds)
            elif job is None:
                _scheduler.add_job(
                    SyncService._run_sync_job,
                    trigger="interval",
                    seconds=interval_seconds,
                    id=JOB_ID,
                    replace_existing=True,
                    coalesce=True,
                    max_instances=1,
                )
                logger.info("后台定时同步已开启: interval=%s 秒", interval_seconds)
        else:
            job = _scheduler.get_job(JOB_ID)
            if job is not None:
                _scheduler.remove_job(JOB_ID)
                logger.info("后台定时同步已关闭")

    @staticmethod
    def start_on_boot(session: Session) -> None:
        """应用启动时按已保存配置启动后台同步。"""
        settings = SyncService.get_settings(session)
        if settings.enabled:
            SyncService._sync_scheduler(True, settings.interval_seconds)
            logger.info("启动时加载后台同步配置: enabled=True interval=%s 秒", settings.interval_seconds)
        else:
            logger.info("启动时后台同步未开启")
