-- =============================================================
-- POE 策略收益分析系统 数据库建表脚本
-- 数据库：PostgreSQL
-- 说明：对应 backend/app/core/models.py 全部 9 张表
--       表注释用 COMMENT ON TABLE，列注释用 COMMENT ON COLUMN（navicat 可查看）
--       字段行尾 -- 为冗余注释，方便人直接阅读建表语句
-- 执行：psql -f release/sql/schema.sql
-- =============================================================

-- -------------------------------------------------------------
-- 1. strategies 策略表
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS strategies (
    id            SERIAL PRIMARY KEY,                     -- 主键
    strategy_uuid VARCHAR(32) NOT NULL UNIQUE,             -- 对外业务标识，关联 strategy_items.strategy_uuid
    name          VARCHAR(100) NOT NULL UNIQUE,            -- 策略名称（业务主键）
    category      VARCHAR(50) NOT NULL,                    -- 策略分类，如 Boss策略/刷图策略
    description   TEXT,                                    -- 策略描述
    author        VARCHAR(50),                             -- 作者
    wiki_url      VARCHAR(500),                            -- 参考 wiki 链接
    created_at    TIMESTAMP NOT NULL DEFAULT now(),        -- 创建时间
    updated_at    TIMESTAMP NOT NULL DEFAULT now()         -- 更新时间
);
COMMENT ON TABLE strategies IS '策略表';
COMMENT ON COLUMN strategies.strategy_uuid IS '对外业务标识，关联 strategy_items.strategy_uuid';
COMMENT ON COLUMN strategies.name IS '策略名称（业务主键）';
COMMENT ON COLUMN strategies.category IS '策略分类，如 Boss策略/刷图策略';
COMMENT ON COLUMN strategies.description IS '策略描述';
COMMENT ON COLUMN strategies.author IS '作者';
COMMENT ON COLUMN strategies.wiki_url IS '参考 wiki 链接';
COMMENT ON COLUMN strategies.created_at IS '创建时间';
COMMENT ON COLUMN strategies.updated_at IS '更新时间';

-- -------------------------------------------------------------
-- 2. strategy_items 策略物品表（去冗余：仅存 item_uuid + 数量/收支）
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS strategy_items (
    id                  SERIAL PRIMARY KEY,                        -- 主键
    strategy_uuid       VARCHAR(32) NOT NULL,                      -- 关联 strategies.strategy_uuid
    item_uuid           VARCHAR(32) NOT NULL,                      -- 关联 items.item_uuid（从物品库选择）
    quantity            DOUBLE PRECISION NOT NULL DEFAULT 0,       -- 数量（支出为数量；收入为数量或掉率）
    quantity_is_percent BOOLEAN NOT NULL DEFAULT FALSE,            -- 数量是否为百分比（收入掉率）
    is_input            BOOLEAN NOT NULL DEFAULT FALSE,            -- true=支出(成本) / false=收入
    created_at          TIMESTAMP NOT NULL DEFAULT now(),          -- 创建时间
    updated_at          TIMESTAMP NOT NULL DEFAULT now()           -- 更新时间
);
COMMENT ON TABLE strategy_items IS '策略物品关联表（去冗余，展示时 join items）';
COMMENT ON COLUMN strategy_items.strategy_uuid IS '关联 strategies.strategy_uuid';
COMMENT ON COLUMN strategy_items.item_uuid IS '关联 items.item_uuid（从物品库选择）';
COMMENT ON COLUMN strategy_items.quantity IS '数量（支出为数量；收入为数量或掉率）';
COMMENT ON COLUMN strategy_items.quantity_is_percent IS '数量是否为百分比（收入掉率）';
COMMENT ON COLUMN strategy_items.is_input IS 'true=支出(成本) / false=收入';
COMMENT ON COLUMN strategy_items.created_at IS '创建时间';
COMMENT ON COLUMN strategy_items.updated_at IS '更新时间';
CREATE INDEX IF NOT EXISTS idx_strategy_items_strategy ON strategy_items (strategy_uuid);
CREATE INDEX IF NOT EXISTS idx_strategy_items_item ON strategy_items (item_uuid);

