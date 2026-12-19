from abc import ABC, abstractmethod
from database import get_db

# 1. ABSTRACTION
class Person(ABC):
    def __init__(self, name):
        self._name = name
    @abstractmethod
    def display(self): pass

# 2. INHERITANCE + ENCAPSULATION
class Player(Person):
    def __init__(self, name, age, role, team_id, photo=None, player_id=None):
        super().__init__(name)
        self._age = age
        self.role = role
        self.team_id = team_id
        self.photo = photo
        self.player_id = player_id

    def display(self):
        return f"{self._name} ({self.role}, {self._age})"

    def save(self):
        db = get_db()
        db.execute("INSERT INTO players(name,age,role,team_id,photo) VALUES (?,?,?,?,?)", (self._name, self._age, self.role, self.team_id, self.photo))
        db.commit()

    @staticmethod
    def all():
        db = get_db()
        rows = db.execute("""SELECT p.*, t.team_name FROM players p
            LEFT JOIN teams t ON p.team_id=t.team_id
            ORDER BY p.player_id DESC""").fetchall()
        return rows

    @staticmethod
    def delete(pid):
        db = get_db()
        db.execute("DELETE FROM players WHERE player_id=?", (pid,))
        db.commit()

# 3. POLYMORPHISM - Subclasses
class Batsman(Player):
    def __init__(self, name, age, team_id):
        super().__init__(name, age, "Batsman", team_id)
    def display(self): return f"🏏 Batsman: {self._name}"

class Bowler(Player):
    def __init__(self, name, age, team_id):
        super().__init__(name, age, "Bowler", team_id)
    def display(self): return f"🎯 Bowler: {self._name}"

class AllRounder(Player):
    def __init__(self, name, age, team_id):
        super().__init__(name, age, "All-Rounder", team_id)
    def display(self): return f"⭐ All-Rounder: {self._name}"

# 4. TEAM
class Team:
    def __init__(self, team_name, coach, city):
        self.team_name = team_name
        self.coach = coach
        self.city = city

    def save(self):
        db = get_db()
        db.execute("INSERT INTO teams(team_name,coach,city) VALUES (?,?,?)", (self.team_name, self.coach, self.city))
        db.commit()

    @staticmethod
    def all():
        db = get_db()
        rows = db.execute("SELECT * FROM teams ORDER BY team_id DESC").fetchall()
        return rows

    @staticmethod
    def delete(tid):
        db = get_db()
        db.execute("DELETE FROM teams WHERE team_id=?", (tid,))
        db.commit()

# 5. COACH
class Coach(Person):
    def __init__(self, name, exp):
        super().__init__(name)
        self.exp = exp
    def display(self): return f"🧢 Coach: {self._name} ({self.exp} yrs)"

# 6. TOURNAMENT
class Tournament:
    def __init__(self, name, start, end):
        self.name, self.start, self.end = name, start, end

    def save(self):
        db = get_db()
        db.execute("INSERT INTO tournaments(tour_name,start_date,end_date) VALUES (?,?,?)", (self.name, self.start, self.end))
        db.commit()

    @staticmethod
    def all():
        db = get_db()
        rows = db.execute("SELECT * FROM tournaments ORDER BY tour_id DESC").fetchall()
        return rows

    @staticmethod
    def delete(tid):
        db = get_db()
        db.execute("DELETE FROM tournaments WHERE tour_id=?", (tid,))
        db.commit()

# 7. MATCH
class Match:
    def __init__(self, t1, t2, date, venue, tour_id=None):
        self.t1, self.t2, self.date, self.venue, self.tour_id = t1, t2, date, venue, tour_id

    def save(self):
        db = get_db()
        db.execute("""INSERT INTO matches(team1_id,team2_id,match_date,venue,tour_id)
            VALUES (?,?,?,?,?)""", (self.t1, self.t2, self.date, self.venue, self.tour_id))
        db.commit()

    @staticmethod
    def all():
        db = get_db()
        rows = db.execute("""SELECT m.*, t1.team_name AS t1_name, t2.team_name AS t2_name, tr.tour_name
            FROM matches m
            LEFT JOIN teams t1 ON m.team1_id=t1.team_id
            LEFT JOIN teams t2 ON m.team2_id=t2.team_id
            LEFT JOIN tournaments tr ON m.tour_id=tr.tour_id
            ORDER BY m.match_id DESC""").fetchall()
        return rows

    @staticmethod
    def delete(mid):
        db = get_db()
        db.execute("DELETE FROM matches WHERE match_id=?", (mid,))
        db.commit()

