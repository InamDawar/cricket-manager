import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, redirect, url_for, session, flash
from database import init_db, get_db
from models import (Player, Team, Tournament, Match, Performance, ReportGenerator)

app = Flask(__name__)
app.secret_key = "cricket_secret_key_2024"

with app.app_context():
    init_db()

def login_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first!", "error")
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        db = get_db()
        try:
            db.execute("INSERT INTO users(username,password) VALUES (?,?)",
                       (request.form["username"], request.form["password"]))
            db.commit()
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
        except:
            flash("Username already exists!", "error")
        finally:
            db.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=? AND password=?",
                          (request.form["username"], request.form["password"])).fetchone()
        db.close()
        if user:
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            flash("Logged in!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid username/password!", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html",
                           teams=len(Team.all()),
                           players=len(Player.all()),
                           matches=len(Match.all()),
                           tours=len(Tournament.all()))

# ---------- PLAYERS ----------
@app.route("/players", methods=["GET", "POST"])
@login_required
def players():
    if request.method == "POST":
        photo_file = request.files.get("photo")
        filename = None
        if photo_file and photo_file.filename != "":
            filename = secure_filename(photo_file.filename)
            os.makedirs("static/uploads", exist_ok=True)
            photo_file.save(os.path.join("static/uploads", filename))
        Player(request.form["name"], int(request.form["age"]), request.form["role"], request.form["team_id"], filename).save()
        flash("Player added!", "success")
        return redirect(url_for("players"))
    return render_template("players.html", players=Player.all(), teams=Team.all())

@app.route("/players/delete/<int:pid>")
@login_required
def delete_player(pid):
    Player.delete(pid)
    return redirect(url_for("players"))

# ---------- TEAMS ----------
@app.route("/teams", methods=["GET", "POST"])
@login_required
def teams():
    if request.method == "POST":
        Team(request.form["team_name"], request.form["coach"], request.form["city"]).save()
        flash("Team added!", "success")
        return redirect(url_for("teams"))
    return render_template("teams.html", teams=Team.all())

@app.route("/teams/delete/<int:tid>")
@login_required
def delete_team(tid):
    Team.delete(tid)
    return redirect(url_for("teams"))

# ---------- TOURNAMENTS ----------
@app.route("/tournaments", methods=["GET", "POST"])
@login_required
def tournaments():
    if request.method == "POST":
        Tournament(request.form["tour_name"], request.form["start_date"], request.form["end_date"]).save()
        flash("Tournament created!", "success")
        return redirect(url_for("tournaments"))
    return render_template("tournaments.html", tournaments=Tournament.all())

@app.route("/tournaments/delete/<int:tid>")
@login_required
def delete_tournament(tid):
    Tournament.delete(tid)
    return redirect(url_for("tournaments"))

# ---------- MATCHES ----------
@app.route("/matches", methods=["GET", "POST"])
@login_required
def matches():
    if request.method == "POST":
        Match(request.form["team1_id"], request.form["team2_id"],
              request.form["match_date"], request.form["venue"],
              request.form.get("tour_id") or None).save()
        flash("Match scheduled!", "success")
        return redirect(url_for("matches"))
    return render_template("matches.html", matches=Match.all(),
                           teams=Team.all(), tournaments=Tournament.all())

@app.route("/matches/delete/<int:mid>")
@login_required
def delete_match(mid):
    Match.delete(mid)
    return redirect(url_for("matches"))

