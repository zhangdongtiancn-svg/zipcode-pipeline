import csv
import sqlite3

con = sqlite3.connect("data/zipcode.db")
con.execute("DROP TABLE IF EXISTS utf_ken_all")
con.execute("""
    CREATE TABLE utf_ken_all (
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
with open("data/utf_ken_all.csv", encoding="utf-8", newline="") as f:
    for row in csv.reader(f):
        total += 1
        if len(row) != 15:
            bad += 1
            continue
        con.execute(
            "INSERT INTO utf_ken_all VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [total] + row,
        )
con.commit()
con.close()

con = sqlite3.connect("data/zipcode.db")
loaded = con.execute("SELECT COUNT(*) FROM utf_ken_all").fetchone()[0]
con.close()

print("件数:", total)
print("15列でない行:", bad)
print("登録件数:", loaded)