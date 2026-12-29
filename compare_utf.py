"""突合: 加工結果と公式UTF-8版を、15項目すべて・双方向で比べる。"""
import sqlite3
import sys

COLUMNS = """lg_code, old_zip, zip, pref_kana, city_kana, town_kana,
    pref, city, town, multi_zip_flag, koaza_flag, chome_flag,
    multi_town_flag, update_status, change_reason"""


def count_rows(con, table):
    return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def count_diff(con, left, right):
    """leftにあってrightにない行の数を返す。"""
    sql = f"""
        SELECT COUNT(*) FROM (
            SELECT {COLUMNS} FROM {left}
            EXCEPT
            SELECT {COLUMNS} FROM {right}
        )
    """
    return con.execute(sql).fetchone()[0]


def is_same(con, ours, official):
    """2つのテーブルを比べて件数を表示し、完全に一致すればTrueを返す。"""
    ours_count = count_rows(con, ours)
    official_count = count_rows(con, official)
    only_ours = count_diff(con, ours, official)
    only_official = count_diff(con, official, ours)
    print("加工結果:", ours_count, "公式:", official_count)
    print("加工結果だけにある行:", only_ours)
    print("公式だけにある行:", only_official)
    return ours_count == official_count and only_ours == 0 and only_official == 0


def main():
    con = sqlite3.connect("data/zipcode.db")
    same = is_same(con, "ken_all_clean", "utf_ken_all")
    # 変換前とも比べ、突合処理が不一致を検出できることを確かめる
    print("参考・変換前の不一致:", count_diff(con, "ken_all_merged", "utf_ken_all"))
    con.close()
    if not same:
        print("不一致があります")
        sys.exit(1)
    print("完全に一致しました")


if __name__ == "__main__":
    main()
