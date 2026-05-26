"""SQLi workshop app — DELIBERATELY VULNERABLE — do not deploy to the internet.

A small Flask app with an SQLite backing store, exposing a login form and a
product search. Both endpoints concatenate user input into SQL strings.

Participants will:
  1. Bypass the login by submitting a SQLi payload.
  2. Extract additional data via UNION SELECT in the search.
  3. Patch the code to use parameterised queries.
"""

from __future__ import annotations

import os
import sqlite3
from pathlib import Path

from flask import Flask, g, redirect, render_template_string, request, session, url_for

DB_PATH = Path(__file__).with_name("workshop.db")

app = Flask(__name__)
app.secret_key = "workshop-not-a-real-secret"


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception: BaseException | None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    if DB_PATH.exists():
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        );
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            internal_notes TEXT
        );
        INSERT INTO users (username, password, role) VALUES
            ('alice', 'hunter2', 'user'),
            ('bob', 'changeme', 'user'),
            ('admin', 'correct-horse-battery-staple', 'admin');
        INSERT INTO products (name, price, internal_notes) VALUES
            ('Widget',  10.00, 'public'),
            ('Gadget',  25.00, 'public'),
            ('Sprocket', 5.00, 'TOP SECRET: do not ship to embargoed regions');
        """
    )
    conn.commit()
    conn.close()


# ---- DELIBERATELY VULNERABLE ROUTES ---------------------------------------


@app.route("/login", methods=["GET", "POST"])
def login() -> str:
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # VULNERABLE: string concatenation.
        # The fix is to use a parameterised query (see workbook §4).
        query = (
            f"SELECT id, username, role FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        row = get_db().execute(query).fetchone()
        if row is None:
            return render_template_string(
                LOGIN_FORM, error="Invalid credentials", query=query
            )
        session["user_id"] = row["id"]
        session["role"] = row["role"]
        return redirect(url_for("dashboard"))
    return render_template_string(LOGIN_FORM, error=None, query=None)


@app.route("/search")
def search() -> str:
    q = request.args.get("q", "")

    # VULNERABLE: string interpolation.
    query = f"SELECT name, price FROM products WHERE name LIKE '%{q}%'"
    rows = get_db().execute(query).fetchall()
    return render_template_string(SEARCH_PAGE, rows=rows, query=query, q=q)


@app.route("/dashboard")
def dashboard() -> str:
    if "user_id" not in session:
        return redirect(url_for("login"))
    return f"<h1>Dashboard</h1><p>You are logged in as role: {session.get('role')}</p>"


LOGIN_FORM = """
<h1>Workshop login</h1>
{% if error %}<p style="color:red">{{ error }}</p>{% endif %}
<form method="post">
  <label>Username <input name="username"></label><br>
  <label>Password <input name="password" type="password"></label><br>
  <button type="submit">Log in</button>
</form>
{% if query %}<pre>Server ran: {{ query }}</pre>{% endif %}
"""

SEARCH_PAGE = """
<h1>Product search</h1>
<form method="get"><input name="q" value="{{ q }}"><button>Search</button></form>
<ul>
{% for r in rows %}<li>{{ r['name'] }} — ${{ '%.2f' % r['price'] }}</li>{% endfor %}
</ul>
<pre>Server ran: {{ query }}</pre>
"""


if __name__ == "__main__":
    if not DB_PATH.exists():
        init_db()
    app.run(debug=False, host="127.0.0.1", port=5000)
