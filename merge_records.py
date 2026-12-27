import sqlite3

KANA = 6
TOWN = 9

con = sqlite3.connect("data/zipcode.db")
con.execute("DROP TABLE IF EXISTS ken_all_merged")
con.execute("CREATE TABLE ken_all_merged AS SELECT * FROM ken_all_raw WHERE 0")
rows = con.execute("SELECT * FROM ken_all_raw ORDER BY line_no").fetchall()

buf = None
prev_kana = None
for row in rows:
    if buf is None:
        buf = list(row)
    else:
        buf[TOWN] += row[TOWN]
        if row[KANA] != prev_kana:
            buf[KANA] += row[KANA]
    prev_kana = row[KANA]
    if buf[TOWN].count("（") > buf[TOWN].count("）"):
        continue
    con.execute(
        "INSERT INTO ken_all_merged VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        buf,
    )
    buf = None

if buf is not None:
    raise ValueError(f"閉じ括弧がありません: line_no={buf[0]}")
con.commit()
con.close()

con = sqlite3.connect("data/zipcode.db")
merged = con.execute("SELECT COUNT(*) FROM ken_all_merged").fetchone()[0]
con.close()

print("結合前:", len(rows))
print("結合後:", merged)