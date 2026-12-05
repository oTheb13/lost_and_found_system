"""Import the cleaned office-logbook data into LFMS.

Run inside the app folder, with MySQL running and the venv active:

    python import_real_data.py              preview only, writes nothing
    python import_real_data.py --apply      replace the reports and claims with the logbook data
    python import_real_data.py other.csv    use a different file

Which file it reads: ../data/real_data.csv (full names, kept off GitHub) if you have it,
otherwise ../data/real_data_anonymized.csv (initials, safe to share).

What --apply does
  * DELETES every lost report, found report, claim, match, notification and audit-log row.
  * KEEPS real accounts (anyone who registered or was made with create-account),
    categories, storage offices, views and triggers.
  * DELETES the sample users from 05_seed.sql (@example.com) and any earlier import.
  * Adds one "Office Logbook" account (role personnel) and one account per person in the
    logbook. These accounts have no valid password, so nobody can log in as them.
  * Adds any location from the CSV that is not in the location table yet.

CSV columns: kind (claimed | found | lost), date, item, person, location, note.
Extra columns (like "check") are ignored.
"""
import argparse, csv, os, re, sys
from collections import Counter
from datetime import datetime

import pymysql

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
IMPORT_DOMAIN = "import.invalid"          # reserved TLD: can never be a real mailbox
SAMPLE_DOMAIN = "example.com"             # the sample users from db/05_seed.sql
UNUSABLE_HASH = "!imported-account"       # not a valid hash, so password login always fails
NEW_LOCATION_ZONE = "Imported from logbook"
WIPE = ["verification_answer", "verification_question", "claim", "item_match",
        "notification", "activity_log", "lost_report", "found_report"]

# first match wins; values are category_name values in the category table
CATEGORY_RULES = [
    (r"umbrella", "Umbrellas"),
    (r"wallet|purse", "Wallets"),
    (r"\bkeys?\b", "Keys"),
    (r"\bid\b|\bcard\b|maya", "IDs & Cards"),
    (r"phone|samsung|earbud|airpod|charger|laptop|ipad|tablet|calculator|usb|camera|power ?bank|blackberry|nokia|htc", "Gadgets"),
    (r"jacket|\bcap\b|hoodie|shirt|t-guard", "Clothing"),
    (r"bracelet|watch|glasses|eyeglass", "Accessories"),
    (r"bag|pouch|backpack|tote", "Bags"),
    (r"notebook|binder|pencil|book", "Books & Stationery"),
]
DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%m-%d-%Y", "%m/%d/%y", "%m-%d-%y", "%b %d, %Y", "%B %d, %Y")


def parse_date(text):
    text = (text or "").strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d 12:00:00")
        except ValueError:
            pass
    return None


def guess_category(item):
    for pattern, name in CATEGORY_RULES:
        if re.search(pattern, item.lower()):
            return name
    return "Others"


def split_name(person):
    person = person.strip()
    if "," in person:
        last, first = [p.strip() for p in person.split(",", 1)]
    elif " " in person:
        first, last = person.split(" ", 1)
    else:
        first, last = person, ""
    return first[:50], last[:50]


def connect():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"), password=os.getenv("DB_PASS", ""),
        database=os.getenv("DB_NAME", "lfms"), charset="utf8mb4", autocommit=False)


def default_csv():
    for name in ("real_data.csv", "real_data_anonymized.csv"):
        path = os.path.join(DATA, name)
        if os.path.exists(path):
            return path
    sys.exit("No CSV found. Expected data/real_data.csv or data/real_data_anonymized.csv.")


