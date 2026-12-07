import calendar
import difflib
import hashlib
import hmac
import json
import os
import random
import re
import secrets
import sqlite3
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, Request, Response, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).parent
UPLOADS = BASE / "uploads"
UPLOADS.mkdir(exist_ok=True)
DB_PATH = BASE / "school.db"

app = FastAPI(title="Play School Activity Tracker")
app.mount("/uploads", StaticFiles(directory=UPLOADS), name="uploads")

STANDARDS = ["Nursery", "LKG", "UKG"]
DIVISIONS = ["A", "B", "C"]
TUTORS = ["Ms. Anita", "Ms. Bhavana", "Ms. Chitra", "Ms. Divya", "Ms. Esha",
          "Ms. Farida", "Ms. Gauri", "Ms. Hema", "Ms. Indira"]
FIRST = ["Harsh", "Kirthi", "Raksha", "Aarav", "Diya", "Vihaan", "Ananya", "Ishaan", "Myra",
         "Kabir", "Saanvi", "Reyansh", "Aditi", "Arjun", "Tara", "Rohan", "Meera", "Advait",
         "Navya", "Aryan", "Zoya", "Dhruv", "Pihu", "Krish", "Anvi", "Veer", "Riya", "Shaurya",
         "Kiara", "Atharv", "Ira", "Yash", "Mahi", "Neel", "Sia", "Parth", "Avni", "Rudra",
         "Prisha", "Lakshya", "Nitya", "Samar", "Trisha", "Hriday", "Jiya"]

TEMPLATES = {
    "Art": ["{n} drew a dinosaur", "{n} painted a rainbow with finger paints", "{n} made a clay snail"],
    "Nature": ["{n} planted a tree", "{n} fed a cat", "{n} watered the garden", "{n} spotted a butterfly"],
    "Outdoor": ["{n} went down the slide", "{n} ran the relay race", "{n} played on the swings"],
    "Music & Dance": ["{n} sang the rain rhyme", "{n} danced to the drum beat"],
    "Language": ["{n} read a picture book aloud", "{n} traced the letter B", "{n} told a story about a lion"],
    "Numbers & Logic": ["{n} counted to 20", "{n} sorted shapes by colour", "{n} finished a 12 piece puzzle"],
    "Building": ["{n} built a tall block tower", "{n} threaded colourful beads", "{n} stacked cups into a pyramid"],
    "Social": ["{n} shared crayons with a friend", "{n} helped tidy the toys", "{n} comforted a classmate"],
}
KEYWORDS = {
    "Art": ["draw", "drew", "paint", "colour", "color", "craft", "clay", "sketch", "doodle"],
    "Nature": ["plant", "tree", "garden", "cat", "dog", "fed", "feed", "bird", "butterfly",
               "flower", "leaf", "animal", "water", "insect", "fish"],
    "Outdoor": ["run", "ran", "race", "slide", "swing", "jump", "football", "ball", "playground", "climb"],
    "Music & Dance": ["sing", "sang", "song", "danc", "rhyme", "drum", "music", "clap"],
    "Language": ["read", "story", "letter", "alphabet", "word", "spell", "speak", "poem"],
    "Numbers & Logic": ["count", "number", "puzzle", "shape", "sort", "match"],
    "Building": ["build", "built", "tower", "block", "stack", "thread", "bead", "lego", "cut"],
    "Social": ["share", "help", "friend", "hug", "team", "together", "comfort", "kind"],
}
CATEGORY_WORDS = {"art": "Art", "nature": "Nature", "outdoor": "Outdoor", "music": "Music & Dance",
                  "dance": "Music & Dance", "language": "Language", "numbers": "Numbers & Logic",
                  "logic": "Numbers & Logic", "building": "Building", "social": "Social"}
MONTHS = {n.lower(): i for i, n in enumerate(calendar.month_name) if n}
MONTHS.update({"jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7, "aug": 8,
               "sep": 9, "sept": 9, "oct": 10, "nov": 11, "dec": 12})