# 8. PERFORMANCE
class Performance:
    def __init__(self, match_id, player_id, runs=0, balls=0, wickets=0, catches=0, stumpings=0):
        self.match_id = match_id
        self.player_id = player_id
        self.runs = runs
        self.balls = balls
        self.wickets = wickets
        self.catches = catches
        self.stumpings = stumpings

    def save(self):
        db = get_db()
        db.execute("INSERT INTO performance (match_id, player_id, runs, balls, wickets, catches, stumpings) VALUES (?,?,?,?,?,?,?)", (self.match_id, self.player_id, self.runs, self.balls, self.wickets, self.catches, self.stumpings))
        db.commit()

    @staticmethod
    def all():
        db = get_db()
        rows = db.execute("SELECT p.*, pl.name AS player_name, pl.role, t.team_name AS team_name, m.tour_id FROM performance p JOIN players pl ON p.player_id=pl.player_id JOIN matches m ON p.match_id=m.match_id JOIN teams t ON pl.team_id=t.team_id ORDER BY p.perf_id DESC").fetchall()
        return rows

    @staticmethod
    def delete(pid):
        db = get_db()
        db.execute("DELETE FROM performance WHERE perf_id=?", (pid,))
        db.commit()

# 9. SCORE CALCULATOR (Polymorphism)
class ScoreCalculator:
    def calculate(self, runs, wickets=0): return f"{runs}/{wickets}"
    def strike_rate(self, runs, balls): return round((runs/balls)*100, 2) if balls else 0

class T20Score(ScoreCalculator):
    def calculate(self, runs, wickets=0): return f"{runs}/{wickets} (T20)"

# 10. REPORT GENERATOR
class ReportGenerator:
    @staticmethod
    def top_batsmen():
        db = get_db()
        rows = db.execute("""SELECT p.name, t.team_name, p.photo, SUM(pf.runs) AS total_runs,
            SUM(pf.balls) AS balls, COUNT(pf.perf_id) AS innings,
            SUM(pf.wickets) AS total_wickets
            FROM performance pf
            JOIN players p ON pf.player_id=p.player_id
            LEFT JOIN teams t ON p.team_id=t.team_id
            WHERE LOWER(p.role) LIKE '%batsman%'
            GROUP BY pf.player_id ORDER BY total_runs DESC""").fetchall()
        return rows

    @staticmethod
    def top_bowlers():
        db = get_db()
        rows = db.execute("""SELECT p.name, t.team_name, p.photo, SUM(pf.wickets) AS total_wickets,
            SUM(pf.runs) AS total_runs,
            SUM(pf.balls) AS balls, ROUND(SUM(pf.balls)/6.0, 1) AS overs
            FROM performance pf
            JOIN players p ON pf.player_id=p.player_id
            LEFT JOIN teams t ON p.team_id=t.team_id
            WHERE LOWER(p.role) LIKE '%bowler%'
            GROUP BY pf.player_id ORDER BY total_wickets DESC""").fetchall()
        return rows

    @staticmethod
    def top_allrounders():
        db = get_db()
        rows = db.execute("""SELECT p.name, t.team_name, p.photo, SUM(pf.runs) AS total_runs, SUM(pf.wickets) AS total_wickets,
            SUM(pf.balls) AS balls, ROUND(SUM(pf.balls)/6.0, 1) AS overs
            FROM performance pf
            JOIN players p ON pf.player_id=p.player_id
            LEFT JOIN teams t ON p.team_id=t.team_id
            WHERE LOWER(p.role) LIKE '%all%'
            GROUP BY pf.player_id ORDER BY total_runs DESC""").fetchall()
        return rows

    @staticmethod
    def top_keepers():
        db = get_db()
        rows = db.execute("""SELECT p.name, t.team_name, p.photo, SUM(pf.runs) AS total_runs,
            SUM(pf.balls) AS balls,
            ROUND(SUM(pf.balls)/6.0, 1) AS overs,
            SUM(pf.wickets) AS total_wickets,
            SUM(pf.catches) AS total_catches,
            SUM(pf.stumpings) AS total_stumpings,
            ROUND(SUM(pf.runs)*100.0/SUM(pf.balls), 2) AS strike_rate
            FROM performance pf
            JOIN players p ON pf.player_id=p.player_id
            LEFT JOIN teams t ON p.team_id=t.team_id
            WHERE LOWER(p.role) LIKE '%keeper%'
            GROUP BY pf.player_id ORDER BY total_runs DESC""").fetchall()
        return rows