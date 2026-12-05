# UP Mindanao Lost & Found Management System (LFMS)

DS 187 Final Project. MySQL/MariaDB database + a bare-bones Flask app.

```
lfms/
├─ db/            SQL scripts (schema, views, matching, triggers, seed) + build scripts
├─ app/           Flask app (routes, templates, static/ CSS+JS+logo, smoke test, import_real_data.py)
├─ data/          Cleaned office-logbook data (anonymized CSV; the full-names file stays local)
├─ README.md
└─ .gitignore
```

## Quick start (Windows + XAMPP), about 10 minutes

**You need:** [XAMPP](https://www.apachefriends.org) and [Python 3.10+](https://www.python.org/downloads/) (tick "Add Python to PATH" when installing).

1. **Clone the repo** and open the folder in VS Code (`File > Open Folder`):

   ```
   git clone <repo-url>
   ```

2. **Start MySQL**: open the XAMPP Control Panel, click **Start** next to **MySQL** (it turns green). You don't need Apache.
3. **Build the database**: double-click `db\build.bat`. You should see `Running 01_schema.sql` ... `05_seed.sql`, then `Done`.
   - *If the script fails:* open the XAMPP Control Panel, click **Shell**, type `mysql -u root < ` (with a space), drag `db\lfms_all.sql` into the window, press Enter. No output means success.
4. **Run the app**: double-click `app\run_app.bat`. (First run takes a minute to install packages.) Keep that window open while you use the app.
   - *Or manually, from inside the `app` folder:*

     ```
     python -m venv venv
     venv\Scripts\activate
     pip install -r requirements.txt
     python app.py
     ```

     PowerShell blocks `activate`? Run `Set-ExecutionPolicy -Scope Process Bypass` first.
5. **Create your admin account** (once per database build). Open a **second** terminal inside the `app` folder, then:

   ```
   venv\Scripts\activate
   flask --app app.py create-account yourname@up.edu.ph
   ```

   It asks for a password twice (nothing shows as you type; minimum 8 characters). MySQL must be running. You should see `Created yourname@up.edu.ph (role: admin).`
6. Open **http://127.0.0.1:5000**. Students and faculty click **Register**, then **Log in**. Admins log in at **http://127.0.0.1:5000/admin/login**.

### Look and feel (BalikUP UI)

The UI is hand-written, no framework: `app/static/style.css` (colors and fonts are variables at the top), `app/static/js/app.js` (filters, photo preview, confirmations), `app/static/js/zoom.js` (hover lens on cards) and `app/templates/` (all pages extend `base.html`; `_icons.html` and `_charts.html` are shared snippets). The font is Google Sans Flex (SIL Open Font License), shipped as `app/static/fonts/GoogleSansFlex.woff2`, so no internet is needed. To make the letters softer, raise `--rond-head` at the top of `style.css`. The "BalikUP" wordmark images are in `app/static/img/`.

### Load the real logbook data (optional)

`data/real_data_anonymized.csv` holds the cleaned office logbook (claimed items, found items, lost reports) with names reduced to initials. To replace the sample data with it, with MySQL running, inside `app/`:

```
python import_real_data.py            # preview, writes nothing
python import_real_data.py --apply    # asks you to type YES
```

`--apply` deletes every report, claim, match, notification and audit-log row and the sample users, then imports the logbook. Accounts created with `register` or `create-account` are kept, and re-running the import gives the same result. Logbook people become accounts that cannot log in. New places in the CSV (Atrium, Field, ...) are added to the `location` table.

The full-names file is **not in Git** (`data/real_data.csv` is git-ignored because it holds real people's names). If you have it, put it in `data/` and the importer uses it automatically instead of the anonymized one. After importing, `smoke_test.py` will not pass because it expects the sample data: run `db\build.bat` first to get the sample data back.

Notes: the logbook only records the day an item was claimed, so imported items show 0 hours to return, and the public Browse page lists only items that are still unclaimed.

### Accounts and login

- **Only emails ending in `@up.edu.ph`** can register or log in (exact domain; lookalikes like `@up.edu.ph.evil.com` and subdomains are rejected).
- **Users** register at `/register` and log in at `/login`. Self-registered accounts get the role `student`.
- **Admins** (roles `admin` and `personnel`) log in only at `/admin/login`. The two logins are separate: an admin account is rejected at `/login`, and a user account is rejected at `/admin/login`.
- Registration can never create an admin. Admins, faculty, and staff accounts are made from the terminal:

  ```
  flask --app app.py create-account someone@up.edu.ph --role admin
  ```

  Roles: `student`, `faculty`, `staff`, `personnel`, `admin` (default is `admin`). Running it for an email that already exists resets that account's password and role. Run it inside `app/` with the venv active and MySQL running.
- Passwords are stored hashed (`werkzeug.security`), never in plain text.
- Before any real deployment, set a real secret key: `SECRET_KEY=a-long-random-string` (PowerShell: `$env:SECRET_KEY="..."; python app.py`). The built-in default is for development only.

### Sample data

`05_seed.sql` contains sample users (an admin, two students, a faculty member) so the demo data has owners, but they **cannot log in**: their stored passwords are placeholders and their emails may not be `@up.edu.ph`. Create your own accounts as described above. What each role can do:

| Role       | Can do                                               |
| ---------- | ---------------------------------------------------- |
| admin      | review claims, release items, mark stored, dashboard |
| personnel  | same as admin (uses the admin login)                 |
| student / faculty / staff | report lost and found items, claim items, see matches |

### Mac / Linux

```
brew install mysql python && brew services start mysql      # Linux: apt install mysql-server python3-venv
bash db/build.sh
cd app && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python app.py
# in a second terminal, to create your admin account:
cd app && source venv/bin/activate && flask --app app.py create-account yourname@up.edu.ph
```

## Troubleshooting

| Problem                                                                      | Fix                                                                                                                                           |
| ---------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `No module named 'pymysql'`                                                  | You skipped `pip install -r requirements.txt`, or used a different Python. Use `run_app.bat`.                                                 |
| `Can't connect to MySQL server`                                              | XAMPP MySQL isn't started (must be green), or port 3306 is taken.                                                                             |
| `Access denied for user 'root'`                                              | Your root has a password. Set env vars: `DB_PASS=yourpassword` (see below).                                                                   |
| `Unknown database 'lfms'`                                                    | Step 3 wasn't done. Run `db\build.bat`.                                                                                                       |
| `requirements.txt` not found                                                 | Your terminal isn't in the `app` folder. Run `dir`: you should see `app.py`.                                                                  |
| Browser says "This site can't be reached" / "refused to connect"             | The app isn't running. Start it with `run_app.bat` (or `python app.py`) and wait for `Running on http://127.0.0.1:5000`.                       |
| "Invalid email or password" with the right password                          | Wrong login page (admins use `/admin/login`, everyone else `/login`), or the email isn't `@up.edu.ph`. Sample-data users have no valid password. |
| `Working outside of request context` in a script                             | Database helpers need a Flask request context. Wrap the code in `with app.test_request_context():` (see `create_account` in `app.py`).         |
| MySQL Workbench says `Unknown system variable 'explain_json_format_version'` | New Workbench vs XAMPP's MariaDB mismatch. Not your fault. Use phpMyAdmin (XAMPP > MySQL **Admin**), DBeaver, or the XAMPP **Shell** instead. |
| Photos disappear                                                             | Uploads are saved in `app/static/uploads/` (git-ignored, local only).                                                                         |

### DB connection settings

Defaults match XAMPP. Override with environment variables if yours differ: `DB_HOST=127.0.0.1  DB_PORT=3306  DB_USER=root  DB_PASS=  DB_NAME=lfms` PowerShell: `$env:DB_PASS="secret"; python app.py`

## Database files (`db/`, run in order)

| File              | What                                                                                                                                                          |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `01_schema.sql`   | Tables, PK/FK, constraints, indexes. **Drops and recreates `lfms`** (dev only, and it deletes every account, so re-run `create-account` after rebuilding).   |
| `02_views.sql`    | Public views (hide private details) + admin dashboard/analytics views                                                                                         |
| `03_matching.sql` | `sp_suggest_matches_for_lost/found` (weighted score, threshold 40)                                                                                            |
| `04_triggers.sql` | Activity log, notifications, status changes, auto-matching                                                                                                    |
| `05_seed.sql`     | Sample data (replace placeholder locations with the official list)                                                                                            |
| `lfms_all.sql`    | All five above joined, as a one-shot fallback. **Don't edit it.** Regenerate after changing a 0x file: `cat db/0*.sql > db/lfms_all.sql` (Git Bash/Mac/Linux) |

## Team workflow

- **Everyone runs their own local DB.** Never edit a shared live DB. The `.sql` files in Git are the source of truth.
- To change the DB: edit the `.sql` file, rebuild locally, test, then open a PR.
- **Branch per task**, never push straight to `main`:

  ```
  git checkout -b feat/short-name
  git add .
  git commit -m "area: what you changed"
  git push -u origin feat/short-name
  ```

  Then open a Pull Request on GitHub. One teammate reviews before merging.

- Before every PR: run `db\build.bat`, then `python smoke_test.py` (inside `app/`). If either fails, don't merge. (The smoke test writes rows, and it needs the sample data, so rebuild the DB before and after; it logs in by writing the session, since real login needs a password.)
- Pull often: `git checkout main && git pull`.
- To avoid merge conflicts, tell the group chat before editing a file someone else is working in.
- The app records who acted in the audit log by setting `@current_user_id` per connection (`app/db.py`). Keep that when adding routes. Code that runs outside a web request (like the `create-account` command) must wrap its database calls in `with app.test_request_context():`.

## First push (repo owner only)

1. On github.com create an **empty** repo (no README), then add teammates under **Settings > Collaborators**.
2. In a terminal inside this folder:

   ```
   git init
   git add .
   git commit -m "init: LFMS database and Flask app"
   git branch -M main
   git remote add origin <repo-url>
   git push -u origin main
   ```

## Where to help (suggested split)

- **Auth extras**: email verification (confirmation link), password reset, login rate limiting, CSRF protection. (Real login, registration, separate admin login, and the `@up.edu.ph` restriction are done.)
- **UI**: done (BalikUP card-grid redesign). Open: a public item name for found items, a real 404 for photos, accessibility pass.
- **Admin extras**: manage users/reports/claims. (Approving a claim now auto-rejects the other pending claims on that item.)
- **Database**: add `released_by_admin_id` to `claim`, a public `item_name` for found items, more indexes and EXPLAIN checks.
- **Docs and demo**: final report, slides, ERD updates.

## Known gaps

- No CSRF protection or login rate limiting.
- The `@up.edu.ph` check only looks at the text of the email; emails are not verified, so someone could register with an address they don't own.
- Found items have no public title, so keyword search on them only matches category/location. Searching the private description would leak hidden details.
- The schema stores `reviewed_by_admin_id` but not *who released* the item.

## Differences from the ERD (decide as a team)

- `MATCH` is a reserved word, so the table is `item_match`.
- `USER` is reserved in some databases, so it's `app_user`.
- `ACTIVITY_LOG.timestamp` is `logged_at`.
- `FOUND_REPORT` has no `item_name` (see Known gaps).
