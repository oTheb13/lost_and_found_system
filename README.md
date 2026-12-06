# UP Mindanao Lost & Found Management System (LFMS)

DS 187 Final Project. MySQL/MariaDB database + a bare-bones Flask app.

```
lfms/
├─ db/            SQL scripts (schema, views, matching, triggers, seed) + build scripts
├─ app/           Flask app (routes, templates, smoke test)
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
5. Open **http://127.0.0.1:5000** and log in with one of the [test accounts](#test-accounts) below (for example `admin.test@up.edu.ph` / `LfmsTest123` at **http://127.0.0.1:5000/admin/login**).

You only need to rebuild the database (step 3) when the `db/` files change or you want clean sample data. Otherwise, start MySQL, run the app, and open the browser.

### Test accounts

`db/05_seed.sql` creates these **dev-only** accounts. They all use the password **`LfmsTest123`**:

| Email                      | Role      | Log in at      |
| -------------------------- | --------- | -------------- |
| `admin.test@up.edu.ph`     | admin     | `/admin/login` |
| `personnel.test@up.edu.ph` | personnel | `/admin/login` |
| `juan.test@up.edu.ph`      | student   | `/login`       |
| `maria.test@up.edu.ph`     | student   | `/login`       |
| `pedro.test@up.edu.ph`     | faculty   | `/login`       |
| `staff.test@up.edu.ph`     | staff     | `/login`       |

The password and its hashes are public in this repo. **Never load this seed on a real or deployed database.** Don't reuse a real password for these accounts either.

What each role can do:

| Role                      | Can do                                                |
| ------------------------- | ----------------------------------------------------- |
| admin                     | review claims, release items, mark stored, dashboard  |
| personnel                 | same as admin (uses the admin login)                  |
| student / faculty / staff | report lost and found items, claim items, see matches |

Keep the first four users in `05_seed.sql` in this order: the sample reports in the seed and `smoke_test.py` refer to them by ID (1 = admin, 2 and 3 = students, 4 = faculty).

### Accounts and login

- **Only emails ending in `@up.edu.ph`** can register or log in (exact domain; lookalikes like `@up.edu.ph.evil.com` and subdomains are rejected).
- **Users** register at `/register` and log in at `/login`. Self-registered accounts get the role `student`.
- **Admins** (roles `admin` and `personnel`) log in only at `/admin/login`. The two logins are separate: an admin account is rejected at `/login`, and a user account is rejected at `/admin/login`.
- Registration can never create an admin. To make extra admin, faculty, or staff accounts (or reset a password), use the terminal command, inside `app/` with the venv active and MySQL running:

  ```
  venv\Scripts\activate
  flask --app app.py create-account someone@up.edu.ph --role admin
  ```

  Roles: `student`, `faculty`, `staff`, `personnel`, `admin` (default is `admin`). It asks for a password twice (nothing shows as you type; minimum 8 characters). Running it for an email that already exists resets that account's password and role.
- Passwords are stored hashed (`werkzeug.security`), never in plain text.
- Before any real deployment, set a real secret key: `SECRET_KEY=a-long-random-string` (PowerShell: `$env:SECRET_KEY="..."; python app.py`). The built-in default is for development only.

### Mac / Linux

```
brew install mysql python && brew services start mysql      # Linux: apt install mysql-server python3-venv
bash db/build.sh
cd app && python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt && python app.py
# optional, in a second terminal, to create an extra account:
cd app && source venv/bin/activate && flask --app app.py create-account someone@up.edu.ph
```

## Troubleshooting

| Problem                                                                      | Fix                                                                                                                                                  |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `No module named 'pymysql'`                                                  | You skipped `pip install -r requirements.txt`, or used a different Python. Use `run_app.bat`.                                                        |
| `Can't connect to MySQL server`                                              | XAMPP MySQL isn't started (must be green), or port 3306 is taken.                                                                                    |
| `Access denied for user 'root'`                                              | Your root has a password. Set env vars: `DB_PASS=yourpassword` (see below).                                                                          |
| `Unknown database 'lfms'`                                                    | Step 3 wasn't done. Run `db\build.bat`.                                                                                                              |
| `requirements.txt` not found                                                 | Your terminal isn't in the `app` folder. Run `dir`: you should see `app.py`.                                                                         |
| `'venv\Scripts\activate' is not recognized`                                  | Your terminal isn't in the `app` folder, or `venv` doesn't exist yet. Run the manual commands in Quick start step 4 (`python -m venv venv` first).   |
| Browser says "This site can't be reached" / "refused to connect"             | The app isn't running. Start it with `run_app.bat` (or `python app.py`) and wait for `Running on http://127.0.0.1:5000`.                              |
| "Invalid email or password" with the right password                          | Wrong login page (admins use `/admin/login`, everyone else `/login`), the email isn't `@up.edu.ph`, or the database was rebuilt and the account is gone. |
| `Working outside of request context` in a script                             | Database helpers need a Flask request context. Wrap the code in `with app.test_request_context():` (see `create_account` in `app.py`).                |
| MySQL Workbench says `Unknown system variable 'explain_json_format_version'` | New Workbench vs XAMPP's MariaDB mismatch. Not your fault. Use phpMyAdmin (XAMPP > MySQL **Admin**), DBeaver, or the XAMPP **Shell** instead.        |
| Photos disappear                                                             | Uploads are saved in `app/static/uploads/` (git-ignored, local only).                                                                                |

