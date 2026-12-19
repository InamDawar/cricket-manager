import sqlite3

DB_NAME = "cricket.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    # 1. TEAMS
    c.execute("""CREATE TABLE IF NOT EXISTS teams(
        team_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team_name TEXT,
        captain TEXT,
        coach TEXT,
        logo TEXT
    )""")

    # 2. PLAYERS
    c.execute("""CREATE TABLE IF NOT EXISTS players(
        player_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age INTEGER,
        role TEXT,
        team_id INTEGER,
        photo TEXT,
        batting_style TEXT,
        bowling_style TEXT,
        FOREIGN KEY(team_id) REFERENCES teams(team_id)
    )""")

    # 3. TOURNAMENTS
    c.execute("""CREATE TABLE IF NOT EXISTS tournaments(
        tour_id INTEGER PRIMARY KEY AUTOINCREMENT,
        tour_name TEXT,
        start_date TEXT,
        end_date TEXT,
        venue TEXT,
        tour_type TEXT
    )""")

    # 4. MATCHES
    c.execute("""CREATE TABLE IF NOT EXISTS matches(
        match_id INTEGER PRIMARY KEY AUTOINCREMENT,
        team1_id INTEGER,
        team2_id INTEGER,
        match_date TEXT,
        venue TEXT,
        tour_id INTEGER,
        team1_score TEXT DEFAULT '0/0',
        team2_score TEXT DEFAULT '0/0',
        result TEXT,
        FOREIGN KEY(team1_id) REFERENCES teams(team_id),
        FOREIGN KEY(team2_id) REFERENCES teams(team_id),
        FOREIGN KEY(tour_id) REFERENCES tournaments(tour_id)
    )""")

    # 5. PERFORMANCE
    c.execute("""CREATE TABLE IF NOT EXISTS performance(
        perf_id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER,
        player_id INTEGER,
        runs INTEGER DEFAULT 0,
        balls INTEGER DEFAULT 0,
        wickets INTEGER DEFAULT 0,
        catches INTEGER DEFAULT 0,
        stumpings INTEGER DEFAULT 0,
        FOREIGN KEY(match_id) REFERENCES matches(match_id) ON DELETE CASCADE,
        FOREIGN KEY(player_id) REFERENCES players(player_id) ON DELETE CASCADE
    )""")

    conn.commit()
    conn.close()
    print("Full Database Ready!")

if __name__ == "__main__":
    init_db()