import sqlite3
conn = sqlite3.connect("cricket.db")
c = conn.cursor()

columns = [
    ("team_id", "INTEGER DEFAULT 0"),
    ("runs_given", "INTEGER DEFAULT 0"),
    ("overs", "REAL DEFAULT 0"),
    ("balls_bowled", "INTEGER DEFAULT 0"),
    ("catches", "INTEGER DEFAULT 0"),
    ("stumpings", "INTEGER DEFAULT 0"),
]

for name, datatype in columns:
    try:
        c.execute(f"ALTER TABLE performance ADD COLUMN {name} {datatype}")
        print(f"{name} added")
    except Exception as e:
        print(f"{name} Already hai:", e)

conn.commit()
conn.close()
print("Done!")