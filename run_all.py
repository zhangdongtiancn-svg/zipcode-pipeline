"""処理を順に実行してログに残す。失敗したらそこで止め、終了コード1を返す。

python run_all.py          取込から突合まで
python run_all.py 2612     12月分の差分を適用し、CP932のCSVを出力
"""
import logging
import subprocess
import sys
import time
from pathlib import Path

FULL_STEPS = [
    ["load_raw.py"],
    ["merge_records.py"],
    ["clean_records.py"],
    ["load_utf.py"],
    ["compare_utf.py"],
]


def run_steps(steps):
    logging.info("処理開始")
    for step in steps:
        name = " ".join(step)
        start = time.perf_counter()
        # -X utf8: Python 3.14以前のWindowsでも、子プロセスの出力をUTF-8にそろえる
        result = subprocess.run(
            [sys.executable, "-X", "utf8", *step],
            capture_output=True,
            encoding="utf-8",
        )
        seconds = time.perf_counter() - start
        for line in result.stdout.splitlines():
            logging.info("%s: %s", name, line)
        if result.returncode != 0:
            for line in result.stderr.splitlines():
                logging.error("%s: %s", name, line)
            logging.error("%s 失敗 (%.1f秒)", name, seconds)
            sys.exit(1)
        logging.info("%s 正常終了 (%.1f秒)", name, seconds)
    logging.info("全処理が正常終了しました")


if __name__ == "__main__":
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler("logs/pipeline.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    if len(sys.argv) > 1:
        run_steps([["master.py", "apply", sys.argv[1]], ["export_cp932.py"]])
    else:
        run_steps(FULL_STEPS)
