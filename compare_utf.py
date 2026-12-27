import sqlite3
import sys

COLUMNS = """lg_code, old_zip, zip, pref_kana, city_kana, town_kana,
    pref, city, town, multi_zip_flag, koaza_flag, chome_flag,
    multi_town_flag, update_status, change_reason"""


def count_rows(con, table):
    return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def count_diff(con, left, right):
    sql = f"""
        SELECT COUNT(*) FROM (
            SELECT {COLUMNS} FROM {left}
            EXCEPT
            SELECT {COLUMNS} FROM {right}
        )
    """
    return con.execute(sql).fetchone()[0]


con = sqlite3.connect("data/zipcode.db")
ours = count_rows(con, "ken_all_clean")
official = count_rows(con, "utf_ken_all")
only_ours = count_diff(con, "ken_all_clean", "utf_ken_all")
only_official = count_diff(con, "utf_ken_all", "ken_all_clean")
before = count_diff(con, "ken_all_merged", "utf_ken_all")
con.close()

print("加工結果:", ours, "公式:", official)
print("加工結果だけにある行:", only_ours)
print("公式だけにある行:", only_official)
print("参考・変換前の不一致:", before)

if ours != official or only_ours or only_official:
    print("不一致があります")
    sys.exit(1)
print("完全に一致しました")