-- -------------------------------------------------------------
-- 3. price_history 价格历史表
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS price_history (
    id               SERIAL PRIMARY KEY,                          -- 主键
    item_uuid        VARCHAR(32),                                 -- 关联 items.item_uuid，用于按物品查询
    item_name_en     VARCHAR(200) NOT NULL,                       -- 物品英文名（poe.ninja 匹配 key）
    item_name_cn     VARCHAR(200),                                -- 物品中文名（展示）
    server           VARCHAR(20) NOT NULL DEFAULT 'en',           -- 服务器：en=国际服 / cn=国服
    league           VARCHAR(50) NOT NULL,                        -- 所在联盟（league）
    price_chaos      DOUBLE PRECISION NOT NULL,                   -- 混沌石价格
    price_divine     DOUBLE PRECISION NOT NULL,                   -- 神圣石价格
    chaos_per_divine DOUBLE PRECISION NOT NULL,                   -- 1 神圣 = ? 混沌（汇率快照）
    recorded_at      TIMESTAMP NOT NULL DEFAULT now()             -- 记录时间（即该物品最近同步时间）
);
COMMENT ON TABLE price_history IS '价格历史表';
COMMENT ON COLUMN price_history.item_uuid IS '关联 items.item_uuid，用于按物品查询';
COMMENT ON COLUMN price_history.item_name_en IS '物品英文名（poe.ninja 匹配 key）';
COMMENT ON COLUMN price_history.item_name_cn IS '物品中文名（展示）';
COMMENT ON COLUMN price_history.server IS '服务器：en=国际服 / cn=国服';
COMMENT ON COLUMN price_history.league IS '所在联盟（league）';
COMMENT ON COLUMN price_history.price_chaos IS '混沌石价格';
COMMENT ON COLUMN price_history.price_divine IS '神圣石价格';
COMMENT ON COLUMN price_history.chaos_per_divine IS '1 神圣 = ? 混沌（汇率快照）';
COMMENT ON COLUMN price_history.recorded_at IS '记录时间（即该物品最近同步时间）';
CREATE INDEX IF NOT EXISTS idx_price_item_server_league_time
    ON price_history (item_name_en, server, league, recorded_at);

-- -------------------------------------------------------------
-- 4. item_aliases 物品名称映射表
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS item_aliases (
    id           SERIAL PRIMARY KEY,                -- 主键
    item_name_en VARCHAR(200) NOT NULL,             -- 物品英文名
    alias        VARCHAR(200) NOT NULL,             -- 别名
    server       VARCHAR(20)                        -- 服务器（en/cn），空=通用
);
COMMENT ON TABLE item_aliases IS '物品名称映射表';
COMMENT ON COLUMN item_aliases.item_name_en IS '物品英文名';
COMMENT ON COLUMN item_aliases.alias IS '别名';
COMMENT ON COLUMN item_aliases.server IS '服务器（en/cn），空=通用';
CREATE INDEX IF NOT EXISTS idx_alias_name_server ON item_aliases (item_name_en, server);

-- -------------------------------------------------------------
-- 5. divine_rates 汇率表
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS divine_rates (
    id               SERIAL PRIMARY KEY,                          -- 主键
    server           VARCHAR(20) NOT NULL DEFAULT 'en',           -- 服务器：en=国际服 / cn=国服
    league           VARCHAR(50) NOT NULL,                        -- 所在联盟
    chaos_per_divine DOUBLE PRECISION NOT NULL,                   -- 1 神圣 = ? 混沌
    recorded_at      TIMESTAMP NOT NULL DEFAULT now()             -- 记录时间
);
COMMENT ON TABLE divine_rates IS '神圣石汇率表';
COMMENT ON COLUMN divine_rates.server IS '服务器：en=国际服 / cn=国服';
COMMENT ON COLUMN divine_rates.league IS '所在联盟';
COMMENT ON COLUMN divine_rates.chaos_per_divine IS '1 神圣 = ? 混沌';
COMMENT ON COLUMN divine_rates.recorded_at IS '记录时间';
CREATE INDEX IF NOT EXISTS idx_rate_server_league_time
    ON divine_rates (server, league, recorded_at);

