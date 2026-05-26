# Facilitator Guide — SQLi in 90 Minutes

This is the instructor-facing companion to `workbook.md`. It documents timing, expected payloads, common stumbling blocks, and the "moves" the facilitator should be ready to make.

## Pre-flight (do before participants arrive)

- Test that `python app.py` runs cleanly on the lab image.
- Have one machine running with the answer key open on a separate tab.
- Print the workbook (some participants prefer paper for the first 30 min).
- Display the `worked_solutions.md` only on request — do not project it.

## Opening (10 min)

Two real incidents to motivate:
1. **TalkTalk 2015** — 157,000 customer records exfiltrated via SQLi in a single URL. The attacker was 17 years old. Fine: £400k.
2. **Heartland Payment Systems 2008** — 130 million credit card numbers via SQLi. Cost: $140M+ to remediate.

The point: this is not a hypothetical. It is the OWASP Top 10's "Injection" category, year after year.

## Challenge 1 — expected payload

```
username: admin' --
password: anything
```

The resulting query:

```sql
SELECT id, username, role FROM users WHERE username = 'admin' -- ' AND password = '...'
```

Everything after `--` is a SQL comment. The query reduces to selecting where username='admin', no password check.

**Common stumbling blocks:**
- Forgetting the space after `--` in SQLite (some other DBs are OK with `--word`, SQLite needs the space).
- Trying to put the payload in the password field (works too: `' OR '1'='1`).
- Trying nested quotes — they panic and overthink. Coach toward simplicity.

## Challenge 2 — expected payload

```
q: %' UNION SELECT name, internal_notes FROM products --
```

(Note: `price` is a real number column; UNION accepts type coercion to TEXT in SQLite, so substituting `internal_notes` for `price` "just works." If a participant gets an error about column type, that's a great teaching moment about type-affinity differences between MySQL/Postgres/SQLite.)

**Stumbling block:** participants try `UNION ALL SELECT * FROM users`. SQLite returns "SELECTs to the left and right of UNION do not have the same number of result columns." This is the moment to remind them: UNION requires matching columns.

## Challenge 3 — expected patch

```python
# login()
query = "SELECT id, username, role FROM users WHERE username = ? AND password = ?"
row = get_db().execute(query, (username, password)).fetchone()

# search()
query = "SELECT name, price FROM products WHERE name LIKE ?"
rows = get_db().execute(query, (f"%{q}%",)).fetchall()
```

**Common wrong attempt #1:** parameterising the username but leaving password concatenated. Half-fix. Demonstrate that the SQLi still works through the password field.

**Common wrong attempt #2:** using `.format()` or `%` with parameters. The Python driver only escapes when you use the placeholder form. `"WHERE x = '%s'" % value` does nothing.

**Common wrong attempt #3:** trying to escape inside Python with `str.replace("'", "''")`. Walk them through why a regex-escape misses Unicode tricks and second-order injection. Then say: "you don't need to. The driver does it. Trust the driver."

## Wrap-up moves

The closing message has to be the **defensive habit**, not the offensive trivia. State explicitly: "If you remember nothing else from today, remember: parameterised queries, always."

## Time-management contingencies

- **If running 10 min over after C1:** skip the discussion of `--` vs `#` comment syntax across DBs.
- **If running fast:** add a stretch goal — Time-based blind SQLi using `' OR (SELECT CASE WHEN ...)`.
- **If a participant finishes C2 in 5 min:** they help their neighbour. Make this explicit ("you are now a junior facilitator").

## Assessment

See `assessment_rubric.md`. Lightweight — completion of the three checkpoints is enough for a satisfactory mark; a participant who can articulate *why* parameterised queries work (separating data and code) gets the outstanding mark.
