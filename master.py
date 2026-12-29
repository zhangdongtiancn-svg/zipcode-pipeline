"""差分反映: 郵便番号マスタの作成、毎月の差分の適用、公式版との照合。

python master.py init 2611      加工結果からマスタを作る（2026年11月版）
python master.py apply 2612     12月分の追加・廃止を適用する
python master.py verify <CSV>   公式の全データと突き合わせる
"""
import sqlite3
import sys

from compare_utf import COLUMNS, count_rows, is_same
from loader import DB_PATH, load_csv

# 行を特定する9項目。廃止データは更新表示が「2」に変わるので、フラグは含めない
KEY = "lg_code, old_zip, zip, pref_kana, city_kana, town_kana, pref, city, town"


def next_month(yymm):
    year, month = int(yymm[:2]), int(yymm[2:])
    if month == 12:
        return f"{(year + 1) % 100:02d}01"
    return f"{year:02d}{month + 1:02d}"


def create_master(con, source, yymm):
    """sourceテーブルを、yymm時点のマスタとして登録する。"""
    con.execute("DROP TABLE IF EXISTS zip_master")
    con.execute("DROP TABLE IF EXISTS master_state")
    con.execute(f"CREATE TABLE zip_master AS SELECT {COLUMNS} FROM {source}")
    con.execute("CREATE TABLE master_state (yymm TEXT)")
    con.execute("INSERT INTO master_state VALUES (?)", [yymm])
    con.commit()


def apply_diff(con, yymm):
    """utf_add・utf_del をマスタに反映する。同じ月を何度適用しても結果は同じ。"""
    current = con.execute("SELECT yymm FROM master_state").fetchone()[0]
    if yymm not in (current, next_month(current)):
        raise ValueError(
            f"マスタは{current}版です。適用できるのは{current}か{next_month(current)}です"
        )

    # withの中で例外が起きれば、すべて元に戻る
    with con:
        # 更新表示は当月分だけに付くので、前月の表示を消す
        con.execute("UPDATE zip_master SET update_status = '0', change_reason = '0'")
        # 変更は「旧を廃止＋新を追加」で届くので、必ず廃止を先に行う
        deleted = con.execute(
            f"DELETE FROM zip_master WHERE ({KEY}) IN (SELECT {KEY} FROM utf_del)"
        ).rowcount
        expected = count_rows(con, "utf_del")
        if yymm != current and deleted != expected:
            raise ValueError(f"廃止{expected}件のうち{deleted}件しか見つかりません")
        # 再適用のときに二重登録しないよう、同じ行を消してから追加する
        con.execute(
            f"DELETE FROM zip_master WHERE ({KEY}) IN (SELECT {KEY} FROM utf_add)"
        )
        added = con.execute(
            f"INSERT INTO zip_master SELECT {COLUMNS} FROM utf_add"
        ).rowcount
        con.execute("UPDATE master_state SET yymm = ?", [yymm])
    return deleted, added


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("init", "apply", "verify"):
        print(__doc__)
        sys.exit(1)
    command, value = sys.argv[1:]

    if command == "apply":
        load_csv(f"data/utf_add_{value}.csv", "utf-8", "utf_add", allow_empty=True)
        load_csv(f"data/utf_del_{value}.csv", "utf-8", "utf_del", allow_empty=True)
    if command == "verify":
        load_csv(value, "utf-8", "utf_expected")

    con = sqlite3.connect(DB_PATH)
    if command == "init":
        create_master(con, "ken_all_clean", value)
        print(f"{value}版のマスタを作成しました:", count_rows(con, "zip_master"))
    elif command == "apply":
        before = count_rows(con, "zip_master")
        deleted, added = apply_diff(con, value)
        print("適用前:", before)
        print("廃止:", deleted)
        print("追加:", added)
        print("適用後:", count_rows(con, "zip_master"))
    elif not is_same(con, "zip_master", "utf_expected"):
        print("不一致があります")
        sys.exit(1)
    else:
        print("完全に一致しました")
    con.close()


if __name__ == "__main__":
    main()
