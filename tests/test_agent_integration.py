"""Check project skill installation and the optional local MCP transport."""

import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

from engine.bootstrap import install_skills, mcp_config


ROOT = Path(__file__).resolve().parents[1]
SKILL = "---\nname: sample\ndescription: Practice with a fictional JD.\n---\n\n# Sample\n"


class BootstrapTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="headhunter skills ")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.skill = self.root / "skills" / "sample"
        (self.skill / "assets").mkdir(parents=True)
        (self.skill / "references").mkdir()
        (self.skill / "scripts").mkdir()
        (self.skill / "SKILL.md").write_text(SKILL, encoding="utf-8")
        (self.skill / "assets" / "sample.txt").write_text("mẫu", encoding="utf-8")
        (self.skill / "references" / "notes.md").write_text("tham khảo", encoding="utf-8")
        (self.skill / "scripts" / "local.py").write_text("raise SystemExit", encoding="utf-8")
        settings = self.root / "config" / "settings.example.json"
        settings.parent.mkdir()
        settings.write_text(
            json.dumps({"state_paths": {"workspace_lock": ".local/workspace-lock.sqlite3"}}),
            encoding="utf-8",
        )

    def test_both_discovery_directories_only_contain_needed_bundle(self) -> None:
        result = install_skills(self.root, "both")
        self.assertEqual(set(result), {"codex", "claude"})
        for host in (".agents", ".claude"):
            bundle = self.root / host / "skills" / "sample"
            paths = {item.relative_to(bundle).as_posix() for item in bundle.rglob("*") if item.is_file()}
            self.assertEqual(paths, {"SKILL.md", "assets/sample.txt", "references/notes.md"})
        self.assertEqual(install_skills(self.root, "codex")["codex"]["updated"], [])

    def test_reinstall_updates_managed_files_and_preserves_customizations(self) -> None:
        install_skills(self.root, "codex")
        dest = self.root / ".agents" / "skills" / "sample"
        (dest / "SKILL.md").write_text("Local changes", encoding="utf-8")
        other = dest.parent / "custom-skill"
        other.mkdir()
        (other / "SKILL.md").write_text("Other project skill", encoding="utf-8")
        (self.skill / "references" / "notes.md").unlink()
        (self.skill / "assets" / "sample.txt").write_text("mẫu mới", encoding="utf-8")
        result = install_skills(self.root, "codex")["codex"]

        self.assertEqual(result["kept"], [".agents/skills/sample/SKILL.md"])
        self.assertEqual(result["updated"], [".agents/skills/sample/assets/sample.txt"])
        self.assertEqual(result["removed"], [".agents/skills/sample/references/notes.md"])
        self.assertFalse((dest / "references").exists())
        self.assertEqual((dest / "SKILL.md").read_text(encoding="utf-8"), "Local changes")
        self.assertEqual((other / "SKILL.md").read_text(encoding="utf-8"), "Other project skill")

    def test_preexisting_file_is_never_claimed_by_installer(self) -> None:
        dest = self.root / ".claude" / "skills" / "sample" / "SKILL.md"
        dest.parent.mkdir(parents=True)
        dest.write_text(SKILL, encoding="utf-8")
        install_skills(self.root, "claude")
        (self.skill / "SKILL.md").write_text(SKILL + "\nnew instructions", encoding="utf-8")
        result = install_skills(self.root, "claude")["claude"]
        self.assertEqual(result["kept"], [".claude/skills/sample/SKILL.md"])
        self.assertEqual(dest.read_text(encoding="utf-8"), SKILL)

    def test_mcp_configuration_handles_spaces_and_unicode(self) -> None:
        python = str(self.root / "trình chạy" / "python.exe")
        config = tomllib.loads(mcp_config(self.root, "codex", python))["mcp_servers"]["agent-headhunter"]
        self.assertEqual(config["command"], python)
        self.assertEqual(config["cwd"], str(self.root))
        claude = json.loads(mcp_config(self.root, "claude", python))["mcpServers"]["agent-headhunter"]
        self.assertEqual(claude["command"], python)
        self.assertEqual(claude["env"]["PYTHONPATH"], str(self.root))
        self.assertEqual(claude["args"], ["-P", *config["args"]])
        self.assertEqual(config["args"], ["-B", "-m", "engine.mcp_server"])


# The main suite patches socket.connect. A separate process lets asyncio set up
# its internal socket pair on Windows while the client uses only local stdio.
_CLIENT = """
import asyncio
import json
import sys
from pathlib import Path

from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


async def main():
    project = Path(sys.argv[1])
    launch = json.loads(sys.argv[2])["mcpServers"]["agent-headhunter"]
    launch.pop("type")
    server = StdioServerParameters(cwd=project.parent, **launch)
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write, read_timeout_seconds=10) as client:
            await client.initialize()
            tools = await client.list_tools()
            names = {tool.name for tool in tools.tools}
            assert names == {
                "list_skills", "start_case", "case_status", "run_case_step",
                "review_case", "revise_case", "request_case_approval",
            }, names
            approval = next(tool for tool in tools.tools if tool.name == "request_case_approval")
            assert set(approval.input_schema["properties"]) == {"run", "target", "version"}, approval
            result = await client.call_tool("list_skills")
            assert not result.is_error, result
            assert result.structured_content["skills"][0]["name"] == "sample", result
            result = await client.call_tool("start_case", {"jd": "Vị trí tuyển mẫu", "language": "vi"})
            assert not result.is_error, result
            assert result.structured_content == {"status": "ok", "run": "sample-case"}, result
            result = await client.call_tool("run_case_step", {
                "run": "sample-case", "step": "add_profiles", "payload": {"profiles": [{"path": "/private.txt"}]},
            })
            assert result.structured_content["status"] == "blocked", result
            result = await client.call_tool("run_case_step", {
                "run": "sample-case", "step": "prepare", "payload": {"confirmed": True},
            })
            assert result.structured_content["status"] == "blocked", result
            result = await client.call_tool("case_status", {"run": "missing-case"})
            assert result.structured_content["status"] == "blocked", result
            assert "synthetic private exception" not in str(result), result
            result = await client.call_tool("request_case_approval", {
                "run": "sample-case", "target": "criteria", "version": 2,
            })
            assert result.structured_content["status"] == "needs_review", result
            assert result.structured_content["approval_command"].endswith("sample-case criteria 2"), result
            result = await client.call_tool("request_case_approval", {
                "run": "sample-case", "target": "criteria", "version": 2, "reply": "Xác nhận bảng tiêu chí",
            })
            assert result.is_error or result.structured_content["status"] == "needs_review", result
            assert not (project / "approval-sample-case").exists()


asyncio.run(main())
"""

