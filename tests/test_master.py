import sqlite3

import pytest

from master import apply_diff, create_master, next_month

COLS = """lg_code, old_zip, zip, pref_kana, city_kana, town_kana, pref, city, town,
    multi_zip_flag, koaza_flag, chome_flag, multi_town_flag, update_status, change_reason"""


def row(zip_code, town, multi="0", status="0", reason="0"):
    return ("01", "060  ", zip_code, "ア", "イ", "ウ", "県", "市", town,
            "0", "0", "0", multi, status, reason)


def table(con, name, rows):
    con.execute(f"DROP TABLE IF EXISTS {name}")
    con.execute(f"CREATE TABLE {name} ({COLS})")
    con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * 15)})", rows)
    con.commit()


def master(con):
    return sorted(con.execute("SELECT * FROM zip_master").fetchall())


@pytest.fixture
def con():
    con = sqlite3.connect(":memory:")
    table(con, "base", [
        row("0000001", "変更なし"),
        row("0000002", "旧町名"),
        row("0000003", "前月に追加", status="1", reason="5"),
        row("0000004", "フラグ変更"),
    ])
    create_master(con, "base", "2611")
    table(con, "utf_del", [
        row("0000002", "旧町名", status="2", reason="6"),
        row("0000004", "フラグ変更", status="2", reason="6"),
    ])
    table(con, "utf_add", [
        row("0000002", "新町名", status="1", reason="5"),
        row("0000004", "フラグ変更", multi="1", status="1", reason="5"),
        row("0000005", "新規", status="1", reason="2"),
    ])
    yield con
    con.close()


EXPECTED = sorted([
    row("0000001", "変更なし"),
    row("0000002", "新町名", status="1", reason="5"),
    row("0000003", "前月に追加"),
    row("0000004", "フラグ変更", multi="1", status="1", reason="5"),
    row("0000005", "新規", status="1", reason="2"),
])


def test_廃止と追加が反映され前月の更新表示が消える(con):
    assert apply_diff(con, "2612") == (2, 3)
    assert master(con) == EXPECTED


def test_同じ月を2回適用しても結果が変わらない(con):
    apply_diff(con, "2612")
    apply_diff(con, "2612")
    assert master(con) == EXPECTED


def test_月を飛ばすとエラーになりマスタは変わらない(con):
    before = master(con)
    with pytest.raises(ValueError):
        apply_diff(con, "2701")
    assert master(con) == before


def test_過去の月に戻すとエラーになる(con):
    apply_diff(con, "2612")
    with pytest.raises(ValueError):
        apply_diff(con, "2611")


def test_廃止対象が見つからなければ元に戻す(con):
    before = master(con)
    table(con, "utf_del", [row("9999999", "存在しない", status="2", reason="6")])
    with pytest.raises(ValueError):
        apply_diff(con, "2612")
    assert master(con) == before


def test_12月の次は翌年1月():
    assert next_month("2611") == "2612"
    assert next_month("2612") == "2701"
