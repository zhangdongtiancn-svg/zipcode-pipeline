"""取込: 突合に使う公式のUTF-8版"""
from loader import load_csv

if __name__ == "__main__":
    load_csv("data/utf_ken_all.csv", "utf-8", "utf_ken_all")
