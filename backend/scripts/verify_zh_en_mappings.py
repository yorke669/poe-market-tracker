"""验证中英文对照表数据。"""
import sys
from pathlib import Path

# 添加 backend 目录到 Python 路径
backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from sqlalchemy import create_engine, func

from app.core.config import settings
from app.core.models import ZhEnMapping


def verify_data():
    """验证数据库中的数据。"""
    engine = create_engine(settings.database.url, echo=False)
    
    from sqlalchemy.orm import sessionmaker
    Session = sessionmaker(bind=engine)
    
    with Session() as session:
        # 统计总数
        total = session.query(func.count(ZhEnMapping.id)).scalar()
        print(f"总记录数: {total}")
        
        # 按文件统计
        print("\n按文件统计:")
        results = session.query(
            ZhEnMapping.source_file,
            func.count(ZhEnMapping.id).label("count")
        ).group_by(ZhEnMapping.source_file).order_by(ZhEnMapping.source_file).all()
        
        for file, count in results[:10]:  # 只显示前 10 个文件
            print(f"  {file}: {count} 条")
        
        if len(results) > 10:
            print(f"  ... (共 {len(results)} 个文件)")
        
        # 显示几个示例记录
        print("\n示例记录:")
        samples = session.query(ZhEnMapping).limit(5).all()
        for record in samples:
            print(f"  [{record.source_file}] {record.key_en[:50]}... -> {record.value_cn[:50]}...")


if __name__ == "__main__":
    verify_data()