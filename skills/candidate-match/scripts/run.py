"""Assess and rank CVs against confirmed criteria using direct work evidence."""

from engine.memory_io import screening_guidance
from engine.workspace import key, private_path, read_json

from .evidence import MET, UNCLEAR, UNMET, assess, experiences


def _evaluate(data, scorecard, guidance, root):
    document = data.get("text")
    if document is None:
        catalog = read_json(private_path(root, "memory", "candidates", "index.json"), [])
        document = next((item["text"] for item in catalog
                         if data.get("candidate") in [item["id"], *item.get("aliases", [])]), None)
    if not isinstance(document, str) or not document.strip():
        raise ValueError("Cần nội dung CV hoặc mã ứng viên đã lưu.")
    rows = list(experiences(document))
    result = []
    for item in scorecard["criteria"]:
        label = item["label"]
        terms = item["terms"] + guidance.get(label.casefold(), [])
        finding = assess(label, terms, rows)
        status = finding["status"]
        if status == MET:
            reason = "Có kinh nghiệm cụ thể và phần việc do ứng viên trực tiếp thực hiện."
            question = f"Bạn xác nhận phạm vi trách nhiệm và kết quả về «{label}» như thế nào?"
        elif status == UNMET:
            reason = "Hồ sơ ghi rõ ứng viên chưa thực hiện hoặc chưa có kinh nghiệm này."
            question = f"Bạn có kinh nghiệm «{label}» nào khác chưa ghi trong hồ sơ không?"
        else:
            reason = "Chưa có bằng chứng ứng viên trực tiếp thực hiện."
            question = f"Bạn đã trực tiếp làm «{label}» ở đâu, trong vai trò nào và kết quả ra sao?"
        result.append({
            "criterion": label, "required": item["required"], "weight": item["weight"], **finding,
            "points": item["weight"] if status == MET else 0, "reason": reason, "question": question,
        })
    earned, total = sum(row["points"] for row in result), sum(row["weight"] for row in result)
    required_met = sum(row["required"] and row["status"] == MET for row in result)
    return {"job": scorecard["job"], "candidate": data.get("candidate"), "score": round(100 * earned / total),
            "rank_key": [required_met, earned], "criteria": result,
            "needs_review": [row["criterion"] for row in result if row["required"] and row["status"] == UNCLEAR]}


def run(data, root):
    job = key(data["job"])
    scorecard = read_json(private_path(root, "memory", "jobs", job, "scorecard.json"))
    if not scorecard or scorecard.get("state") != "confirmed":
        raise ValueError("Cần xác nhận bảng tiêu chí của job trước khi chấm.")
    if not (scorecard.get("business_context") and scorecard.get("confirmation")):
        raise ValueError("Bảng tiêu chí cũ cần bổ sung bối cảnh và xác nhận lại trước khi chấm.")
    guidance = screening_guidance(root)
    if "candidates" not in data:
        return _evaluate(data, scorecard, guidance, root)
    candidates = data["candidates"]
    if not isinstance(candidates, list) or not candidates or not all(
        isinstance(item, dict) and isinstance(item.get("candidate"), str) and item["candidate"].strip()
        for item in candidates
    ):
        raise ValueError("Cần danh sách hồ sơ, mỗi mục có mã candidate và tùy chọn text.")
    ranking = [_evaluate(item, scorecard, guidance, root) for item in candidates]
    ranking.sort(key=lambda item: item["rank_key"], reverse=True)
    return {"job": job, "ranking": ranking}
