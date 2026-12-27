import logging
import subprocess
import sys
import time
from pathlib import Path

STEPS = [
    "load_raw.py",
    "merge_records.py",
    "clean_records.py",
    "load_utf.py",
    "compare_utf.py",
]

Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler("logs/pipeline.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logging.info("処理開始")
for step in STEPS:
    start = time.perf_counter()
    result = subprocess.run(
        [sys.executable, step], capture_output=True, encoding="utf-8"
    )
    seconds = time.perf_counter() - start
    for line in result.stdout.splitlines():
        logging.info("%s: %s", step, line)
    if result.returncode != 0:
        for line in result.stderr.splitlines():
            logging.error("%s: %s", step, line)
        logging.error("%s 失敗 (%.1f秒)", step, seconds)
        sys.exit(1)
    logging.info("%s 正常終了 (%.1f秒)", step, seconds)
logging.info("全処理が正常終了しました")
