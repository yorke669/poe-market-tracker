"""导入中英文对照表数据。

解析 backend/config/zh-rCN 目录下的所有 CSV 文件，导入到 zh_en_mappings 表。
"""
import csv
import sys
from pathlib import Path

# 添加 backend 目录到 Python 路径
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.models import Base, ZhEnMapping


def parse_csv_file(csv_path: Path) -> list[dict]:
    """解析单个 CSV 文件，返回键值对列表。

    处理特殊情况：
    - 值可能包含引号
    - 值可能包含逗号（在引号内）
    - 空行跳过
    """
    mappings = []
    
    with open(csv_path, "r", encoding="utf-8") as f:
        # 使用 csv.reader 处理引号和逗号
        reader = csv.reader(f)
        
        for row in reader:
            if not row or len(row) < 2:
                # 跳过空行或格式不正确的行
                continue
            
            key_en = row[0].strip()
            value_cn = row[1].strip() if len(row) > 1 else ""
            
            # 跳过空键或空值
            if not key_en or not value_cn:
                continue
            
            mappings.append({
                "source_file": csv_path.name,
                "key_en": key_en,
                "value_cn": value_cn,
            })
    
    return mappings


def import_all_csv_files():
    """导入所有 CSV 文件到数据库。"""
    # CSV 文件目录
    csv_dir = backend_dir / "config" / "zh-rCN"
    
    if not csv_dir.exists():
        print(f"错误：目录不存在 {csv_dir}")
        return
    
    # 获取所有 CSV 文件
    csv_files = sorted(csv_dir.glob("*.csv"))
    
    if not csv_files:
        print(f"警告：目录中没有找到 CSV 文件 {csv_dir}")
        return
    
    print(f"找到 {len(csv_files)} 个 CSV 文件")
    
    # 创建数据库连接
    engine = create_engine(settings.database.url, echo=False)
    Session = sessionmaker(bind=engine)
    
    # 创建表（如果不存在）
    Base.metadata.create_all(engine)
    
    # 统计信息
    total_files = 0
    total_records = 0
    
    with Session() as session:
        for csv_file in csv_files:
            try:
                print(f"正在处理: {csv_file.name}")
                
                # 解析 CSV 文件
                mappings = parse_csv_file(csv_file)
                
                if not mappings:
                    print(f"  跳过（无有效数据）")
                    continue
                
                # 批量插入
                for mapping in mappings:
                    # 检查是否已存在（避免重复）
                    existing = session.query(ZhEnMapping).filter_by(
                        source_file=mapping["source_file"],
                        key_en=mapping["key_en"]
                    ).first()
                    
                    if existing:
                        # 更新现有记录
                        existing.value_cn = mapping["value_cn"]
                    else:
                        # 插入新记录
                        record = ZhEnMapping(**mapping)
                        session.add(record)
                
                session.commit()
                
                total_files += 1
                total_records += len(mappings)
                print(f"  导入 {len(mappings)} 条记录")
                
            except Exception as e:
                print(f"  错误: {e}")
                session.rollback()
                continue
    
    print(f"\n导入完成：")
    print(f"  成功处理文件: {total_files}/{len(csv_files)}")
    print(f"  总记录数: {total_records}")


if __name__ == "__main__":
    import_all_csv_files()