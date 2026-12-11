"""Read JSON from standard input as UTF-8 and keep Vietnamese messages readable in Windows terminals."""

import json
import re
import sys


# Windows PowerShell 5.1 pipes text as ASCII and turns every accented letter into "?".
_LOST_ACCENT = re.compile(r"[^\W\d_]\?[^\W\d_]|\?\?[^\W\d_]")
_URL = re.compile(r"https?://\S+")
LOST_ACCENT = ("Chữ có dấu đã bị đổi thành dấu ? trước khi tới Python, nên chưa lưu gì. "
               "Trên Windows PowerShell 5.1, chạy $OutputEncoding = [System.Text.UTF8Encoding]::new($false) "
               "trong cùng lệnh rồi gửi lại, hoặc dùng PowerShell 7 (pwsh).")


def setup():
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")


def parse(text):
    if text.isascii() and "\\u" not in text and _LOST_ACCENT.search(_URL.sub(" ", text)):
        raise ValueError(LOST_ACCENT)
    return json.loads(text)


def load_json():
    return parse(sys.stdin.read())
