"""Create a tiny SQLite database of fake orders for the demo."""
import sqlite3
import random
from datetime import date, timedelta

db = sqlite3.connect("demo.db")
db.executescript("""
DROP TABLE IF EXISTS orders;
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer TEXT NOT NULL,
    total REAL NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
""")
names = ["Acme", "Globex", "Initech", "Umbrella", "Soylent", "Hooli"]
statuses = ["paid", "pending", "refunded"]
rows = []
for i in range(1, 51):
    d = date.today() - timedelta(days=random.randint(0, 30))
    rows.append((i, random.choice(names), round(random.uniform(20, 500), 2),
                 random.choice(statuses), d.isoformat()))
db.executemany("INSERT INTO orders VALUES (?,?,?,?,?)", rows)
db.commit()
db.close()
print("demo.db created with 50 fake orders")
