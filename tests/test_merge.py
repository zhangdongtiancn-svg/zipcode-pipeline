import pytest

from merge_records import KANA, TOWN, merge_rows


def make_row(line_no, kana, town):
    row = [""] * 16
    row[0] = line_no
    row[KANA] = kana
    row[TOWN] = town
    return row


def result(rows):
    return [(r[0], r[KANA], r[TOWN]) for r in merge_rows(rows)]


def test_分割されていない行はそのまま():
    rows = [make_row(1, "ｱｵ", "青"), make_row(2, "ｱｶ(1)", "赤（１）")]
    assert result(rows) == [(1, "ｱｵ", "青"), (2, "ｱｶ(1)", "赤（１）")]


def test_カナも分割されていれば両方つなげる():
    rows = [
        make_row(1, "ｱｵ(1-", "青（１－"),
        make_row(2, "2､3-", "２、３－"),
        make_row(3, "4)", "４）"),
    ]
    assert result(rows) == [(1, "ｱｵ(1-2､3-4)", "青（１－２、３－４）")]


def test_カナが繰り返しなら重複させない():
    rows = [make_row(1, "ｱｵ", "青（東"), make_row(2, "ｱｵ", "西）")]
    assert result(rows) == [(1, "ｱｵ", "青（東西）")]


def test_途中の行に閉じた括弧があっても続ける():
    rows = [
        make_row(1, "ｱｵ", "青（東"),
        make_row(2, "ｱｵ", "（内）"),
        make_row(3, "ｱｵ", "西）"),
    ]
    assert result(rows) == [(1, "ｱｵ", "青（東（内）西）")]


def test_括弧が閉じないまま終わればエラー():
    with pytest.raises(ValueError):
        merge_rows([make_row(1, "ｱｵ", "青（東")])
