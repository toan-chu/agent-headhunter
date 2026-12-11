"""Expose the project recruiting workflow to MCP clients over local stdio."""

import argparse
from pathlib import Path
from typing import Any, Literal


ROOT = Path(__file__).resolve().parents[1]
Step = Literal["intake", "add_profiles", "prepare", "sourcing_plan", "progress"]
_RESTRICTED = {
    "approval", "approve", "approved", "confirm", "confirmed", "confirmation",
    "cwd", "file", "files", "password", "path", "reply", "root", "token", "uri",
    "url", "workspace",
}


def _has_restricted_input(value: object) -> bool:
    """Check nested tool arguments for file, workspace, and approval controls."""
    if isinstance(value, dict):
        for key, item in value.items():
            name = key.casefold()
            if name in _RESTRICTED or name.startswith("_") or name.endswith(("_path", "_url", "_reply")):
                return True
            if _has_restricted_input(item):
                return True
    elif isinstance(value, list):
        return any(_has_restricted_input(item) for item in value)
    return False


def create_server(root: Path) -> Any:
    """Register the allowed operations with the workspace determined by the server."""
    from mcp.server import MCPServer
    from mcp.types import ToolAnnotations

    from .case import dispatch
    from .skill_catalog import discover_skills

    workspace = root.resolve()
    server = MCPServer("agent-headhunter")
    local_read = ToolAnnotations(read_only_hint=True, open_world_hint=False)
    local_write = ToolAnnotations(destructive_hint=False, open_world_hint=False)

    def case_call(action: str, data: dict[str, Any]) -> dict[str, Any]:
        """Run an allowed case operation without leaking exception details."""
        try:
            return dispatch(workspace, action, data)
        except (KeyError, TypeError, ValueError, OSError):
            return {
                "status": "blocked",
                "reason": "Không thực hiện được thao tác. Kiểm tra mã ca, dữ liệu và bước đang chờ.",
            }

    @server.tool(annotations=local_read)
    def list_skills() -> dict[str, Any]:
        """Liệt kê tên và mô tả các skill tuyển dụng được cài trong dự án."""
        try:
            return {"status": "ok", "skills": discover_skills(workspace)}
        except (OSError, ValueError):
            return {"status": "blocked", "reason": "Không đọc được danh mục skill của dự án."}

    @server.tool(annotations=local_write)
    def start_case(
        jd: str,
        job: str | None = None,
        client: str | None = None,
        language: Literal["vi", "en"] | None = None,
    ) -> dict[str, Any]:
        """Mở ca tuyển từ nội dung JD do người dùng cung cấp và trả về mã ca."""
        fields = {"jd": jd, "job": job, "client": client, "language": language}
        return case_call("start", {key: value for key, value in fields.items() if value is not None})

    @server.tool(annotations=local_read)
    def case_status(run: str) -> dict[str, Any]:
        """Xem tiến độ và bước kế tiếp của ca tuyển theo mã ca."""
        return case_call("status", {"run": run})

    @server.tool(annotations=local_write)
    def run_case_step(run: str, step: Step, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        """Làm một bước trong ca. intake nhận criteria và context. add_profiles nhận profiles với id, text và tên hoặc nhãn nguồn nếu có. sourcing_plan chuẩn bị hướng tìm. prepare tạo bản nháp và progress xem tiến độ."""
        if _has_restricted_input(payload):
            return {"status": "blocked", "reason": "Chỉ cung cấp nội dung nghiệp vụ của bước này."}
        return case_call("step", {"run": run, "step": step, "payload": payload or {}})

    @server.tool(annotations=local_write)
    def review_case(run: str) -> dict[str, Any]:
        """Ghi nhận bản nháp đã sẵn sàng để người dùng xem xét."""
        return case_call("review", {"run": run})

    @server.tool(annotations=local_write)
    def revise_case(run: str, change: str) -> dict[str, Any]:
        """Mở lượt chỉnh sửa theo nội dung thay đổi người dùng yêu cầu."""
        return case_call("revise", {"run": run, "change": change})

    return server


def main() -> None:
    """Start the optional SDK server with stdout reserved for the protocol."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        server = create_server(ROOT)
    except ModuleNotFoundError as exc:
        if exc.name != "mcp":
            raise
        parser.exit(1, "Cài MCP bằng python -m pip install -r requirements-mcp.txt.\n")
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