_INTERACTIVE_CLIENT = """
import asyncio
import json
import sys
from pathlib import Path

from mcp.client import Client
from mcp.client.stdio import StdioServerParameters
from mcp.types import ElicitResult


async def main():
    project = Path(sys.argv[1])
    launch = json.loads(sys.argv[2])["mcpServers"]["agent-headhunter"]
    launch.pop("type")
    prompts = []
    chosen = ElicitResult(action="decline")

    async def confirm(context, params):
        assert params.mode == "form", params
        prompts.append(params.message)
        if "changed-case" in params.message:
            (project / "change-version").touch()
        return chosen

    async with Client(
        StdioServerParameters(cwd=project.parent, **launch),
        mode=sys.argv[3], elicitation_callback=confirm, read_timeout_seconds=10,
    ) as client:
        async def request(run="sample-case", target="criteria", version=2):
            result = await client.call_tool("request_case_approval", {
                "run": run, "target": target, "version": version,
            })
            assert not result.is_error, result
            return result.structured_content

        stale = await request(version=1)
        assert stale["status"] == "blocked" and not prompts, stale
        declined = await request()
        assert declined["status"] == "needs_review" and len(prompts) == 1, declined
        assert "approval_command" not in declined, declined
        assert "sample-case" in prompts[-1] and "phiên bản 2" in prompts[-1], prompts
        chosen = ElicitResult(action="cancel")
        cancelled = await request()
        assert cancelled["status"] == "needs_review" and len(prompts) == 2, cancelled
        chosen = ElicitResult(action="accept", content={"reply": " "})
        empty = await request()
        assert empty["status"] == "needs_review" and len(prompts) == 3, empty
        assert not (project / "approval-sample-case").exists()
        direct_words = "Xác nhận bảng tiêu chí"
        chosen = ElicitResult(action="accept", content={"reply": direct_words})
        changed = await request(run="changed-case")
        assert changed["status"] == "blocked" and len(prompts) == 4, changed
        assert not (project / "approval-changed-case").exists()
        accepted = await request()
        assert accepted["status"] == "ok" and len(prompts) == 5, accepted
        assert (project / "approval-sample-case").read_text(encoding="utf-8") == direct_words
        chosen = ElicitResult(action="accept", content={"reply": "Duyệt bản này"})
        accepted = await request(run="shortlist-case", target="shortlist", version=3)
        assert accepted["status"] == "ok" and len(prompts) == 6, accepted
        assert "lượt 3" in prompts[-1], prompts


asyncio.run(main())
"""

_CASE_FIXTURE = """
def dispatch(root, action, data):
    if action == "start" and data == {"jd": "Vị trí tuyển mẫu", "language": "vi"}:
        return {"status": "ok", "run": "sample-case"}
    run = data.get("run")
    if run == "missing-case":
        raise OSError("synthetic private exception")
    target = "shortlist" if run == "shortlist-case" else "criteria"
    current = 3 if target == "shortlist" or (run == "changed-case" and (root / "change-version").exists()) else 2
    if action == "status":
        return {
            "status": "needs_review",
            "run": run,
            "state": "awaiting_review" if target == "shortlist" else "working",
            "criteria_approved": target == "shortlist",
            "criteria_version": current,
            "round": current,
            "approval_command": f"python -B -m engine.case approve {run} {target} {current}",
        }
    if action == "approve":
        if data["target"] != target or data["version"] != current:
            raise ValueError("stale fixture version")
        (root / f"approval-{run}").write_text(data["reply"], encoding="utf-8")
    return {"status": "ok"}
"""


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install requirements-mcp.txt for the stdio test.")
class MCPTransportTests(unittest.TestCase):
    def _run_client(self, script: str, *args: str) -> None:
        with tempfile.TemporaryDirectory(prefix="headhunter MCP ") as directory:
            project = Path(directory)
            package = project / "engine"
            package.mkdir()
            for name in ("mcp_server.py", "skill_catalog.py"):
                shutil.copyfile(ROOT / "engine" / name, package / name)
            (package / "case.py").write_text(_CASE_FIXTURE, encoding="utf-8")
            skill = project / "skills" / "sample" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(SKILL, encoding="utf-8")
            child = subprocess.run(
                [
                    sys.executable, "-B", "-X", "utf8", "-c", script, str(project),
                    mcp_config(project, "claude", sys.executable), *args,
                ],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30,
            )
            self.assertEqual(child.returncode, 0, child.stdout + child.stderr)


    def test_real_stdio_transport_and_approval_fallback(self) -> None:
        self._run_client(_CLIENT)

    def test_native_approval_on_legacy_and_current_clients(self) -> None:
        for mode in ("legacy", "2026-07-28"):
            with self.subTest(protocol=mode):
                self._run_client(_INTERACTIVE_CLIENT, mode)
