"""出力: マスタをCP932のCSVに書き出す。

書き出す前に、CP932で表現できない文字がないかを全件調べる。
1文字でもあればファイルを作らず、場所を一覧にして終了コード1を返す。
"""
import csv
import os
import sqlite3
import sys

from clean_records import unify_symbols
from compare_utf import COLUMNS
from loader import DB_PATH

OUTPUT = "data/zip_master_cp932.csv"
COLUMN_NAMES = [name.strip() for name in COLUMNS.split(",")]
ZIP = COLUMN_NAMES.index("zip")


def find_unencodable(rows):
    """CP932で表現できない文字を (郵便番号, 列名, 文字) の一覧で返す。"""
    found = []
    for row in rows:
        for name, value in zip(COLUMN_NAMES, row):
            for char in value:
                try:
                    char.encode("cp932")
                except UnicodeEncodeError:
                    found.append((row[ZIP], name, char))
    return found


def write_csv(rows, path):
    """別名で書いてから置き換えるので、途中で失敗しても前回のファイルは残る。"""
    temp_path = f"{path}.tmp"
    with open(temp_path, "w", encoding="cp932", newline="") as f:
        csv.writer(f, quoting=csv.QUOTE_ALL).writerows(rows)
    os.replace(temp_path, path)


def read_back(path):
    """書き出したファイルを読み直す。記号はマスタと同じ文字にそろえる。"""
    with open(path, encoding="cp932", newline="") as f:
        return [tuple(unify_symbols(value) for value in row) for row in csv.reader(f)]


def main():
    con = sqlite3.connect(DB_PATH)
    rows = con.execute(
        f"SELECT {COLUMNS} FROM zip_master ORDER BY lg_code, zip, town_kana, town"
    ).fetchall()
    con.close()

    found = find_unencodable(rows)
    print("対象件数:", len(rows))
    print("CP932で表現できない文字:", len(found))
    if found:
        for zip_code, name, char in found[:20]:
            print(f"  {zip_code} {name}: {char} (U+{ord(char):04X})")
        print("出力を中止しました")
        sys.exit(1)

    write_csv(rows, OUTPUT)
    if read_back(OUTPUT) != rows:
        print("書き出した内容がマスタと一致しません")
        sys.exit(1)
    print("出力しました:", OUTPUT)
    print("読み直して、マスタとの一致を確認しました")


if __name__ == "__main__":
    main()
