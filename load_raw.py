"""取込: 従来形式（Shift_JIS）のKEN_ALL.CSV"""
from loader import load_csv

if __name__ == "__main__":
    load_csv("data/KEN_ALL.CSV", "cp932", "ken_all_raw")
