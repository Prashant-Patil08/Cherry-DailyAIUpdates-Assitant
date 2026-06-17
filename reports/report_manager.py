from pathlib import Path
from datetime import datetime

REPORT_DIR = Path("reports")

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

def save_markdown(content):

    filename = (
        REPORT_DIR /
        f"{datetime.now():%Y-%m-%d}.md"
    )

    filename.write_text(
        content,
        encoding="utf-8"
    )

    return filename