# ---------------------------------------------------------------- database
def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def seed():
    con = db()
    con.executescript("""
        CREATE TABLE IF NOT EXISTS classes(id INTEGER PRIMARY KEY, standard TEXT, division TEXT, tutor TEXT);
        CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, first TEXT, last TEXT,
            class_id INTEGER REFERENCES classes(id));
        CREATE TABLE IF NOT EXISTS activities(id INTEGER PRIMARY KEY, student_id INTEGER, class_id INTEGER,
            text TEXT, category TEXT, image TEXT, group_id TEXT, created_at TEXT);
        CREATE INDEX IF NOT EXISTS ix_act_date ON activities(created_at);
        CREATE INDEX IF NOT EXISTS ix_act_student ON activities(student_id);
    """)
    if con.execute("SELECT COUNT(*) FROM classes").fetchone()[0]:
        con.close()
        return
    rnd, now, i = random.Random(42), datetime.now(), 0
    for std in STANDARDS:
        for div in DIVISIONS:
            cid = con.execute("INSERT INTO classes(standard,division,tutor) VALUES(?,?,?)",
                              (std, div, TUTORS[i])).lastrowid
            kids = {}
            for j in range(15):
                first = FIRST[(i * 7 + j) % len(FIRST)]
                sid = con.execute("INSERT INTO students(first,last,class_id) VALUES(?,?,?)",
                                  (first, rnd.choice("ABCDGHJKMNPRSTV"), cid)).lastrowid
                kids[sid] = first
            for _ in range(110):
                sid = rnd.choice(list(kids))
                cat = rnd.choice(list(TEMPLATES))
                days = rnd.randint(0, 13) if rnd.random() < 0.25 else rnd.randint(0, 345)
                when = (now - timedelta(days=days)).replace(hour=rnd.randint(9, 14),
                                                           minute=rnd.randint(0, 59), second=0)
                con.execute("INSERT INTO activities(student_id,class_id,text,category,image,group_id,created_at)"
                            " VALUES(?,?,?,?,NULL,?,?)",
                            (sid, cid, rnd.choice(TEMPLATES[cat]).format(n=kids[sid]), cat,
                             uuid.uuid4().hex, when.strftime("%Y-%m-%d %H:%M:%S")))
            i += 1
    con.commit()
    con.close()


seed()


# ---------------------------------------------------------------- auth (demo-grade)
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "school123")
SESSIONS = {}  # token -> user id (in memory; restarting the server signs everyone out)


def hash_pw(password, salt_hex):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000).hex()


def seed_users():
    con = db()
    con.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, name TEXT,"
                " role TEXT, class_id INTEGER, salt TEXT, pw_hash TEXT)")
    if not con.execute("SELECT COUNT(*) FROM users").fetchone()[0]:
        people = [("principal", "Principal", "principal", None)] + [
            (r["tutor"].replace("Ms. ", "").lower(), r["tutor"], "teacher", r["id"])
            for r in con.execute("SELECT id, tutor FROM classes ORDER BY id")]
        for username, name, role, cid in people:
            salt = os.urandom(16).hex()
            con.execute("INSERT INTO users(username,name,role,class_id,salt,pw_hash) VALUES(?,?,?,?,?,?)",
                        (username, name, role, cid, salt, hash_pw(DEMO_PASSWORD, salt)))
        con.commit()
    con.close()


seed_users()


def load_user(uid):
    con = db()
    row = con.execute("SELECT u.id, u.username, u.name, u.role, u.class_id, c.standard||' '||c.division AS cls "
                      "FROM users u LEFT JOIN classes c ON c.id=u.class_id WHERE u.id=?", (uid,)).fetchone()
    con.close()
    return dict(row) if row else None


def current_user(request: Request):
    user = load_user(SESSIONS.get(request.cookies.get("sid")))
    if not user:
        raise HTTPException(401, "Please sign in.")
    return user


class Login(BaseModel):
    username: str
    password: str


@app.post("/api/login")
def login(body: Login, response: Response):
    con = db()
    u = con.execute("SELECT * FROM users WHERE username=?", (body.username.strip().lower(),)).fetchone()
    con.close()
    if not u or not hmac.compare_digest(hash_pw(body.password, u["salt"]), u["pw_hash"]):
        raise HTTPException(401, "That username and password don't match. Check both and try again.")
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = u["id"]
    response.set_cookie("sid", token, httponly=True, samesite="lax", max_age=8 * 3600)
    return load_user(u["id"])


