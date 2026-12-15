"""Group authorized profile inputs and prepare reviewable evidence for a recruiting case."""

from hashlib import sha256
from importlib import import_module
from itertools import islice
from pathlib import Path
import re
from typing import Any
from zipfile import BadZipFile

from engine.anonymize import anonymize
from engine.file_reader import ToolMissing, read_document
from engine.memory_io import screening_guidance
from engine.run_skill import run_skill
from engine.workspace import key


SUFFIXES = {".txt", ".md", ".markdown", ".pdf", ".docx", ".doc", ".xlsx", ".eml", ".msg",
            ".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp"}
MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_DOCUMENT_CHARS = 100_000
MAX_CASE_CHARS = 2_000_000
EMAIL = re.compile(r"[\w.+%'-]+@[\w.-]+\.[a-z]{2,}", re.I)
LINKEDIN = re.compile(r"(?<![.\w])(?:(?:[\w-]+\.)?linkedin\.com/in/)([\w%.-]+)", re.I)


def _label(value: Any, field: str, *, default: str = "") -> str:
    """Validate a short input label without interpreting it as a path."""
    if not isinstance(value, str) or len(value) > 240 or "\n" in value or "\r" in value:
        raise ValueError(f"{field} cần là một dòng dưới 240 ký tự.")
    return value.strip() or default


def _tokens(text: str) -> set[str]:
    """Use explicit contacts or identical document contents to link duplicate profiles."""
    digest = sha256(" ".join(text.split()).casefold().encode()).hexdigest()
    return {digest, *(email.casefold() for email in EMAIL.findall(text)),
            *(f"linkedin:{slug.casefold().rstrip('.')}" for slug in LINKEDIN.findall(text))}


def merge_profiles(existing: list[dict], incoming: Any, *, limit: int) -> list[dict]:
    """Validate and merge submissions without publishing or treating uncertain names as identities."""
    if not isinstance(incoming, list) or not incoming or len(incoming) > limit:
        raise ValueError(f"Cần từ 1 đến {limit} hồ sơ đã được phép sử dụng.")
    merged = list(existing)
    for row in incoming:
        if not isinstance(row, dict) or not row.keys() <= {"id", "text", "name", "source"}:
            raise ValueError("Chỉ nhận id, text, name và nhãn source của hồ sơ.")
        identity = key(row["id"])
        name = _label(row.get("name", ""), "Tên")
        source = _label(row.get("source", ""), "Nguồn", default="Người dùng cung cấp")
        text = row.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > MAX_DOCUMENT_CHARS:
            raise ValueError("Hồ sơ cần có chữ và tối đa 100.000 ký tự.")
        text = text.strip()
        tokens = _tokens(text)
        matches = [
            record for record in merged
            if identity in (record["id"], *record["aliases"]) or tokens.intersection(record["identities"])
        ]
        if matches:
            identity = matches[0]["id"]
        names = list(dict.fromkeys(n for n in [*(n for record in matches for n in record["names"]), name] if n))
        documents = []
        for document in [*(d for record in matches for d in record["documents"]), {"source": source, "text": text}]:
            if document not in documents:
                documents.append(document)
        aliases = {identifier for record in matches for identifier in (record["id"], *record["aliases"])}
        managed = {"id": identity, "aliases": sorted((aliases | {key(row["id"])}) - {identity}), "names": names,
                   "documents": documents, "sources": list(dict.fromkeys(doc["source"] for doc in documents)),
                   "identities": sorted(tokens.union(*(record["identities"] for record in matches)))}
        insertion = merged.index(matches[0]) if matches else len(merged)
        merged = [record for record in merged if record not in matches]
        merged.insert(insertion, managed)
    stored_chars = sum(len(doc["text"]) for record in merged for doc in record["documents"])
    if len(merged) > limit or stored_chars > MAX_CASE_CHARS:
        raise ValueError("Ca vượt giới hạn hồ sơ hoặc dung lượng chữ. Chia nguồn thành ca nhỏ hơn.")
    return merged


