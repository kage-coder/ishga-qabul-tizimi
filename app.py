import os
import sqlite3
from flask import Flask, g, redirect, render_template_string, request, url_for

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "recruitment.db")

HTML_PAGE = """
<!DOCTYPE html>
<html lang="uz">
<head>
  <meta charset="UTF-8">
  <title>Ishga qabul qilish tizimi</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 24px; background: #f4f6f9; color: #222; }
    h1 { margin-bottom: 6px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; margin: 16px 0; }
    .card { background: #fff; padding: 16px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
    input, select, button { width: 100%; padding: 8px; margin: 6px 0; box-sizing: border-box; }
    button { background: #1d4ed8; color: #fff; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
    button:hover { background: #1e40af; }
    table { width: 100%; border-collapse: collapse; background: #fff; margin-top: 10px; border-radius: 8px; overflow: hidden; }
    th, td { border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; font-size: 14px; }
    th { background: #eef2ff; }
    .inline-form { display: inline-flex; gap: 6px; align-items: center; }
    .inline-form select, .inline-form button { width: auto; margin: 0; padding: 5px 8px; }
    .del-btn { background: #dc2626; }
    .del-btn:hover { background: #b91c1c; }
    .search-box { display: flex; gap: 8px; margin: 14px 0; }
    .search-box input { margin: 0; }
    .search-box button { width: auto; padding: 8px 16px; margin: 0; }
  </style>
</head>
<body>
  <h1>Ishga qabul qilish tizimi (Monolit — Flask + SQLite)</h1>
  <p>Vakansiyalar, nomzodlar va arizalarni boshqarish paneli</p>

  <form class="search-box" method="get" action="{{ url_for('index') }}">
    <input type="text" name="q" value="{{ q }}" placeholder="Lavozim, nomzod yoki holat bo'yicha qidirish...">
    <button type="submit">Qidirish</button>
    {% if q %}<a href="{{ url_for('index') }}" style="align-self:center; margin-left:6px;">Tozalash</a>{% endif %}
  </form>

  <div class="grid">
    <div class="card">
      <h3>1. Yangi vakansiya qo'shish</h3>
      <form method="post" action="{{ url_for('add_vacancy') }}">
        <input type="text" name="title" placeholder="Lavozim nomi (masalan: Python dasturchi)" required>
        <input type="text" name="department" placeholder="Bo'lim (masalan: IT)" required>
        <input type="text" name="salary" placeholder="Maosh (masalan: 8 000 000 so'm)" required>
        <button type="submit">Vakansiyani saqlash</button>
      </form>
    </div>

    <div class="card">
      <h3>2. Nomzodni ro'yxatga olish</h3>
      <form method="post" action="{{ url_for('add_candidate') }}">
        <input type="text" name="full_name" placeholder="Ism familiya" required>
        <input type="text" name="phone" placeholder="Telefon (+998...)" required>
        <input type="email" name="email" placeholder="Email (ixtiyoriy)">
        <button type="submit">Nomzodni qo'shish</button>
      </form>
    </div>

    <div class="card">
      <h3>3. Ishga ariza topshirish</h3>
      <form method="post" action="{{ url_for('add_application') }}">
        <select name="candidate_id" required>
          <option value="">-- Nomzodni tanlang --</option>
          {% for c in candidates %}
            <option value="{{ c['id'] }}">{{ c['full_name'] }} ({{ c['phone'] }})</option>
          {% endfor %}
        </select>
        <select name="vacancy_id" required>
          <option value="">-- Vakansiyani tanlang --</option>
          {% for v in vacancies %}
            <option value="{{ v['id'] }}">{{ v['title'] }} — {{ v['department'] }}</option>
          {% endfor %}
        </select>
        <button type="submit">Ariza yuborish</button>
      </form>
    </div>
  </div>

  <div class="card">
    <h3>Vakansiyalar ro'yxati</h3>
    <table>
      <tr><th>ID</th><th>Lavozim</th><th>Bo'lim</th><th>Maosh</th><th>Amal</th></tr>
      {% for v in vacancies %}
      <tr>
        <td>{{ v['id'] }}</td>
        <td>{{ v['title'] }}</td>
        <td>{{ v['department'] }}</td>
        <td>{{ v['salary'] }}</td>
        <td>
          <form class="inline-form" method="post" action="{{ url_for('delete_vacancy', vid=v['id']) }}">
            <button class="del-btn" type="submit">O'chirish</button>
          </form>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="5">Hozircha vakansiya yo'q</td></tr>
      {% endfor %}
    </table>
  </div>

  <div class="card" style="margin-top:16px;">
    <h3>Topshirilgan arizalar</h3>
    <table>
      <tr><th>ID</th><th>Nomzod</th><th>Telefon</th><th>Vakansiya</th><th>Holati</th><th>Yangilash</th></tr>
      {% for a in applications %}
      <tr>
        <td>{{ a['id'] }}</td>
        <td>{{ a['full_name'] }}</td>
        <td>{{ a['phone'] }}</td>
        <td>{{ a['title'] }}</td>
        <td><strong>{{ a['status'] }}</strong></td>
        <td>
          <form class="inline-form" method="post" action="{{ url_for('update_status', aid=a['id']) }}">
            <select name="status">
              {% for st in ["Ko'rib chiqilmoqda", "Suhbatga chaqirildi", "Qabul qilindi", "Rad etildi"] %}
                <option value="{{ st }}" {% if a['status'] == st %}selected{% endif %}>{{ st }}</option>
              {% endfor %}
            </select>
            <button type="submit">Saqlash</button>
          </form>
          <form class="inline-form" method="post" action="{{ url_for('delete_application', aid=a['id']) }}">
            <button class="del-btn" type="submit">O'chirish</button>
          </form>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="6">Hozircha arizalar yo'q</td></tr>
      {% endfor %}
    </table>
  </div>
</body>
</html>
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS vacancies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                department TEXT NOT NULL,
                salary TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT
            );

            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL,
                vacancy_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Ko''rib chiqilmoqda',
                FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
                FOREIGN KEY (vacancy_id) REFERENCES vacancies(id) ON DELETE CASCADE
            );
        """)
        conn.commit()


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    db = get_db()

    vacancies = db.execute("SELECT * FROM vacancies ORDER BY id DESC").fetchall()
    candidates = db.execute("SELECT * FROM candidates ORDER BY id DESC").fetchall()

    if q:
        like_q = f"%{q}%"
        applications = db.execute(
            """
            SELECT a.id, c.full_name, c.phone, v.title, a.status
            FROM applications a
            JOIN candidates c ON a.candidate_id = c.id
            JOIN vacancies v ON a.vacancy_id = v.id
            WHERE c.full_name LIKE ? OR v.title LIKE ? OR a.status LIKE ?
            ORDER BY a.id DESC
            """,
            (like_q, like_q, like_q),
        ).fetchall()
    else:
        applications = db.execute(
            """
            SELECT a.id, c.full_name, c.phone, v.title, a.status
            FROM applications a
            JOIN candidates c ON a.candidate_id = c.id
            JOIN vacancies v ON a.vacancy_id = v.id
            ORDER BY a.id DESC
            """
        ).fetchall()

    return render_template_string(
        HTML_PAGE, vacancies=vacancies, candidates=candidates, applications=applications, q=q
    )


