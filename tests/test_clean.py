from clean_records import to_zenkaku, unify_symbols


def test_濁点と半濁点は1文字にまとまる():
    assert to_zenkaku("ｶﾞﾊﾟ") == "ガパ"


def test_小書きと長音を全角にする():
    assert to_zenkaku("ｯｬｰ") == "ッャー"


def test_数字と括弧とハイフンを全角にする():
    assert to_zenkaku("(1-9)") == "（１\u2212９）"


def test_波ダッシュと全角ハイフンをそろえる():
    assert unify_symbols("１\uff5e２\uff0d３") == "１\u301c２\u2212３"


def test_全角の括弧と数字は変えない():
    assert unify_symbols("（１丁目）") == "（１丁目）"