def main():
    ap = argparse.ArgumentParser(description="Import the office logbook into LFMS.")
    ap.add_argument("csv_file", nargs="?")
    ap.add_argument("--apply", action="store_true", help="really write to the database")
    ap.add_argument("--yes", action="store_true", help="skip the YES prompt")
    ap.add_argument("--default-location", default="Administration Building",
                    help="used when the CSV has no location (default: %(default)s)")
    args = ap.parse_args()
    path = args.csv_file or default_csv()

    conn = connect()
    cur = conn.cursor()
    cur.execute("SELECT category_id, category_name FROM category")
    cats = {n.lower(): i for i, n in cur.fetchall()}
    cur.execute("SELECT location_id, location_name FROM location")
    locs = {n.lower(): i for i, n in cur.fetchall()}
    if "others" not in cats:
        sys.exit("The category table has no 'Others' row. Add it or change CATEGORY_RULES.")

    rows, problems = [], []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for n, r in enumerate(csv.DictReader(fh), start=2):
            r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
            if not any(r.values()):
                continue
            kind, item, when = r.get("kind", "").lower(), r.get("item", ""), parse_date(r.get("date"))
            if kind not in ("claimed", "found", "lost"):
                problems.append(f"row {n}: kind must be claimed, found or lost (got '{kind}')"); continue
            if not item:
                problems.append(f"row {n}: item is empty"); continue
            if not when:
                problems.append(f"row {n}: can't read date '{r.get('date')}'"); continue
            cat = guess_category(item)
            rows.append(dict(kind=kind, item=item, when=when, person=r.get("person", ""),
                             loc=r.get("location") or args.default_location,
                             cat=cats.get(cat.lower(), cats["others"]),
                             cat_name=cat if cat.lower() in cats else "Others", note=r.get("note", "")))
    rows.sort(key=lambda r: r["when"])           # oldest first, so ids follow the calendar

    people = []
    for r in rows:
        if r["person"] and r["person"] not in people:
            people.append(r["person"])
    new_locs = sorted({r["loc"] for r in rows if r["loc"].lower() not in locs})

    print(f"File: {os.path.relpath(path)}")
    print(f"Read {len(rows)} usable rows: " + ", ".join(f"{c} {k}" for k, c in Counter(r['kind'] for r in rows).items()))
    print("Categories guessed:", dict(Counter(r["cat_name"] for r in rows)))
    print(f"{len(people)} different people")
    if new_locs:
        print("New locations that will be added:", new_locs)
    if problems:
        print("\nProblems:"); [print("  " + p) for p in problems]
    if not args.apply:
        print("\nPreview only. Nothing was written. Re-run with --apply when the numbers look right.")
        return
    if problems:
        sys.exit("\nFix the problems above first (nothing was written).")
    if not args.yes and input("\nThis DELETES all current reports and claims, then imports the logbook.\n"
                              "Accounts that registered for real are kept. Type YES to continue: ") != "YES":
        sys.exit("Cancelled.")

    cur.execute("SET FOREIGN_KEY_CHECKS = 0")
    cur.execute("SET @current_user_id = NULL")
    for t in WIPE:
        cur.execute(f"TRUNCATE TABLE {t}")
    cur.execute("SET FOREIGN_KEY_CHECKS = 1")
    cur.execute("DELETE FROM app_user WHERE email LIKE %s OR email LIKE %s",
                (f"%@{SAMPLE_DOMAIN}", f"%@{IMPORT_DOMAIN}"))

    def add_user(first, last, email, role):
        cur.execute("INSERT INTO app_user (first_name,last_name,email,password_hash,role) VALUES (%s,%s,%s,%s,%s)",
                    (first, last, email, UNUSABLE_HASH, role))
        return cur.lastrowid

    office = add_user("Office", "Logbook", f"logbook@{IMPORT_DOMAIN}", "personnel")
    uid = {}
    for i, p in enumerate(people, start=1):
        first, last = split_name(p)
        uid[p] = add_user(first, last, f"p{i:04d}@{IMPORT_DOMAIN}", "student")

    for name in new_locs:
        cur.execute("INSERT INTO location (location_name, building_or_zone) VALUES (%s,%s)", (name, NEW_LOCATION_ZONE))
        locs[name.lower()] = cur.lastrowid

    cur.execute("SELECT storage_id FROM storage_location ORDER BY (office_name='Security Office') DESC, storage_id LIMIT 1")
    s = cur.fetchone()
    storage = s[0] if s else None

    n_lost = n_found = 0
    for r in rows:
        owner, where = uid.get(r["person"], office), locs[r["loc"].lower()]
        if r["kind"] == "lost":
            n_lost += 1
            cur.execute("""INSERT INTO lost_report (user_id,category_id,location_id,item_name,description,date_lost,created_at)
                           VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                        (owner, r["cat"], where, r["item"][:100], r["note"] or r["item"], r["when"], r["when"]))
            continue
        n_found += 1
        cur.execute("""INSERT INTO found_report (finder_user_id,category_id,location_id,storage_id,description,
                       date_found,status,created_at) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (office, r["cat"], where, storage, r["item"] + (f" ({r['note']})" if r["note"] else ""),
                     r["when"], "Stored" if storage else "Reported", r["when"]))
        fid = cur.lastrowid
        if r["kind"] == "found":
            for q in ("What distinctive mark is on the item?", "Where was the item lost or last seen?"):
                cur.execute("INSERT INTO verification_question (found_id,question_text) VALUES (%s,%s)", (fid, q))
        else:
            cur.execute("""INSERT INTO claim (found_id,lost_id,claimant_user_id,proof_of_ownership,status,
                           reviewed_by_admin_id,claimed_at) VALUES (%s,NULL,%s,%s,'Approved',%s,%s)""",
                        (fid, owner, "Imported from the office logbook", office, r["when"]))
    # setting released_at fires the trigger that marks each item Returned
    cur.execute("UPDATE claim SET released_at = claimed_at WHERE status='Approved' AND released_at IS NULL")
    # the triggers also queued notifications for the logbook accounts; nobody can read them, so drop them
    cur.execute("DELETE FROM notification WHERE user_id IN (SELECT user_id FROM app_user WHERE email LIKE %s)",
                (f"%@{IMPORT_DOMAIN}",))
    conn.commit()
    print(f"\nDone. Imported {n_lost} lost reports, {n_found} found items ({sum(1 for r in rows if r['kind']=='claimed')} already returned), "
          f"{len(people)} people, {len(new_locs)} new locations. Restart the app.")


if __name__ == "__main__":
    main()
