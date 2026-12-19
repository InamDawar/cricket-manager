import sqlite3
conn = sqlite3.connect("cricket.db")
c = conn.cursor()
print("--- MATCHES COLUMNS ---")
for row in c.execute("PRAGMA table_info(matches)"):
    print(row)
print("--- MATCHES DATA ---")
for row in c.execute("SELECT * FROM matches"):
    print(row)
print("--- TEAMS DATA ---")
for row in c.execute("SELECT * FROM teams"):
    print(row)