# SQLi in 90 Minutes — Participant Workbook

> Work in pairs. One person drives the keyboard, the other narrates the plan. Swap halfway through.

## 1. Setup (5 min)

```
cd workshop_app
python -m venv venv && source venv/bin/activate
pip install flask
python app.py
```

Open http://127.0.0.1:5000/login

You will see a login form. The page also helpfully prints the SQL query the server ran, so you can see what your input did.

## 2. Challenge 1 — Bypass the login (15 min)

You know that "admin" is a valid username, but you don't know the password.

**Task:** Log in as admin without knowing the password.

**Hint 1:** Look at the SQL query printed after a failed login. What characters in your input would break out of the string literal?

**Hint 2:** Once you've broken out, you need the WHERE clause to evaluate to TRUE regardless of the password. Classic SQL tautology: `OR 1=1`.

**Hint 3:** SQL line comments start with `--`. The space after `--` matters in SQLite.

> ⏸ Checkpoint: when you reach `/dashboard` showing `role: admin`, raise your hand.

## 3. Challenge 2 — Extract hidden data (15 min)

Visit http://127.0.0.1:5000/search and search for `Widget`.

The displayed results only show name and price. But the `products` table has a third column — `internal_notes` — that is not shown.

**Task:** Use a `UNION SELECT` to coerce the result set to include `internal_notes`.

**Hint 1:** The original query returns 2 columns. UNION requires the same number of columns. Match it.

**Hint 2:** You need to terminate the existing LIKE pattern (with `%'`) and inject a UNION. Then comment out the trailing `'` with `--`.

**Hint 3:** Try `' UNION SELECT name, price FROM products --` first to confirm UNION works, then adapt to pull `internal_notes`.

> ⏸ Checkpoint: when you see the line "TOP SECRET: do not ship to embargoed regions" in your search results, raise your hand.

## 4. Challenge 3 — Fix the vulnerability (20 min)

Open `app.py`. Find the two vulnerable queries (look for f-strings inside `execute()`).

**Task:** Rewrite both queries to use **parameterised queries**.

The SQLite Python API uses `?` placeholders:

```python
cur.execute("SELECT * FROM x WHERE y = ?", (user_value,))
```

The driver handles the escaping. The `user_value` is never interpolated into the SQL string — it is sent to the database engine as a separate parameter.

**After patching:** Restart `app.py` and try your Challenge 1 payload again. It should now log "Invalid credentials" — because the literal string `admin' --` is now compared to the username column, and no user has that name.

> ⏸ Checkpoint: show the facilitator your patched code and demonstrate that the Challenge 1 payload no longer works.

## 5. Discussion — what *doesn't* fix this (10 min)

For each of these "fixes", explain to your partner why it is incomplete or wrong:

a) **Escape single quotes with a regex.** What about `\'`? What about Unicode normalisation tricks (`U+02BC`)?

b) **Blocklist the words `UNION`, `SELECT`, `OR`.** What if user input includes the SQL legitimately (a product called "Levi's", a search for "Strunk OR White")?

c) **Validate on the client side only.** Demonstrate to your partner that you can `curl` the endpoint directly.

d) **Use an ORM but `.raw(f"...")` for one query.** Find the part of the SQLAlchemy docs that warns about this exact footgun.

## 6. Transfer (10 min)

Open one of your own projects from a past unit (or `git clone` a public Flask repo of your choice).

`grep -nE "execute\(.*['\"].*%" your_project/` — does this find anything? If yes, the same pattern is present. If no, the project might already be using parameterised queries — confirm by reading a few calls.

## Wrap-up

The defensive habit you want to leave with: **every SQL query uses placeholders. No exceptions, even for "constants you control" — your "constants" change.**

For follow-up: OWASP SQL Injection Prevention Cheat Sheet.