@app.post("/api/logout")
def logout(request: Request, response: Response):
    SESSIONS.pop(request.cookies.get("sid"), None)
    response.delete_cookie("sid")
    return {"ok": True}


@app.get("/api/me")
def me(user: dict = Depends(current_user)):
    return user


# ---------------------------------------------------------------- capture helpers
def categorize(text):
    t = text.lower()
    scores = {c: sum(1 for k in kws if re.search(r"\b" + k, t)) for c, kws in KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else "General"


def match_students(text, roster):
    """Find kids named in the text. Returns (matches, fuzzy_fixes)."""
    if re.search(r"\b(everyone|whole class|entire class|all (the )?kids)\b", text, re.I):
        return list(roster), []
    by_first = {}
    for r in roster:
        by_first.setdefault(r["first"].lower(), []).append(r)
    found, fuzzy = {}, []
    for tok in re.findall(r"[A-Za-z']+", text):
        t = tok.lower()
        if t in by_first:
            for r in by_first[t]:
                found[r["id"]] = r
        elif tok[0].isupper() and len(t) >= 4:  # tolerate typos like "Kirthy"
            m = difflib.get_close_matches(t, list(by_first), n=1, cutoff=0.8)
            if m:
                for r in by_first[m[0]]:
                    found[r["id"]] = r
                fuzzy.append(f"{tok} -> {by_first[m[0]][0]['first']}")
    return list(found.values()), fuzzy


def label(r):
    return f"{r['first']} {r['last']}."


@app.post("/api/log")
def log_activity(class_id: int = Form(...), text: str = Form(...),
                 image: Optional[UploadFile] = File(None), user: dict = Depends(current_user)):
    if user["role"] == "teacher":  # tutors can only log for their own class
        class_id = user["class_id"]
    con = db()
    roster = con.execute("SELECT * FROM students WHERE class_id=?", (class_id,)).fetchall()
    kids, fuzzy = match_students(text, roster)
    if not kids:
        con.close()
        return {"ok": False, "message": "I couldn't find a child from this class in that note. "
                                        "Tap a name above to add it, then send again."}
    path = None
    if image is not None and image.filename:
        if not (image.content_type or "").startswith("image/"):
            con.close()
            return {"ok": False, "message": "Only image files can be attached."}
        name = uuid.uuid4().hex + Path(image.filename).suffix.lower()
        (UPLOADS / name).write_bytes(image.file.read())
        path = f"/uploads/{name}"
    cat, gid = categorize(text), uuid.uuid4().hex
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for k in kids:
        con.execute("INSERT INTO activities(student_id,class_id,text,category,image,group_id,created_at)"
                    " VALUES(?,?,?,?,?,?,?)", (k["id"], class_id, text.strip(), cat, path, gid, now))
    con.commit()
    con.close()
    return {"ok": True, "category": cat, "kids": [label(k) for k in kids], "fuzzy": fuzzy, "image": path}


# ---------------------------------------------------------------- search helpers
def parse_query(q, students):
    """Rule-based natural language -> filters."""
    ql, today, f = q.lower(), date.today(), {}
    ym = re.search(r"\b(20\d\d)\b", ql)
    year = int(ym.group(1)) if ym else None
    for name, mo in MONTHS.items():
        if re.search(rf"\b{name}\b", ql):
            y = year or (today.year if mo <= today.month else today.year - 1)
            if not year and "last" in ql and mo == today.month:
                y -= 1
            f["date_from"] = date(y, mo, 1).isoformat()
            f["date_to"] = date(y, mo, calendar.monthrange(y, mo)[1]).isoformat()
            break
    else:
        start = end = None
        m = re.search(r"last (\d+) days", ql)
        if "yesterday" in ql:
            start = end = today - timedelta(1)
        elif "today" in ql:
            start = end = today
        elif "last week" in ql:
            start = today - timedelta(days=today.weekday() + 7)
            end = start + timedelta(6)
        elif "this week" in ql:
            start, end = today - timedelta(days=today.weekday()), today
        elif "last month" in ql:
            end = today.replace(day=1) - timedelta(1)
            start = end.replace(day=1)
        elif "this month" in ql:
            start, end = today.replace(day=1), today
        elif m:
            start, end = today - timedelta(days=int(m.group(1))), today
        if start:
            f["date_from"], f["date_to"] = start.isoformat(), end.isoformat()
    m = re.search(r"\b(nursery|lkg|ukg)\b(?:\s*[-,]?\s*(?:division|div|section)?\s*([abc])\b)?", ql)
    if m:
        f["standard"] = {"nursery": "Nursery", "lkg": "LKG", "ukg": "UKG"}[m.group(1)]
        if m.group(2):
            f["division"] = m.group(2).upper()
    if "division" not in f:
        m = re.search(r"\b(?:division|div|section)\s*([abc])\b", ql)
        if m:
            f["division"] = m.group(1).upper()
    for word, cat in CATEGORY_WORDS.items():
        if re.search(rf"\b{word}\b", ql):
            f["category"] = cat
            break
    ids = [s["id"] for s in students if re.search(rf"\b{re.escape(s['first'].lower())}\b", ql)]
    if ids:
        f["student_ids"] = ids
    if not f and q.strip():
        f["text"] = q.strip()  # plain keyword search, e.g. "dinosaur"
    return f


def llm_parse(q, students):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        import anthropic
        names = sorted({s["first"] for s in students})
        prompt = (f"Today is {date.today()}. Convert this school activity search into JSON with keys: "
                  f"standard (Nursery|LKG|UKG|null), division (A|B|C|null), "
                  f"category ({'|'.join(KEYWORDS)}|null), names (list of first names from {names}), "
                  f"date_from and date_to (YYYY-MM-DD|null), text (a keyword to match|null). "
                  f"Return JSON only.\nQuery: {q}")
        msg = anthropic.Anthropic(api_key=key).messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6"), max_tokens=300,
            messages=[{"role": "user", "content": prompt}])
        data = json.loads(re.search(r"\{.*\}", msg.content[0].text, re.S).group(0))
        f = {k: data[k] for k in ("standard", "division", "category", "date_from", "date_to", "text") if data.get(k)}
        ids = [s["id"] for s in students if s["first"] in (data.get("names") or [])]
        if ids:
            f["student_ids"] = ids
        return f or None
    except Exception:
        return None


