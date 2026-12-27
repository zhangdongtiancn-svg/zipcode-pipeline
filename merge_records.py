"""加工1: 複数行に分割された町域レコードを1行に結合する。"""
import sqlite3

KANA = 6
TOWN = 9


def merge_rows(rows):
    """括弧が閉じるまで次の行をつなげる。rowsは元ファイルの行順であること。"""
    merged = []
    buf = None
    prev_kana = None
    for row in rows:
        if buf is None:
            buf = list(row)
        else:
            buf[TOWN] += row[TOWN]
            # カナは同じ値が繰り返される場合があるので、違うときだけつなげる
            if row[KANA] != prev_kana:
                buf[KANA] += row[KANA]
        prev_kana = row[KANA]
        if buf[TOWN].count("（") > buf[TOWN].count("）"):
            continue
        merged.append(buf)
        buf = None
    if buf is not None:
        raise ValueError(f"閉じ括弧がありません: line_no={buf[0]}")
    return merged


def main():
    con = sqlite3.connect("data/zipcode.db")
    rows = con.execute("SELECT * FROM ken_all_raw ORDER BY line_no").fetchall()
    merged = merge_rows(rows)
    con.execute("DROP TABLE IF EXISTS ken_all_merged")
    con.execute("CREATE TABLE ken_all_merged AS SELECT * FROM ken_all_raw WHERE 0")
    con.executemany(
        "INSERT INTO ken_all_merged VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        merged,
    )
    con.commit()
    con.close()

    print("結合前:", len(rows))
    print("結合後:", len(merged))


if __name__ == "__main__":
    main()