-- -------------------------------------------------------------
-- 6. item_drops 物品掉率来源表（多路径，boss 来源有掉率）
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS item_drops (
    id                   SERIAL PRIMARY KEY,                          -- 主键
    item_uuid            VARCHAR(32) NOT NULL,                        -- 关联 items.item_uuid
    drop_source          VARCHAR(20) NOT NULL DEFAULT 'boss',         -- 掉落来源类型：boss/world/map/craft
    boss_uuid            VARCHAR(32),                                 -- 关联 bosses.boss_uuid，drop_source=boss 时填
    drop_rate            DOUBLE PRECISION,                            -- 掉率百分比，空=未知（仅 boss 来源有值）
    drop_rate_confidence VARCHAR(20),                                 -- 掉率置信度：exact/estimate/unknown
    drop_item_level      INTEGER,                                     -- 掉落物基底等级 iLvl（可选）
    note                 VARCHAR(200),                                -- 备注
    updated_at           TIMESTAMP NOT NULL DEFAULT now()             -- 更新时间
);
COMMENT ON TABLE item_drops IS '物品掉率来源表（支持多路径掉落）';
COMMENT ON COLUMN item_drops.item_uuid IS '关联 items.item_uuid';
COMMENT ON COLUMN item_drops.drop_source IS '掉落来源类型：boss/world/map/craft';
COMMENT ON COLUMN item_drops.boss_uuid IS '关联 bosses.boss_uuid，drop_source=boss 时填';
COMMENT ON COLUMN item_drops.drop_rate IS '掉率百分比，空=未知（仅 boss 来源有值）';
COMMENT ON COLUMN item_drops.drop_rate_confidence IS '掉率置信度：exact/estimate/unknown';
COMMENT ON COLUMN item_drops.drop_item_level IS '掉落物基底等级 iLvl（可选）';
COMMENT ON COLUMN item_drops.note IS '备注';
COMMENT ON COLUMN item_drops.updated_at IS '更新时间';
CREATE INDEX IF NOT EXISTS idx_drop_item ON item_drops (item_uuid);
CREATE INDEX IF NOT EXISTS idx_drop_boss ON item_drops (boss_uuid);

-- -------------------------------------------------------------
-- 7. items 物品库表（含分服同步时间）
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS items (
    id                SERIAL PRIMARY KEY,                        -- 主键
    item_uuid         VARCHAR(32) NOT NULL UNIQUE,               -- 对外业务标识（32位 hex）
    name_en           VARCHAR(200) NOT NULL UNIQUE,              -- 物品英文名（poe.ninja 精确匹配 key）
    name_cn           VARCHAR(200),                              -- 物品中文名（页面展示）
    item_type_en      VARCHAR(50),                               -- poe.ninja 物品类型英文，如 SkillGem/Fragment
    item_type_cn      VARCHAR(50),                               -- 物品类型中文，如 技能宝石/碎片
    category          VARCHAR(20),                               -- 分类：currency / item，由 item_type_en 推导
    base_type         VARCHAR(200),                              -- 基底类型
    variant           VARCHAR(100),                              -- 变体标识（多变体传奇）
    gem_level         INTEGER,                                   -- 宝石等级
    gem_quality       INTEGER,                                   -- 宝石品质
    corrupted         BOOLEAN,                                   -- 是否腐化
    icon_url          VARCHAR(500),                              -- 图标 URL
    details_id        VARCHAR(100),                              -- poe.ninja 详情页 slug
    last_sync_time_en TIMESTAMP,                                 -- 国际服(en)最近成功同步时间
    last_sync_time_cn TIMESTAMP,                                 -- 国服(cn)最近成功同步时间（预留）
    price_chaos_en    DOUBLE PRECISION,                          -- 国际服(en)最新混沌石价格
    price_divine_en   DOUBLE PRECISION,                          -- 国际服(en)最新神圣石价格
    price_chaos_cn    DOUBLE PRECISION,                          -- 国服(cn)最新混沌石价格
    price_divine_cn   DOUBLE PRECISION,                          -- 国服(cn)最新神圣石价格
    updated_at        TIMESTAMP NOT NULL DEFAULT now()           -- 更新时间
);
COMMENT ON TABLE items IS '物品库表';
COMMENT ON COLUMN items.item_uuid IS '对外业务标识（32位 hex）';
COMMENT ON COLUMN items.name_en IS '物品英文名（poe.ninja 精确匹配 key）';
COMMENT ON COLUMN items.name_cn IS '物品中文名（页面展示）';
COMMENT ON COLUMN items.item_type_en IS 'poe.ninja 物品类型英文，如 SkillGem/Fragment';
COMMENT ON COLUMN items.item_type_cn IS '物品类型中文，如 技能宝石/碎片';
COMMENT ON COLUMN items.category IS '分类：currency / item，由 item_type_en 推导';
COMMENT ON COLUMN items.base_type IS '基底类型';
COMMENT ON COLUMN items.variant IS '变体标识（多变体传奇）';
COMMENT ON COLUMN items.gem_level IS '宝石等级';
COMMENT ON COLUMN items.gem_quality IS '宝石品质';
COMMENT ON COLUMN items.corrupted IS '是否腐化';
COMMENT ON COLUMN items.icon_url IS '图标 URL';
COMMENT ON COLUMN items.details_id IS 'poe.ninja 详情页 slug';
COMMENT ON COLUMN items.last_sync_time_en IS '国际服(en)最近成功同步时间';
COMMENT ON COLUMN items.last_sync_time_cn IS '国服(cn)最近成功同步时间（预留）';
COMMENT ON COLUMN items.price_chaos_en IS '国际服(en)最新混沌石价格';
COMMENT ON COLUMN items.price_divine_en IS '国际服(en)最新神圣石价格';
COMMENT ON COLUMN items.price_chaos_cn IS '国服(cn)最新混沌石价格';
COMMENT ON COLUMN items.price_divine_cn IS '国服(cn)最新神圣石价格';
COMMENT ON COLUMN items.updated_at IS '更新时间';
CREATE INDEX IF NOT EXISTS idx_item_name_en ON items (name_en);
CREATE INDEX IF NOT EXISTS idx_item_name_cn ON items (name_cn);

