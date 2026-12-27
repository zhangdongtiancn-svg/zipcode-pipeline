import sqlite3

import pytest

from loader import load_csv

GOOD = '01101,"060  ","0600000","ｱ","ｲ","ｳ","県","市","町",0,0,0,0,0,0\r\n'


def test_郵便番号の先頭の0が残る(tmp_path):
    csv_file = tmp_path / "in.csv"
    db_file = tmp_path / "test.db"
    csv_file.write_bytes(GOOD.encode("cp932"))

    load_csv(csv_file, "cp932", "t", db_file)

    con = sqlite3.connect(db_file)
    assert con.execute("SELECT zip, old_zip FROM t").fetchall() == [("0600000", "060  ")]
    con.close()


def test_再実行しても件数が増えない(tmp_path):
    csv_file = tmp_path / "in.csv"
    db_file = tmp_path / "test.db"
    csv_file.write_bytes(GOOD.encode("cp932"))

    load_csv(csv_file, "cp932", "t", db_file)
    load_csv(csv_file, "cp932", "t", db_file)

    con = sqlite3.connect(db_file)
    assert con.execute("SELECT COUNT(*) FROM t").fetchone() == (1,)
    con.close()


def test_列数が違う行があれば終了コード1(tmp_path):
    csv_file = tmp_path / "in.csv"
    csv_file.write_bytes((GOOD + "a,b,c\r\n").encode("cp932"))

    with pytest.raises(SystemExit) as e:
        load_csv(csv_file, "cp932", "t", tmp_path / "test.db")
    assert e.value.code == 1
