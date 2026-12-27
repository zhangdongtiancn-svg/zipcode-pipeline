"""加工2: カナを全角にし、記号を公式UTF-8版とそろえる。"""
import sqlite3
import unicodedata

# 半角の英数字・記号 → 全角
ZENKAKU = {code: code + 0xFEE0 for code in range(0x21, 0x7F)}
# ハイフンだけは公式UTF-8版と同じ U+2212 にする
ZENKAKU[ord("-")] = "\u2212"


def to_zenkaku(text):
    """半角カナ・英数字・記号を全角にする。濁点は1文字にまとめる。"""
    return unicodedata.normalize("NFKC", text).translate(ZENKAKU)


def unify_symbols(text):
    """cp932とJISで割り当てが異なる「～」「－」を、公式UTF-8版にそろえる。"""
    return text.replace("\uff5e", "\u301c").replace("\uff0d", "\u2212")


def main():
    con = sqlite3.connect("data/zipcode.db")
    con.create_function("to_zenkaku", 1, to_zenkaku)
    con.create_function("unify_symbols", 1, unify_symbols)
    con.execute("DROP TABLE IF EXISTS ken_all_clean")
    con.execute("""
        CREATE TABLE ken_all_clean AS
        SELECT line_no, lg_code, old_zip, zip,
               to_zenkaku(pref_kana) AS pref_kana,
               to_zenkaku(city_kana) AS city_kana,
               to_zenkaku(town_kana) AS town_kana,
               unify_symbols(pref) AS pref,
               unify_symbols(city) AS city,
               unify_symbols(town) AS town,
               multi_zip_flag, koaza_flag, chome_flag,
               multi_town_flag, update_status, change_reason
        FROM ken_all_merged
    """)
    con.commit()
    count = con.execute("SELECT COUNT(*) FROM ken_all_clean").fetchone()[0]
    con.close()
    print("加工後:", count)


if __name__ == "__main__":
    main()
