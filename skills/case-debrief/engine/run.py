"""Save confirmed lessons, preview anonymized material and build an approved ZIP and mail draft."""

from hashlib import sha256
import json
import re
from urllib.parse import quote, urlencode
import webbrowser
from zipfile import ZIP_DEFLATED, ZipFile

from shared.engine.anonymize import anonymize
from shared.engine.community_pack import validate_pack
from shared.engine.memory_io import append_note
from shared.engine.run_log import skill_artifact
from shared.engine.workspace import atomic_output, private_path, settings, workspace_lock


def run(data, root):
    action = data["action"]
    if action == "lesson":
        if "_run_dir" in data:
            raise ValueError("Bài học theo run phải đọc lại và xác nhận qua run_log.")
        if data.get("confirmed") is not True:
            raise ValueError("Cho user xem lại bài học trước khi lưu.")
        append_note(private_path(root, "memory"), "me/lessons.md", data["lesson"], source="user-xác-nhận")
        return {"saved": "memory/me/lessons.md"}
    if action not in {"preview", "share"}:
        raise ValueError("Chọn lesson, preview hoặc share.")
    manifest = data["manifest"]
    remove = data.get("remove", [])
    notes = {filename: anonymize(text, remove) for filename, text in data["notes"].items()}
    validate_pack(manifest, notes)
    preview = {"manifest": manifest, "notes": notes}
    digest = sha256(json.dumps(preview, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    if action == "preview":
        return {**preview, "preview_id": digest, "review": "Kiểm tên gói, ngách và từng ghi chú để tránh lộ danh tính."}
    if data.get("approved") is not True or data.get("preview_id") != digest:
        raise ValueError("Cần user duyệt đúng bản xem trước trước khi tạo ZIP.")
    email = settings(root)["share"]["email_to"].strip()
    if email and not re.fullmatch(r"[^@\s,;?]+@[^@\s,;?]+\.[^@\s,;?]+", email):
        raise ValueError("Địa chỉ nhận bản nháp không hợp lệ.")
    target = skill_artifact(root, data, manifest["name"] + ".zip", "share")
    contents = {"manifest.json": json.dumps(manifest, ensure_ascii=False, indent=2), **notes}
    with workspace_lock(root):
        if target.is_file():
            with ZipFile(target) as archive:
                if sorted(archive.namelist()) != sorted(contents) or any(
                    archive.read(filename) != text.encode("utf-8") for filename, text in contents.items()
                ):
                    raise ValueError("Đã có gói khác cùng tên. Chọn mã gói mới.")
        else:
            with atomic_output(target) as temp, ZipFile(temp, "w", compression=ZIP_DEFLATED) as archive:
                for filename, text in contents.items():
                    archive.writestr(filename, text)
    result = {"zip": target.relative_to(root.resolve()).as_posix()}
    if email:
        params = urlencode({"subject": f"Headhunt pack: {manifest['name']}",
                            "body": "Bạn vui lòng xem gói kinh nghiệm trong file đính kèm."}, quote_via=quote)
        uri = f"mailto:{quote(email, safe='@')}?{params}"
        result.update(mailto=uri, attachment="Kéo file ZIP vào email nháp rồi tự bấm gửi.")
        if data.get("open_draft") is True and "_run_dir" not in data:
            result["draft_opened"] = webbrowser.open(uri)
    return result