### DB connection settings

Defaults match XAMPP. Override with environment variables if yours differ: `DB_HOST=127.0.0.1  DB_PORT=3306  DB_USER=root  DB_PASS=  DB_NAME=lfms` PowerShell: `$env:DB_PASS="secret"; python app.py`

## Database files (`db/`, run in order)

| File              | What                                                                                                                                                                                         |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `01_schema.sql`   | Tables, PK/FK, constraints, indexes. **Drops and recreates `lfms`** (dev only). Rebuilding deletes every account you created by registering or with `create-account`; the test accounts come back. |
| `02_views.sql`    | Public views (hide private details) + admin dashboard/analytics views                                                                                                                        |
| `03_matching.sql` | `sp_suggest_matches_for_lost/found` (weighted score, threshold 40)                                                                                                                           |
| `04_triggers.sql` | Activity log, notifications, status changes, auto-matching                                                                                                                                   |
| `05_seed.sql`     | Sample data, including the dev-only [test accounts](#test-accounts) (replace placeholder locations with the official list)                                                                   |
| `lfms_all.sql`    | All five above joined, as a one-shot fallback. **Don't edit it.** Regenerate after changing a 0x file: `cat db/0*.sql > db/lfms_all.sql` (Git Bash/Mac/Linux) or `copy /b db\0*.sql db\lfms_all.sql` (Windows cmd) |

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

- Before every PR: run `db\build.bat`, then `python smoke_test.py` (inside `app/`). If either fails, don't merge. The smoke test skips the login page and writes the session directly (see `login()` in `smoke_test.py`), so it doesn't need passwords. It writes rows, so rebuild the DB afterwards to get clean sample data.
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
- **Admin extras**: manage users/reports/claims; auto-reject other pending claims when one is approved.
- **Database**: add `released_by_admin_id` to `claim`, a public `item_name` for found items, more indexes and EXPLAIN checks.

## Known gaps

- No CSRF protection or login rate limiting.
- The `@up.edu.ph` check only looks at the text of the email; emails are not verified, so someone could register with an address they don't own.
- The seed test accounts share a publicly known password (dev only, see [Test accounts](#test-accounts)).
- Found items have no public title, so keyword search on them only matches category/location. Searching the private description would leak hidden details.
- The schema stores `reviewed_by_admin_id` but not *who released* the item.

## Differences from the ERD (decide as a team)

- `MATCH` is a reserved word, so the table is `item_match`.
- `USER` is reserved in some databases, so it's `app_user`.
- `ACTIVITY_LOG.timestamp` is `logged_at`.
- `FOUND_REPORT` has no `item_name` (see Known gaps).
