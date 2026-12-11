"""Remove common contact details and supplied identifiers from preview text."""

import re


CONTACTS = re.compile(
    r"[\w.+%'-]+@[\w.-]+\.[a-z]{2,}|(?:https?://|www\.)[^\s<>]+|"
    r"(?:[\w-]+\.)?linkedin\.com/in/[^\s<>]+|(?<!\w)(?:\+?\d[\d ().-]{7,}\d)(?!\w)",
    re.I,
)


def anonymize(text, remove):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Cần nội dung để ẩn danh.")
    if not isinstance(remove, list) or not all(isinstance(item, str) and item.strip() for item in remove):
        raise ValueError("Liệt kê các tên hoặc dấu nhận diện cần bỏ.")
    for item in sorted(set(remove), key=len, reverse=True):
        text = re.sub(re.escape(item.strip()), "[đã ẩn]", text, flags=re.I)
    return CONTACTS.sub("[đã ẩn]", text)


