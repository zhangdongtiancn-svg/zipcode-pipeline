import csv

total = 0
bad = 0
with open("data/KEN_ALL.CSV", encoding="cp932", newline="") as f:
    for row in csv.reader(f):
        total += 1
        if len(row) != 15:
            bad += 1
print("件数:", total)
print("15列でない行:", bad)