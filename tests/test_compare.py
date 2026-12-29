import sqlite3

import pytest

from compare_utf import COLUMNS, count_diff, is_same


def row(town):
    return ("01101", "060  ", "0600000", "ア", "イ", "ウ", "県", "市", town,
            "0", "0", "0", "0", "0", "0")


A, B, C = row("A町"), row("B町"), row("C町")


@pytest.fixture
def con():
    con = sqlite3.connect(":memory:")
    yield con
    con.close()


def table(con, name, rows):
    con.execute(f"CREATE TABLE {name} ({COLUMNS})")
    con.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * 15)})", rows)


def test_順番が違っても中身が同じなら一致(con):
    table(con, "ours", [A, A, B])
    table(con, "official", [B, A, A])
    assert is_same(con, "ours", "official")


def test_1行だけ違えば不一致(con):
    table(con, "ours", [A, B])
    table(con, "official", [A, C])
    assert not is_same(con, "ours", "official")
    assert count_diff(con, "ours", "official") == 1
    assert count_diff(con, "official", "ours") == 1


def test_件数が同じでも重複した行が違えば不一致(con):
    table(con, "ours", [A, A, B])
    table(con, "official", [A, B, B])
    assert not is_same(con, "ours", "official")
