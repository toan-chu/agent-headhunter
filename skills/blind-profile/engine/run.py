"""Prepare an anonymized profile preview using known names and contact fields."""

from shared.engine.anonymize import anonymize
from shared.engine.workspace import private_path, read_json


def run(data, root):
    text = data.get("text")
    remove = data.get("remove", [])
    if text is None:
        catalog = read_json(private_path(root, "memory", "candidates", "index.json"), [])
        item = next((entry for entry in catalog if data.get("candidate") in [entry["id"], *entry.get("aliases", [])]), None)
        if item is None:
            raise ValueError("Cần hồ sơ đã lưu hoặc nội dung để ẩn danh.")
        text = item["text"]
        remove = [*remove, *item["emails"], *item["linkedin"]]
    return {"preview": anonymize(text, remove),
            "review": "Kiểm tên, địa chỉ, công ty hoặc dự án có thể làm lộ danh tính trước khi chuyển tiếp."}

