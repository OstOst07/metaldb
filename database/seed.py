import sqlite3

conn = sqlite3.connect("../metaldb.db")
cursor = conn.cursor()

with open("seed.sql", "r", encoding="utf-8") as f:
    cursor.executescript(f.read())

conn.commit()
conn.close()

print("✅ Database seeded successfully")