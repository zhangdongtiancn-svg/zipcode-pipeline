from export_cp932 import find_unencodable, read_back, write_csv


def row(town):
    return ("01101", "060  ", "0600000", "ア", "イ", "（１\u2212９）", "県", "市", town,
            "0", "0", "0", "0", "0", "0")


def test_表現できない文字の場所がわかる():
    assert find_unencodable([row("普通の町"), row("𠮷田町")]) == [("0600000", "town", "𠮷")]


def test_波ダッシュとマイナスは表現できる():
    assert find_unencodable([row("大通西（１\u301c１９丁目）")]) == []


def test_書き出して読み直すと元に戻り先頭の0も残る(tmp_path):
    path = tmp_path / "out.csv"
    rows = [row("大通西（１\u301c１９丁目）")]
    write_csv(rows, path)
    assert read_back(path) == rows
    assert b'"0600000"' in path.read_bytes()


def test_書き込みに失敗しても前回のファイルが残る(tmp_path):
    path = tmp_path / "out.csv"
    write_csv([row("前回の町")], path)
    try:
        write_csv([row("𠮷田町")], path)
    except UnicodeEncodeError:
        pass
    assert read_back(path) == [row("前回の町")]