def read_profiles(inputs: list[Path], *, recursive: bool, limit: int) -> tuple[list[dict], list[dict]]:
    """Read only explicitly selected files and files with supported extensions in selected directories."""
    selected: set[Path] = set()
    skipped = []
    for path in inputs:
        if path.is_symlink() or not path.exists():
            skipped.append({"file": path.name, "problem": "Không tìm thấy hoặc đường dẫn là liên kết."})
            continue
        path = path.resolve(strict=True)
        if path.is_dir():
            entries = path.rglob("*") if recursive else path.iterdir()
            valid = (item for item in entries if item.suffix.casefold() in SUFFIXES and item.is_file()
                     and not item.is_symlink() and item.resolve() == item)
            selected.update(islice(valid, limit + 1))
        elif path.is_file() and path.suffix.casefold() in SUFFIXES:
            selected.add(path)
        else:
            skipped.append({"file": path.name, "problem": "Định dạng hồ sơ chưa hỗ trợ."})
    if len(selected) > limit:
        raise ValueError(f"Nguồn có hơn {limit} hồ sơ trong một lượt. Chọn thư mục hoặc nhóm tệp nhỏ hơn.")
    profiles, stored_chars = [], 0
    for path in sorted(selected):
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                raise ValueError("Tệp lớn hơn 10 MiB.")
            text = read_document(path).strip()
            if not text or len(text) > MAX_DOCUMENT_CHARS:
                raise ValueError("Tệp không có chữ đọc được hoặc vượt giới hạn 100.000 ký tự.")
            stored_chars += len(text)
        except (BadZipFile, ToolMissing, OSError, RuntimeError, ValueError) as error:
            skipped.append({"file": path.name, "problem": str(error)})
            continue
        if stored_chars > MAX_CASE_CHARS:
            raise ValueError("Tổng chữ vượt giới hạn của một ca. Chọn nguồn nhỏ hơn.")
        digest = sha256(text.encode()).hexdigest()[:24]
        profiles.append({"id": f"cv-{digest}", "text": text, "source": path.name})
    return profiles, skipped


def _assess(item: dict, sources: list, names: list[str], evidence: Any) -> dict:
    """Keep the best sourced passages and distinguish gaps from contradictory evidence."""
    label = item["label"]
    findings = [(source, evidence.assess(label, item["terms"], rows)) for source, rows in sources]
    supported = [(source, finding) for source, finding in findings if finding["status"] == evidence.MET]
    contradicted = [(source, finding) for source, finding in findings if finding["status"] == evidence.UNMET]
    status = "Còn thiếu"
    question = f"Bạn đã trực tiếp làm «{label}» ở đâu, với trách nhiệm và kết quả gì?"
    if contradicted:
        status = "Mâu thuẫn"
        question = f"Bạn làm rõ các thông tin về «{label}» trong hồ sơ giúp mình được không?"
    elif supported:
        status = "Có bằng chứng"
        question = f"Bạn mô tả quy mô công việc và kết quả cụ thể về «{label}» được không?"
    selected = (supported[:2] + contradicted[:2]) or [(s, f) for s, f in findings if f.get("evidence")][:2]
    return {"criterion_id": item["id"], "criterion": label, "required": item["required"], "status": status,
            "evidence": [{"source": source, "quote": anonymize(finding["evidence"][:800], names)}
                         for source, finding in selected if finding.get("evidence")], "question": question}


def build_shortlist(root: Path, case: dict, profiles: list[dict]) -> dict:
    """Prepare a review packet from the current criteria and ordered case profiles."""
    evidence = import_module("skills.candidate-match.scripts.evidence")
    card = case["scorecard"]
    guidance = screening_guidance(root)
    criteria = [
        {**item, "terms": item["terms"] + guidance.get(item["label"].casefold(), [])}
        for item in card["criteria"]
    ]
    results = []
    for record in profiles:
        identifier, names = record["id"], record["names"]
        sources = [(doc["source"], list(evidence.experiences(doc["text"]))) for doc in record["documents"]]
        assessments = [_assess(item, sources, names, evidence) for item in criteria]
        verified = [row["criterion"] for row in assessments if row["status"] == "Có bằng chứng"]
        if case["language"] == "en":
            reason = f"I noticed relevant experience with {verified[0]}." if verified else "I'd like to learn about your experience."
        else:
            reason = f"Tôi thấy hồ sơ ghi kinh nghiệm về {verified[0]}." if verified else "Tôi muốn tìm hiểu thêm về kinh nghiệm của bạn."
        message = run_skill(root, "outreach", {"role": card["title"], "name": names[0] if names else identifier,
                                              "reason": reason, "language": case["language"]})
        results.append({"id": identifier, "assessment": assessments, "outreach_draft": message,
                        "blind_profile": {"candidate": identifier, "role": card["title"],
                                          "supported_criteria": verified,
                                          "questions": [row["question"] for row in assessments
                                                        if row["status"] != "Có bằng chứng"]}})
    return {"job": case["job"], "title": card["title"], "criteria_version": case["criteria_version"],
            "profiles": results, "review": "Đối chiếu bằng chứng, xem từng câu hỏi và kiểm khả năng nhận diện trước khi giới thiệu.",
            "next_action": "Chọn hồ sơ cần xác minh thêm và duyệt đúng lượt."}