@app.post("/vacancies/add")
def add_vacancy():
    title = request.form.get("title", "").strip()
    department = request.form.get("department", "").strip()
    salary = request.form.get("salary", "").strip()
    if title and department and salary:
        db = get_db()
        db.execute(
            "INSERT INTO vacancies (title, department, salary) VALUES (?, ?, ?)",
            (title, department, salary),
        )
        db.commit()
    return redirect(url_for("index"))


@app.post("/vacancies/delete/<int:vid>")
def delete_vacancy(vid):
    db = get_db()
    db.execute("DELETE FROM vacancies WHERE id = ?", (vid,))
    db.commit()
    return redirect(url_for("index"))


@app.post("/candidates/add")
def add_candidate():
    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    if full_name and phone:
        db = get_db()
        db.execute(
            "INSERT INTO candidates (full_name, phone, email) VALUES (?, ?, ?)",
            (full_name, phone, email),
        )
        db.commit()
    return redirect(url_for("index"))


@app.post("/applications/add")
def add_application():
    candidate_id = request.form.get("candidate_id")
    vacancy_id = request.form.get("vacancy_id")
    if candidate_id and vacancy_id:
        db = get_db()
        db.execute(
            "INSERT INTO applications (candidate_id, vacancy_id) VALUES (?, ?)",
            (candidate_id, vacancy_id),
        )
        db.commit()
    return redirect(url_for("index"))


@app.post("/applications/status/<int:aid>")
def update_status(aid):
    status = request.form.get("status", "").strip()
    if status:
        db = get_db()
        db.execute("UPDATE applications SET status = ? WHERE id = ?", (status, aid))
        db.commit()
    return redirect(url_for("index"))


@app.post("/applications/delete/<int:aid>")
def delete_application(aid):
    db = get_db()
    db.execute("DELETE FROM applications WHERE id = ?", (aid,))
    db.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
