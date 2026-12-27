import csv
import sqlite3

con = sqlite3.connect("data/zipcode.db")
con.execute("DROP TABLE IF EXISTS ken_all_raw")
con.execute("""
    CREATE TABLE ken_all_raw (
        line_no         INTEGER PRIMARY KEY,
        lg_code         TEXT,
        old_zip         TEXT,
        zip             TEXT,
        pref_kana       TEXT,
        city_kana       TEXT,
        town_kana       TEXT,
        pref            TEXT,
        city            TEXT,
        town            TEXT,
        multi_zip_flag  TEXT,
        koaza_flag      TEXT,
        chome_flag      TEXT,
        multi_town_flag TEXT,
        update_status   TEXT,
        change_reason   TEXT
    )
""")

total = 0
bad = 0
with open("data/KEN_ALL.CSV", encoding="cp932", newline="") as f:
    for row in csv.reader(f):
        total += 1
        if len(row) != 15:
            bad += 1
            continue
        con.execute(
            "INSERT INTO ken_all_raw VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [total] + row,
        )
con.commit()
con.close()

con = sqlite3.connect("data/zipcode.db")
loaded = con.execute("SELECT COUNT(*) FROM ken_all_raw").fetchone()[0]
con.close()

print("件数:", total)
print("15列でない行:", bad)
print("登録件数:", loaded)