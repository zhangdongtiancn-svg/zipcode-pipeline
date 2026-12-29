"""CSVをSQLiteに取り込む共通処理。"""
import csv
import sqlite3
import sys

DB_PATH = "data/zipcode.db"
COLUMN_COUNT = 15


def load_csv(csv_path, encoding, table, db_path=DB_PATH, allow_empty=False):
    """CSVを原文のまま取り込む。毎回作り直すので、再実行しても結果は同じ。

    差分ファイルは0件の月もありうるので、allow_empty=True で0件を許す。
    """
    con = sqlite3.connect(db_path)
    con.execute(f"DROP TABLE IF EXISTS {table}")
    con.execute(f"""
        CREATE TABLE {table} (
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
    with open(csv_path, encoding=encoding, newline="") as f:
        for row in csv.reader(f):
            total += 1
            if len(row) != COLUMN_COUNT:
                bad += 1
                continue
            con.execute(
                f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                [total] + row,
            )
    con.commit()
    con.close()

    # 接続し直して数えることで、コミット漏れも検出する
    con = sqlite3.connect(db_path)
    loaded = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    con.close()

    print("件数:", total)
    print("15列でない行:", bad)
    print("登録件数:", loaded)
    if (total == 0 and not allow_empty) or bad or loaded != total:
        print("取込件数に異常があります")
        sys.exit(1)
