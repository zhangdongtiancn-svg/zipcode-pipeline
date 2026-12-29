"""差分反映のリハーサル。

公式の全データから当月の差分を逆算して前月版を作り、差分を2回適用して、
どちらも公式の全データに一致するかを確かめる。本番のDBは変更しない。

python rehearse_diff.py 2611
"""
import sqlite3
import sys

from compare_utf import COLUMNS, count_rows, is_same
from loader import load_csv
from master import KEY, apply_diff, create_master

REHEARSAL_DB = "data/rehearsal.db"


def previous_month(yymm):
    year, month = int(yymm[:2]), int(yymm[2:])
    if month == 1:
        return f"{(year - 1) % 100:02d}12"
    return f"{year:02d}{month - 1:02d}"


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    yymm = sys.argv[1]
    load_csv("data/utf_ken_all.csv", "utf-8", "official", REHEARSAL_DB)
    load_csv(f"data/utf_add_{yymm}.csv", "utf-8", "utf_add", REHEARSAL_DB, True)
    load_csv(f"data/utf_del_{yymm}.csv", "utf-8", "utf_del", REHEARSAL_DB, True)

    con = sqlite3.connect(REHEARSAL_DB)
    con.execute("DROP TABLE IF EXISTS previous")
    con.execute(f"CREATE TABLE previous AS SELECT {COLUMNS} FROM official")
    con.execute(f"DELETE FROM previous WHERE ({KEY}) IN (SELECT {KEY} FROM utf_add)")
    con.execute(f"INSERT INTO previous SELECT {COLUMNS} FROM utf_del")
    con.commit()
    create_master(con, "previous", previous_month(yymm))
    print("逆算した前月版:", count_rows(con, "zip_master"))

    results = []
    for times in (1, 2):
        deleted, added = apply_diff(con, yymm)
        print(f"--- {times}回目の適用: 廃止 {deleted} 追加 {added}")
        results.append(is_same(con, "zip_master", "official"))
    con.close()
    if not all(results):
        print("不一致があります")
        sys.exit(1)
    print("1回目・2回目とも完全に一致しました")


if __name__ == "__main__":
    main()
