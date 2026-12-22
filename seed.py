"""Create a tiny SQLite database of fake listings for the demo."""
import sqlite3
import random
from datetime import date, timedelta

db = sqlite3.connect("demo.db")
db.executescript("""
DROP TABLE IF EXISTS listings;
CREATE TABLE listings (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    category TEXT NOT NULL,
    score INTEGER,
    first_seen TEXT NOT NULL
);
""")
titles = [
    ("Shopify store tweaks", "Web apps"),
    ("Logo for a coffee brand", "Graphic design"),
    ("n8n automation for leads", "Web apps"),
    ("Social media graphics pack", "Social media"),
    ("WordPress bug fix", "Web apps"),
    ("Product photo retouching", "Graphic design"),
]
companies = ["Acme", "Globex", "Initech", "Umbrella", "Hooli"]
rows = []
for i in range(1, 41):
    title, cat = random.choice(titles)
    d = date.today() - timedelta(days=random.randint(0, 30))
    score = random.choice([None, 3, 4, 5, 6, 7, 8, 9])
    rows.append((i, title, random.choice(companies), cat, score, d.isoformat()))
db.executemany("INSERT INTO listings VALUES (?,?,?,?,?,?)", rows)
db.commit()
db.close()
print("demo.db created with 40 fake listings")