def next_day(d):
    try:
        return (date.fromisoformat(d) + timedelta(1)).isoformat()
    except ValueError:
        return "9999-12-31"


def build_where(f):
    w, p = ["1=1"], []
    if f.get("student_ids"):
        w.append(f"a.student_id IN ({','.join('?' * len(f['student_ids']))})")
        p += f["student_ids"]
    for key, col in (("class_id", "a.class_id"), ("standard", "c.standard"),
                     ("division", "c.division"), ("category", "a.category")):
        if f.get(key):
            w.append(f"{col}=?")
            p.append(f[key])
    if f.get("date_from"):
        w.append("a.created_at>=?")
        p.append(f["date_from"])
    if f.get("date_to"):
        w.append("a.created_at<?")
        p.append(next_day(f["date_to"]))
    if f.get("text"):
        w.append("a.text LIKE ?")
        p.append(f"%{f['text']}%")
    return " AND ".join(w), p


FROM = "FROM activities a JOIN students s ON s.id=a.student_id JOIN classes c ON c.id=a.class_id"


@app.get("/api/classes")
def classes(user: dict = Depends(current_user)):
    con = db()
    out = [dict(r) for r in con.execute("SELECT * FROM classes ORDER BY id")
           if user["role"] == "principal" or r["id"] == user["class_id"]]
    con.close()
    return out


