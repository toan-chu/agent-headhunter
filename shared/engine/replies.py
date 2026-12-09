"""Tell whether a user's verbatim reply clearly confirms or approves, accepting everyday wording."""

import re
import unicodedata


# Softeners that never change what a reply means: "Đúng rồi ạ", "Duyệt nhé chị", "ok đúng".
FILLERS = frozenset(
    "ạ nhé nhe nha nhá rồi vậy đó đấy luôn đi nhen hen nè mà thì dạ "
    "em chị anh mình tôi bạn ok oke okay please thanks thank you it".split()
)
CONFIRM = frozenset({
    "đúng", "chính xác", "chuẩn", "xác nhận", "vâng", "ừ", "lưu", "lưu lại", "ghi", "ghi lại",
    "correct", "confirm", "confirmed", "yes", "right", "exactly", "save",
})
APPROVE = frozenset({
    "duyệt", "đạt", "đồng ý", "được", "chốt", "làm", "ok", "oke", "okay", "approved", "approve",
})
SCORECARD = frozenset({"xác nhận", "chốt", "confirm", "approve"})
PHRASES = {"confirm": CONFIRM, "rule": CONFIRM, "approve": APPROVE, "scorecard": SCORECARD}
# Words that only name what is being confirmed: "duyệt bản này", "xác nhận bảng tiêu chí này".
OBJECTS = {
    "confirm": frozenset(),
    "approve": frozenset("bản này nháp chuỗi bước tìm chạy this".split()),
    "scorecard": frozenset("bảng tiêu chí này scorecard this the client khách hàng i we".split()),
    "rule": frozenset(
        "áp dụng dùng cho mọi tất cả các client clients khách hàng ca job này chỉ riêng chung luật thôi "
        "all every only this for apply case".split()
    ),
}
WIDE = frozenset("mọi tất chung all every".split())
NARROW = frozenset("chỉ riêng only".split())
NOT_CLEAR = ("Câu trả lời chưa phải lời xác nhận rõ. Hỏi lại user và truyền nguyên câu trả lời mới, "
             "không tự viết lại lời user cho khớp.")


def _tokens(reply):
    if not isinstance(reply, str) or "?" in reply or "？" in reply:
        return []
    return re.findall(r"\w+", unicodedata.normalize("NFC", reply).casefold())


def affirms(reply, kind="confirm"):
    """Every word must be an affirmative phrase, a softener or a named object, and one must affirm."""
    tokens, phrases, objects = _tokens(reply), PHRASES[kind], OBJECTS[kind]
    position, affirmed = 0, False
    while position < len(tokens):
        for size in (2, 1):
            if position + size <= len(tokens) and " ".join(tokens[position:position + size]) in phrases:
                position, affirmed = position + size, True
                break
        else:
            if tokens[position] not in FILLERS and tokens[position] not in objects:
                return False
            position += 1
    return affirmed


def scope_of(reply):
    """Return the scope a reply states for a hard rule: all, job, unclear or None."""
    tokens = _tokens(reply)
    text = " ".join(tokens)
    wide = any(token in WIDE for token in tokens)
    narrow = any(token in NARROW for token in tokens) or bool(
        re.search(r"\b(?:ca|job) này\b|\bthis (?:job|case)\b", text))
    if wide and narrow:
        return "unclear"
    return "all" if wide else "job" if narrow else None
