# test_navicat.py
from database import DatabaseManager

def test_navicat_setup():
    print("测试 Navicat 数据库设置...")
    
    db = DatabaseManager()
    
    # 测试连接
    conn = db.connect()
    if conn:
        print("✅ Navicat 数据库连接成功")
        conn.close()
    else:
        print("❌ 连接失败")
        return
    
    # 测试表和数据
    tags = db.get_all_algorithm_tags()
    print(f"✅ 找到 {len(tags)} 个算法标签")
    
    # 显示前5个标签作为示例
    for i, tag in enumerate(tags[:5]):
        print(f"   {i+1}. {tag.tag_name} - {tag.description}")

if __name__ == "__main__":
    test_navicat_setup()