# ---------- PERFORMANCE ----------
@app.route('/performance', methods=['GET','POST'])
def performance():
    db = get_db()
    if request.method == 'POST':
        match_id = request.form.get('match_id')
        player_id = request.form.get('player_id')
        runs = int(request.form.get('runs') or 0)
        balls = int(request.form.get('balls') or 0)
        runs_given = int(request.form.get('runs_given') or 0)
        overs = float(request.form.get('overs') or 0)
        wickets = int(request.form.get('wickets') or 0)
        catches = int(request.form.get('catches') or 0)
        stumpings = int(request.form.get('stumpings') or 0)

        player = db.execute("SELECT team_id, role FROM players WHERE player_id=?", (player_id,)).fetchone()
        team_id = player['team_id'] if player else None
        role = player['role'].lower() if player else ''

        if overs:
            full = int(overs)
            part = round((overs - full) * 10)
            balls_bowled = full * 6 + part
        else:
            balls_bowled = 0

        if 'batsman' in role and 'all' not in role:
            runs_given = 0
            overs = 0
            balls_bowled = 0
        if 'bowler' in role and 'all' not in role:
            runs = runs_given
            balls = balls_bowled
        if 'keeper' in role and 'all' not in role:
            runs_given = 0
            overs = 0
            balls_bowled = 0

        db.execute("INSERT INTO performance (match_id, player_id, team_id, runs, balls, runs_given, overs, balls_bowled, wickets, catches, stumpings) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                   (match_id, player_id, team_id, runs, balls, runs_given, overs, balls_bowled, wickets, catches, stumpings))
        db.commit()
        return redirect('/performance')

    try:
              matches = db.execute("""
        SELECT m.match_id, t1.team_name as t1_name, t2.team_name as t2_name
        FROM matches m
        JOIN teams t1 ON m.team1_id = t1.team_id
        JOIN teams t2 ON m.team2_id = t2.team_id
    """).fetchall()
    except:
        matches = db.execute("SELECT * FROM matches").fetchall()

    players = db.execute("SELECT * FROM players").fetchall()
    top_allrounders = db.execute("""
        SELECT p.name, p.photo, t.team_name as team_name,
        SUM(per.runs) as total_runs,
        SUM(per.balls) as balls,
        SUM(per.runs_given) as total_runs_given,
        SUM(per.overs) as overs,
        SUM(per.wickets) as total_wickets
        FROM performance per
        JOIN players p ON per.player_id = p.player_id
        LEFT JOIN teams t ON per.team_id = t.team_id
        WHERE LOWER(p.role) LIKE '%all%'
        GROUP BY per.player_id
    """).fetchall()
    return render_template('performance.html', matches=matches, players=players,
        top_batsmen=ReportGenerator.top_batsmen(),
        top_bowlers=ReportGenerator.top_bowlers(),
        top_allrounders=top_allrounders,
        top_keepers=ReportGenerator.top_keepers())
# ---------- 4 SEPARATE REPORTS - UPDATED ----------

def get_role_report(role_keywords):
    all_players = Player.all()
    filtered = []
    for p in all_players:
        role = str(p['role'] or '').lower()
        for kw in role_keywords:
            if kw in role:
                filtered.append(p)
                break
    all_perf = Performance.all()
    filtered_ids = set([p[0] for p in filtered])
    report = []
    for perf in all_perf:
        if perf['player_id'] in filtered_ids:
            report.append(perf)
    teams = {}
    try:
        for t in Team.all():
            teams[t[0]] = t[1]
    except:
        teams = {}
    players_map = {p[0]: p['name'] for p in filtered}
    player_team = {p[0]: p['team_id'] for p in filtered}
    return filtered, report, teams, players_map, player_team

@app.route("/report/batsman")
@login_required
def report_batsman():
    players, performances, teams, players_map, player_team = get_role_report(['batsman', 'batter'])
    return render_template("report_role.html", title="Batsman Performance & Report", players=players, performances=performances, teams=teams, players_map=players_map, player_team=player_team)

@app.route("/report/bowler")
@login_required
def report_bowler():
    players, performances, teams, players_map, player_team = get_role_report(['bowler'])
    return render_template("report_role.html", title="Bowler Performance & Report", players=players, performances=performances, teams=teams, players_map=players_map, player_team=player_team)

@app.route("/report/allrounder")
@login_required
def report_allrounder():
    players, performances, teams, players_map, player_team = get_role_report(['all', 'rounder'])
    return render_template("report_role.html", title="All-Rounder Performance & Report", players=players, performances=performances, teams=teams, players_map=players_map, player_team=player_team)

@app.route("/report/keeper")
@login_required
def report_keeper():
    players, performances, teams, players_map, player_team = get_role_report(['keeper', 'wicket'])
    return render_template("report_role.html", title="Wicket-Keeper Performance & Report", players=players, performances=performances, teams=teams, players_map=players_map, player_team=player_team)

if __name__ == "__main__":
    app.run(debug=True, port=5000)