-- -------------------------------------------------------------
-- 8. bosses Boss 库表（每条 = 一个具体难度）
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bosses (
    id          SERIAL PRIMARY KEY,                       -- 主键
    boss_uuid   VARCHAR(32) NOT NULL UNIQUE,              -- 对外业务标识（32位 hex）
    name        VARCHAR(100) NOT NULL UNIQUE,             -- Boss 名称（含难度，如"贤主 84"）
    name_en     VARCHAR(100),                             -- Boss 英文名
    zone        VARCHAR(100),                             -- 所在区域
    description TEXT,                                     -- 描述
    icon_url    VARCHAR(500),                             -- 图标 URL
    source_url  VARCHAR(500),                             -- 数据来源 URL
    created_at  TIMESTAMP NOT NULL DEFAULT now(),         -- 创建时间
    updated_at  TIMESTAMP NOT NULL DEFAULT now()          -- 更新时间
);
COMMENT ON TABLE bosses IS 'Boss 库表（每条记录=一个具体难度）';
COMMENT ON COLUMN bosses.boss_uuid IS '对外业务标识（32位 hex）';
COMMENT ON COLUMN bosses.name IS 'Boss 名称（含难度，如"贤主 84"）';
COMMENT ON COLUMN bosses.name_en IS 'Boss 英文名';
COMMENT ON COLUMN bosses.zone IS '所在区域';
COMMENT ON COLUMN bosses.description IS '描述';
COMMENT ON COLUMN bosses.icon_url IS '图标 URL';
COMMENT ON COLUMN bosses.source_url IS '数据来源 URL';
COMMENT ON COLUMN bosses.created_at IS '创建时间';
COMMENT ON COLUMN bosses.updated_at IS '更新时间';

-- -------------------------------------------------------------
-- 9. app_settings 应用配置表（key-value）
-- -------------------------------------------------------------
CREATE TABLE IF NOT EXISTS app_settings (
    id         SERIAL PRIMARY KEY,                        -- 主键
    key        VARCHAR(100) NOT NULL UNIQUE,              -- 配置键，如 price_sync_enabled
    value      VARCHAR(500) NOT NULL,                     -- 配置值
    updated_at TIMESTAMP NOT NULL DEFAULT now()           -- 更新时间
);
COMMENT ON TABLE app_settings IS '应用配置表（key-value，运行时配置）';
COMMENT ON COLUMN app_settings.key IS '配置键，如 price_sync_enabled';
COMMENT ON COLUMN app_settings.value IS '配置值';
COMMENT ON COLUMN app_settings.updated_at IS '更新时间';
