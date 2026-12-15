import sqlite3,sys
from pathlib import Path
from datetime import date,timedelta

path=Path(sys.argv[1]) / "书店库存.sqlite"
with sqlite3.connect(path) as db:
    db.executescript("""
    CREATE TABLE books (id INTEGER PRIMARY KEY, 书名 TEXT NOT NULL, 作者 TEXT, 分类 TEXT, 定价 REAL, 库存 INTEGER, 上架日期 DATE);
    CREATE TABLE categories (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE order_items (id INTEGER PRIMARY KEY, amount REAL);
    CREATE TABLE orders (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE publishers (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE stores (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE suppliers (id INTEGER PRIMARY KEY, name TEXT);
    CREATE TABLE "退货 记录" (id INTEGER PRIMARY KEY, note TEXT);
    CREATE VIEW low_stock AS SELECT * FROM books WHERE 库存<10;
    CREATE VIEW inventory_summary AS SELECT 分类, SUM(库存) AS 库存 FROM books GROUP BY 分类;
    INSERT INTO "退货 记录" VALUES (1,'<img src=x onerror=alert(1)>'),(2,'=SUM(1,2)'),(3,NULL),(4,'');
    """)
    titles=[
        ('长安的荔枝','马伯庸','小说',45.0),('小王子','圣埃克苏佩里','文学',32.0),('人类简史','尤瓦尔·赫拉利','历史',68.0),
        ('置身事内','兰小欢','经济',65.0),('设计中的设计','原研哉','设计',59.8),('月亮与六便士','毛姆','小说',39.8),
        ('江城','彼得·海斯勒','纪实',52.0),('时间简史','史蒂芬·霍金','科普',45.0),('活着','余华','文学',28.0),
        ('艺术的故事','贡布里希','艺术',280.0),('万物有灵且美','吉米·哈利','随笔',46.5),('未来简史','尤瓦尔·赫拉利','历史',79.0),
        ('平凡的世界','路遥','小说',108.0),('瓦尔登湖','梭罗','随笔',42.0),('美的历程','李泽厚','艺术',49.0),
        ('乡土中国','费孝通','社会学',25.0),('百年孤独','加西亚·马尔克斯','小说',55.0)]
    for i in range(1235):
        title,author,kind,price=titles[i%len(titles)]
        db.execute("insert into books values(?,?,?,?,?,?,?)",(1001+i, title if i<17 else title+' · '+str(i//17+1), author,kind,price,(i*29+36)%97,(date(2026,12,9)-timedelta(days=i//2)).isoformat()))
db.close()
