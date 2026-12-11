"""Read CV files, group duplicate contacts and save candidate records in private memory."""

from datetime import date
import re
from zipfile import BadZipFile
from uuid import uuid4

from engine.file_reader import read_document, ToolMissing
from engine.profile import cv_folder
from engine.run_skill import run_skill
from engine.sourcing import CORNERS
from engine.workspace import key, private_path, read_json, write_json, workspace_lock


EMAIL = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@(?:[a-z0-9-]+\.)+[a-z]{2,}", re.I)
LINKEDIN = re.compile(r"(?:https?://)?(?:[\w-]+\.)?linkedin\.com/in/([a-z0-9_%.-]+)", re.I)


def run(data, root):
    sourcing = data.get("action") == "source"
    inbox = private_path(root, "memory", "inbox")
    inputs = data.get("paths")
    if inputs is not None and not isinstance(inputs, list):
        raise ValueError("Cần danh sách đường dẫn CV.")
    folder = cv_folder(root)
    if sourcing:
        job = key(data["job"])
        corners = data.get("corners", {})
        if not isinstance(corners, dict) or any(corner not in CORNERS for corner in corners.values()):
            raise ValueError("Ghi một góc tam giác cho mỗi hồ sơ đã đối chiếu.")
        scorecard = read_json(private_path(root, "memory", "jobs", job, "scorecard.json"), {})
        if any(not scorecard.get(field) for field in ("business_context", "confirmation")) or scorecard.get("state") != "confirmed":
            raise ValueError("Cần xác nhận bảng tiêu chí và bối cảnh ca trước khi tìm.")
        if not folder or folder.is_relative_to(root.resolve()) or not folder.is_dir():
            return {"state": "needs_folder", "question": "Chị để kho CV ở thư mục nào trên máy?"}
        selected = [folder]
    else:
        selected = [root / name for name in inputs] if inputs is not None else [folder or inbox]
    files = sorted({path.resolve() for item in selected for path in (
        (item.rglob("*") if sourcing else item.iterdir()) if item.is_dir() else [item]
    ) if path.is_file() and not path.is_symlink() and path.name.casefold() != "digested.md"
        and (not sourcing or path.resolve().is_relative_to(folder) and not path.resolve().is_relative_to(root.resolve()))
        and path.suffix.lower() in {".pdf",".docx",".doc",".xlsx",".png",".jpg",".jpeg",".tiff",".tif",".bmp",".eml",".msg",".txt"}})
    problems, documents = [], []
    for path in files:
        try:
            text = read_document(path).strip()
            if not text:
                raise ValueError("Không đọc được chữ trong file.")
        except (ToolMissing, OSError, ValueError, RuntimeError, BadZipFile) as error:
            problems.append({"file": path.name, "problem": str(error)})
            continue
        documents.append((path, text))
    catalog_path = private_path(root, "memory", "candidates", "index.json")
    processed = []
    if documents:
        with workspace_lock(root):
            candidates = read_json(catalog_path, [])
            for path, text in documents:
                emails = {email.casefold() for email in EMAIL.findall(text)}
                profiles = {f"https://www.linkedin.com/in/{slug.casefold().rstrip('.')}" for slug in LINKEDIN.findall(text)}
                matches = [
                    entry for entry in candidates if emails.intersection(entry["emails"])
                    or profiles.intersection(entry["linkedin"])
                    or (path.name in entry["files"] and text in entry["documents"])
                ]
                identifier = matches[0]["id"] if matches else f"cv-{uuid4().hex}"
                aliases = {alias for entry in matches for alias in [entry["id"], *entry.get("aliases", [])]}
                texts = list(dict.fromkeys(part for item in matches for part in item["documents"]))
                if text not in texts:
                    texts.append(text)
                candidates = [entry for entry in candidates if entry not in matches]
                records = sorted({path.name, *(name for entry in matches for name in entry["files"])})
                candidates.append({
                    "id": identifier, "aliases": sorted(aliases - {identifier}), "files": records,
                    "emails": sorted(emails.union(*(entry["emails"] for entry in matches))),
                    "linkedin": sorted(profiles.union(*(entry["linkedin"] for entry in matches))),
                    "documents": texts, "text": "\n\n".join(texts),
                    "source": "tự-học", "date": date.today().isoformat(),
                })
                processed.append({"file": path.name, "candidate": identifier})
            write_json(catalog_path, candidates)
    for item in selected:
        if not item.exists():
            problems.append({"file": item.name, "problem": "Không tìm thấy file hoặc thư mục."})
        elif item.is_file() and item.resolve() not in files:
            problems.append({"file": item.name, "problem": "Định dạng hoặc loại file chưa được hỗ trợ."})
    result = {"processed": processed, "unread": problems}
    if sourcing:
        candidate_ids = {entry["candidate"] for entry in processed}
        identities = read_json(catalog_path, [])
        selected_ids = [item["id"] for item in identities
                        if candidate_ids.intersection([item["id"], *item.get("aliases", [])])]
        ranking = []
        if selected_ids:
            assessment = run_skill(root, "candidate-match", {
                "job": job,
                "candidates": [{"candidate": uid} for uid in selected_ids],
            })
            ranking = assessment["ranking"]
        result["results"] = [{**row, "source": "Kho CV", "corner": corners.get(row["candidate"], "unmapped")}
                             for row in ranking]
    return result
