"""
初始化字典数据到数据库
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.logger import logger


def init_dictionaries():
    """初始化字典数据"""
    try:
        # 创建数据库连接
        engine = create_engine(settings.DATABASE_URL)
        
        # 读取 SQL 文件
        sql_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "database",
            "init_dictionaries.sql"
        )
        
        if not os.path.exists(sql_file):
            logger.error(f"SQL 文件不存在: {sql_file}")
            return False
        
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割 SQL 语句（按分号分割，但忽略注释中的分号）
        statements = []
        current_statement = []
        in_comment = False
        
        for line in sql_content.split('\n'):
            stripped = line.strip()
            
            # 跳过空行
            if not stripped:
                continue
            
            # 跳过注释行
            if stripped.startswith('--'):
                continue
            
            # 处理多行注释
            if '/*' in stripped:
                in_comment = True
            if '*/' in stripped:
                in_comment = False
                continue
            
            if in_comment:
                continue
            
            current_statement.append(line)
            
            # 如果行以分号结尾，表示一个完整的语句
            if stripped.endswith(';'):
                statement = '\n'.join(current_statement)
                if statement.strip():
                    statements.append(statement)
                current_statement = []
        
        # 执行 SQL 语句
        with engine.connect() as conn:
            for i, statement in enumerate(statements):
                try:
                    # 跳过空语句
                    if not statement.strip():
                        continue
                    
                    # 执行语句
                    conn.execute(text(statement))
                    conn.commit()
                    
                    # 显示进度
                    if i % 10 == 0:
                        logger.info(f"已执行 {i}/{len(statements)} 条语句")
                
                except Exception as e:
                    # 如果是重复键错误，忽略（数据已存在）
                    if "Duplicate entry" in str(e) or "UNIQUE constraint" in str(e):
                        logger.warning(f"数据已存在，跳过: {str(e)[:100]}")
                        continue
                    else:
                        logger.error(f"执行 SQL 失败: {str(e)}")
                        logger.error(f"语句: {statement[:200]}")
                        raise
        
        logger.info("✓ 字典数据初始化完成")
        
        # 统计数据
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT category, COUNT(*) as count
                FROM dictionaries
                GROUP BY category
                ORDER BY category
            """))
            
            print("\n字典数据统计:")
            print("-" * 50)
            total = 0
            for row in result:
                print(f"  {row[0]:<20} {row[1]:>5} 条")
                total += row[1]
            print("-" * 50)
            print(f"  总计{' ' * 15} {total:>5} 条")
            print()
        
        return True
        
    except Exception as e:
        logger.error(f"初始化字典数据失败: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("初始化行情命名词典数据")
    print("=" * 60)
    print()
    
    success = init_dictionaries()
    
    if success:
        print("\n✓ 初始化成功!")
        sys.exit(0)
    else:
        print("\n✗ 初始化失败!")
        sys.exit(1)
