"""Assess CV evidence using work context, direct activity and explicit gaps."""

import re
from typing import NamedTuple
import unicodedata


MET, UNCLEAR, UNMET = "Đạt", "Chưa đủ bằng chứng", "Không đạt"
_SKILLS = re.compile(
    r"^(?:(?:các )?kỹ năng(?: chuyên môn| kỹ thuật)?|(?:(?:technical|core|key|relevant) )?skills"
    r"|competencies|tóm tắt|professional summary|summary|mục tiêu nghề nghiệp)(?=\s*[:：–-]|$)", re.I
)
_EXPERIENCE = re.compile(r"^(?:kinh nghiệm(?: làm việc)?|(?:professional |work )?experience)\s*[:：]?$", re.I)
_WORK_CONTEXT = re.compile(
    r"\b(?:\d{4}\s*[-–—]\s*(?:\d{2,4}|present|nay)|tại\s+(?:công ty|nhà máy|kho|tập đoàn|hãng|doanh nghiệp)"
    r"|at\s+(?:[A-Z][\w.-]*|(?:a|an|the) (?:company|warehouse|factory))|(?:19|20)\d{2}\b)"
)
_ROLE = re.compile(r"\b(?:trưởng ca|trưởng nhóm|quản lý kho|shift (?:lead|manager|supervisor)"
                   r"|warehouse (?:lead|manager|supervisor)|operations (?:lead|manager|supervisor))\b", re.I)
_SCOPE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:%|nhân viên|người|ca|kho|employees|people|staff|shifts|sites)\b"
                    r"|\d+(?:[.,]\d+)?\s*%", re.I)
_CONCEPTS = {
    "shifts": r"điều phối ca(?: kho)?|phân ca|xếp (?:lịch|ca)(?: làm)?(?: kho)?|quản lý ca"
              r"|shift scheduling|(?:scheduled|assigned|managed|supervised) (?:the |warehouse )?shifts"
              r"|scheduled \d+ (?:warehouse )?(?:workers|employees|staff)"
              r"|staff (?:scheduling|rostering)",
    "inventory": r"kiểm soát tồn kho|quản lý tồn kho|(?:xử lý|đối soát) chênh lệch tồn kho"
                 r"|độ chính xác tồn kho|inventory (?:control|management|accuracy|variances?|discrepanc(?:y|ies))"
                 r"|stock (?:control|reconcil(?:iation|ing))",
    "wms": r"wms|warehouse management system(?:s)?|hệ thống quản lý kho",
    "cold": r"kho lạnh|cold storage|cold-chain warehouse|refrigerated warehouse",
}
_ACTION = re.compile(
    r"\b(?:trực tiếp|chịu trách nhiệm|điều phối|phân ca|xếp (?:lịch|ca)|xử lý|kiểm soát|đối soát|quản lý"
    r"|vận hành|dùng|sử dụng|thực hiện|triển khai|cấu hình|đào tạo|tư vấn|giám sát|đạt|tăng|giảm|duy trì"
    r"|managed|led|owned|coordinated|scheduled|supervised|assigned|handled|resolved|reconciled|ran|used"
    r"|operated|implemented|configured|administered|trained|advised|maintained|improved|reduced|increased)\b", re.I
)
_INDIRECT = re.compile(
    r"\b(?:đào tạo|hướng dẫn|huấn luyện|tư vấn|quan sát|hỗ trợ|trình diễn|làm quen"
    r"|trained|coached|advised|consulted|demonstrated|observed|assisted|supported"
    r"|watched|shadowed|training materials)\b", re.I
)
_KNOWLEDGE = re.compile(
    r"\b(?:hiểu biết|nắm được|biết về|familiar(?:ity)? with|knowledge of|understanding of|exposure to|exposed to)\b",
    re.I,
)
_TOOLS_ONLY = re.compile(r"\b(?:cấu hình|configured|configur(?:ation|ing)|module|mô[- ]?đun)\b", re.I)
_WMS_ACTION = re.compile(r"\b(?:dùng|sử dụng|vận hành|cấu hình|quản trị|used|operated|configured|administered"
                         r"|managed|deployed|implemented|triển khai)\b", re.I)
