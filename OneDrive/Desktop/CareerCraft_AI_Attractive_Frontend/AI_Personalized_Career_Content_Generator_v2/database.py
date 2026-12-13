import sqlite3, json
from pathlib import Path
DB_PATH = Path(__file__).parent / "careercraft.db"
def connect():
    con=sqlite3.connect(DB_PATH); con.row_factory=sqlite3.Row; return con
def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS profiles(
        id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,goal TEXT NOT NULL,
        profile_json TEXT NOT NULL,result_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
def save_profile(profile,result):
    with connect() as con:
        con.execute("INSERT INTO profiles(name,goal,profile_json,result_json) VALUES(?,?,?,?)",
        (profile["name"],profile["goal"],json.dumps(profile),json.dumps(result)))
def list_profiles():
    with connect() as con:
        return [dict(r) for r in con.execute("SELECT id,name,goal,created_at FROM profiles ORDER BY id DESC LIMIT 30")]
def load_profile(pid):
    with connect() as con:
        row=con.execute("SELECT profile_json,result_json FROM profiles WHERE id=?",(pid,)).fetchone()
        if not row:return None
        p=json.loads(row["profile_json"]); p["_saved_result"]=json.loads(row["result_json"]); return p
