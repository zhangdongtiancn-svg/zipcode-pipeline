import sqlite3
import unicodedata

ZENKAKU = {code: code + 0xFEE0 for code in range(0x21, 0x7F)}
ZENKAKU[ord("-")] = "\u2212"


def to_zenkaku(text):
    return unicodedata.normalize("NFKC", text).translate(ZENKAKU)


def unify_symbols(text):
    return text.replace("\uff5e", "\u301c").replace("\uff0d", "\u2212")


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
con.close()

con = sqlite3.connect("data/zipcode.db")
count = con.execute("SELECT COUNT(*) FROM ken_all_clean").fetchone()[0]
sample = con.execute(
    "SELECT town_kana, town FROM ken_all_clean WHERE zip = '0600042'"
).fetchone()
con.close()

print("加工後:", count)
print(sample)