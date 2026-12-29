"""突合: 加工結果と公式UTF-8版を、15項目すべて・双方向で比べる。"""
import sqlite3
import sys

COLUMNS = """lg_code, old_zip, zip, pref_kana, city_kana, town_kana,
    pref, city, town, multi_zip_flag, koaza_flag, chome_flag,
    multi_town_flag, update_status, change_reason"""


def count_rows(con, table):
    return con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def count_diff(con, left, right):
    """leftの行のうち、rightにないか、重複の回数が違うものの種類数を返す。

    EXCEPTは重複した行を1行にまとめるため、行だけを比べると
    「A,A,B」と「A,B,B」を一致と誤判定する。回数も一緒に比べて防ぐ。
    """
    sql = f"""
        SELECT COUNT(*) FROM (
            SELECT {COLUMNS}, COUNT(*) FROM {left} GROUP BY {COLUMNS}
            EXCEPT
            SELECT {COLUMNS}, COUNT(*) FROM {right} GROUP BY {COLUMNS}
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
    print("加工結果側の不一致:", only_ours)
    print("公式側の不一致:", only_official)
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