_NEGATIVE = re.compile(
    r"\b(?:chưa từng|chưa bao giờ|không từng|không có kinh nghiệm|no (?:prior )?experience"
    r"|never (?:used|operated|managed|worked|scheduled|reconciled)"
    r"|(?:did|have|has) not (?:use|used|operate|manage|managed|work|worked|schedule|reconcile))\b", re.I
)
_HYPOTHETICAL = re.compile(r"^(?:(?:tôi|i|we) )?(?:muốn|sẽ|mong muốn|dự định|would|aim to|interested in|plan to)\b", re.I)
_RESULT = re.compile(
    r"\b(?:độ chính xác|tỷ lệ|đạt|giảm|tăng|duy trì|accuracy|reduced|improved|achieved|increased|maintained)\b",
    re.I,
)
_BREAK = re.compile(r"\s+/\s+|[;\r\n]")
_STATEMENT = re.compile(r"(?<=[.!?])\s+|\s+(?:nhưng|but|trong khi|while)\s+", re.I)
_OWN_ACTIVITY = r"(?:trực tiếp|chịu trách nhiệm|đã|personally|(?:I|we)\s+(?:used|managed|led|scheduled))\b"
_NEW_ACTIVITY = re.compile(r"^" + _OWN_ACTIVITY, re.I)
_CLAUSE = re.compile(r",\s+(?:(?:và|and)\s+)?|\s+(?:và|and)\s+(?=" + _OWN_ACTIVITY + ")", re.I)


class Experience(NamedTuple):
    line: str
    context: str
    anchored: bool


def experiences(text):
    in_skills = False
    context = ""
    for part in _BREAK.split(unicodedata.normalize("NFC", text)):
        line = part.strip(" \t-•*")
        if not line:
            continue
        if _SKILLS.match(line):
            in_skills, context = True, ""
            continue
        if _EXPERIENCE.match(line):
            in_skills, context = False, ""
            continue
        if in_skills:
            continue
        work_context = bool(_WORK_CONTEXT.search(line))
        if work_context:
            context = line
        yield Experience(line, context, work_context or bool(context) or bool(_SCOPE.search(line)))


def _finding(status, row=None, work=None, result=None):
    return {"status": status, "evidence": row.line if row else None,
            "experience_context": row.context if row and row.context and row.context != row.line else None,
            "direct_work": work, "result": result}


def _clauses(line):
    for statement in _STATEMENT.split(line):
        knowledge_only = False
        for clause in _CLAUSE.split(statement):
            if _KNOWLEDGE.search(clause):
                knowledge_only = True
            elif _NEW_ACTIVITY.match(clause):
                knowledge_only = False
            yield clause, knowledge_only


def assess(label, terms, rows):
    concept = next((name for name, expression in _CONCEPTS.items()
                    if re.search(rf"(?<!\w)(?:{expression})(?!\w)", label, re.I)), None)
    alternatives = [re.escape(term) for term in [label, *terms]]
    if concept:
        alternatives.append(_CONCEPTS[concept])
    matcher = re.compile(r"(?<!\w)(?:" + "|".join(alternatives) + r")(?!\w)", re.I)
    adjacent = None
    explicit_gap = None
    for row in rows:
        clauses = list(_clauses(row.line))
        for clause, knowledge_only in clauses:
            wms_configuration = (concept == "wms" and _TOOLS_ONLY.search(clause) and
                                 _WMS_ACTION.search(clause) and matcher.search(row.context))
            if not (matcher.search(clause) or wms_configuration):
                continue
            if adjacent is None:
                adjacent = row
            if knowledge_only:
                continue
            indirect = _INDIRECT.search(clause)
            if indirect and not re.search(rf"(?<!\w){re.escape(indirect[0])}(?!\w)", label, re.I):
                continue
            if _HYPOTHETICAL.match(clause):
                continue
            if _NEGATIVE.search(clause):
                explicit_gap = row
                continue
            if not row.anchored:
                continue
            if concept != "wms" and _TOOLS_ONLY.search(clause):
                continue
            action = _WMS_ACTION if concept == "wms" else _ACTION
            if action.search(clause) or (concept == "cold" and _ROLE.search(clause)):
                result = next((part for part, related in clauses
                               if not related and matcher.search(part) and _RESULT.search(part) and _SCOPE.search(part)), None)
                return _finding(MET, row, clause, result)
    if explicit_gap is not None:
        return _finding(UNMET, explicit_gap)
    return _finding(UNCLEAR, adjacent)