@app.get("/api/students")
def students(class_id: Optional[int] = None, user: dict = Depends(current_user)):
    if user["role"] == "teacher":
        class_id = user["class_id"]
    con = db()
    sql = ("SELECT s.id, s.first, s.last, s.class_id, c.standard||' '||c.division AS cls "
           "FROM students s JOIN classes c ON c.id=s.class_id")
    rows = con.execute(sql + (" WHERE s.class_id=?" if class_id else "") + " ORDER BY s.class_id, s.first",
                       (class_id,) if class_id else ()).fetchall()
    con.close()
    return [{**dict(r), "name": label(r)} for r in rows]


@app.get("/api/explore")
def explore(q: str = "", student_id: Optional[int] = None, standard: str = "", division: str = "",
            category: str = "", date_from: str = "", date_to: str = "",
            limit: int = 200, user: dict = Depends(current_user)):
    con = db()
    everyone = con.execute("SELECT * FROM students").fetchall()
    f, used_ai = {}, False
    if q.strip():
        f = llm_parse(q, everyone)
        used_ai = f is not None
        f = f or parse_query(q, everyone)
    f.update({k: v for k, v in dict(standard=standard, division=division, category=category,
                                    date_from=date_from, date_to=date_to).items() if v})
    if student_id:
        f["student_ids"] = [student_id]
    if user["role"] == "teacher":  # enforced from the session, not from anything the browser sends
        f["class_id"] = user["class_id"]
        f.pop("standard", None)
        f.pop("division", None)

    where, params = build_where(f)
    acts = [dict(r) for r in con.execute(
        f"SELECT a.id, a.text, a.category, a.image, a.created_at, s.id AS sid, s.first||' '||s.last||'.' AS name,"
        f" c.standard||' '||c.division AS cls {FROM} WHERE {where} ORDER BY a.created_at DESC LIMIT ?",
        params + [limit])]

    def group(expr, order="n DESC", lim=50):
        return [dict(r) for r in con.execute(
            f"SELECT {expr} AS k, COUNT(*) AS n {FROM} WHERE {where} GROUP BY k ORDER BY {order} LIMIT {lim}",
            params)]

    total = con.execute(f"SELECT COUNT(*) {FROM} WHERE {where}", params).fetchone()[0]

    # kids with nothing logged in the last 7 days (scoped to class/standard/division only)
    sw, sp = ["1=1"], []
    for key, col in (("class_id", "s.class_id"), ("standard", "c.standard"), ("division", "c.division")):
        if f.get(key):
            sw.append(f"{col}=?")
            sp.append(f[key])
    since = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    quiet = [dict(r) for r in con.execute(
        f"SELECT s.id, s.first||' '||s.last||'.' AS name, c.standard||' '||c.division AS cls "
        f"FROM students s JOIN classes c ON c.id=s.class_id WHERE {' AND '.join(sw)} AND s.id NOT IN "
        f"(SELECT student_id FROM activities WHERE created_at>=?) ORDER BY c.id, s.first LIMIT 40", sp + [since])]

    understood = []
    if f.get("class_id"):
        c = con.execute("SELECT standard||' '||division FROM classes WHERE id=?", (f["class_id"],)).fetchone()
        understood.append(c[0] if c else "")
    if f.get("standard") or f.get("division"):
        understood.append(f"{f.get('standard', 'All standards')} {('div ' + f['division']) if f.get('division') else ''}".strip())
    if f.get("student_ids"):
        names = {label(r) for r in everyone if r["id"] in f["student_ids"]}
        understood.append(", ".join(sorted(names)[:3]))
    if f.get("category"):
        understood.append(f["category"])
    if f.get("date_from") or f.get("date_to"):
        understood.append(f"{f.get('date_from', '...')} to {f.get('date_to', 'today')}")
    if f.get("text"):
        understood.append(f"\u201c{f['text']}\u201d")
    stats = {"by_category": group("a.category"),
             "by_class": group("c.standard||' '||c.division", "c.id"),
             "by_month": group("strftime('%Y-%m', a.created_at)", "k"),
             "top_kids": group("s.first||' '||s.last||'.'", "n DESC", 5),
             "quiet": quiet}
    con.close()
    return {"understood": understood, "used_ai": used_ai, "total": total, "activities": acts, "stats": stats}


@app.get("/")
def index():
    return FileResponse(BASE / "index.html")

"""
python -m uvicorn main:app --reload
""" 