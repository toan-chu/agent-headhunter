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
            assert names == {"list_skills", "start_case", "case_status", "run_case_step", "review_case", "revise_case"}, names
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


asyncio.run(main())
"""


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install requirements-mcp.txt for the stdio test.")
class MCPTransportTests(unittest.TestCase):
    def test_real_stdio_transport_with_a_fixture_workspace(self) -> None:
        with tempfile.TemporaryDirectory(prefix="headhunter MCP ") as directory:
            project = Path(directory)
            package = project / "engine"
            package.mkdir()
            for name in ("mcp_server.py", "skill_catalog.py"):
                shutil.copyfile(ROOT / "engine" / name, package / name)
            (package / "case.py").write_text(
                "def dispatch(root, action, data):\n"
                "    if action == 'start' and data == {'jd': 'Vị trí tuyển mẫu', 'language': 'vi'}:\n"
                "        return {'status': 'ok', 'run': 'sample-case'}\n"
                "    if action == 'status':\n"
                "        raise OSError('synthetic private exception')\n"
                "    return {'status': 'ok'}\n",
                encoding="utf-8",
            )
            skill = project / "skills" / "sample" / "SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text(SKILL, encoding="utf-8")
            child = subprocess.run(
                [sys.executable, "-B", "-c", _CLIENT, str(project), mcp_config(project, "claude", sys.executable)],
                capture_output=True, text=True, encoding="utf-8", timeout=30,
            )
            self.assertEqual(child.returncode, 0, child.stdout + child.stderr)
