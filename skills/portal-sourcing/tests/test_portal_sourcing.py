import json
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

from shared.engine.memory_io import record_status
from shared.engine.run_log import command
from shared.tests.skill_fixture import SkillFixture
from shared.tests.test_rate_limit import FakeClock


SITE = "https://portal.example.test"


class FakeBrowser:
    def __init__(self, url=SITE, snapshot='- searchbox "Find" [ref=e1]\n- button "Send" [ref=e2]'):
        self.url, self.snapshot, self.tabs = url, snapshot, [{"id": "t1", "targetId": "1234ABCD" * 4}]
        self.calls = []

    def run(self, command, **kwargs):
        args = command[command.index("--no-auto-dialog") + 1:]
        verbs = {"open", "get", "tab", "snapshot", "fill", "click"}
        index = next(i for i, token in enumerate(args) if token in verbs)
        action = args[index:]
        self.calls.append((command, action))
        if action[:2] == ["tab", "list"]:
            text = json.dumps({"success": True, "data": {"tabs": self.tabs}})
        elif action == ["get", "url"]:
            text = self.url
        elif action == ["get", "title"]:
            text = "Hồ sơ giả"
        elif action == ["snapshot"]:
            text = self.snapshot
        else:
            if action[0] == "open":
                self.url = action[1]
            text = ""
        return CompletedProcess([], 0, text.encode("utf-8"), b"")


class PortalTests(SkillFixture):
    def setUp(self):
        super().setUp()
        self.allow_site(SITE)
        self.clock = FakeClock()
        self.browser = FakeBrowser()
        self.enterContext(self.clock.patch())
        self.enterContext(patch("shared.engine.browser.shutil.which", return_value="fake-browser"))
        self.enterContext(patch("shared.engine.browser.subprocess.run", side_effect=self.browser.run))

    def portal(self, **payload):
        return self.invoke("portal-sourcing", site_url=SITE, **payload)

    def teach(self, step="s", **payload):
        return self.portal(action="teach", step=step, reply="đúng", **payload)

    def test_learning_binds_each_exact_action_and_graduated_cannot_send_pay_or_connect(self):
        taught = self.teach(operation="fill-search", label="Find", role="searchbox")
        plan = self.portal(action="propose", step="s", text="warehouse")
        with self.assertRaises(ValueError):
            self.portal(action="execute", step="s", text="warehouse")
        with self.assertRaises(ValueError):
            self.portal(action="execute", step="s", text="another", approval_id=plan["approval_id"], reply="duyệt")
        self.assertFalse(self.browser.calls)
        result = self.portal(action="execute", step="s", text="warehouse", approval_id=plan["approval_id"], reply="duyệt")
        self.assertEqual(result["session"]["actions"], 1)
        self.assertIn(["fill", "@e1", "warehouse"], [a for _, a in self.browser.calls])
        with self.assertRaises(ValueError):
            self.portal(action="execute", step="s", text="warehouse", approval_id=plan["approval_id"], reply="duyệt")

        from datetime import datetime
        record_status(self.root / "memory", Path(taught["saved"]).relative_to("memory"), "graduated",
                      user_reply="Graduate", at=datetime.now().astimezone())
        self.portal(action="execute", step="s", text="inventory")
        before = len(self.browser.calls)
        for action in ("click", "fill", "press", "eval", "send", "connect", "purchase", "save", "open"):
            with self.subTest(action=action), self.assertRaises(ValueError):
                self.portal(action=action)
        for label in ("Send InMail", "Connect", "Purchase", "Thanh toán", "Gửi tin", "Buy now", "Account settings"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                self.teach(step="unsafe", operation="filter", role="button", label=label)
        self.assertEqual(len(self.browser.calls), before)

    def test_captcha_stops_before_click_and_requires_new_run_after_user_verifies(self):
        first = command(self.root, "new", {"work": "source"})["run"]
        self.teach(operation="filter", role="checkbox", label="Hà Nội")
        proposed = self.portal(run=first, action="propose", step="s")
        self.browser.snapshot = '- checkbox "Hà Nội" [ref=e3]\n- heading "Security verification"'
        halted = self.portal(run=first, action="execute", step="s", approval_id=proposed["approval_id"], reply="duyệt")
        self.assertEqual(halted["state"], "stopped")
        self.assertFalse(any(a[0] == "click" for _, a in self.browser.calls))
        self.assertIn("xác minh", (self.root / "run" / first / "trace.md").read_text(encoding="utf-8"))
        before = len(self.browser.calls)
        self.portal(run=first, action="snapshot")
        self.assertEqual(len(self.browser.calls), before)
        second = command(self.root, "new", {"work": "source"})["run"]
        self.browser.snapshot = '- checkbox "Hà Nội" [ref=e3]'
        self.assertEqual(self.portal(run=second, action="snapshot")["state"], "stopped")
        ok = self.portal(run=second, action="snapshot", resolved_reply="Tôi đã xác minh, mở việc tìm mới.")
        self.assertIn("Hà Nội", ok["snapshot"])

    def test_profile_flags_and_one_tab_with_verified_profile_path(self):
        self.configure(browser={"connection": "profile", "headed": False, "max_actions_per_hour": 5})
        self.browser.url = "about:blank"
        self.assertTrue(self.portal(action="prepare-profile", reply="đúng")["needs_user_login"])
        launch = self.browser.calls[0][0]
        self.assertIn("--headed", launch)
        self.assertIn(str(self.root / ".local/chrome-profile"), launch)
        self.teach(operation="open-profile", profile_prefix="/candidate/")
        with self.assertRaises(ValueError):
            self.portal(action="propose", step="s", url="https://different.test/candidate/1")
        with self.assertRaises(ValueError):
            self.portal(action="propose", step="s", url=SITE + "/candidate/%2e%2e/settings")
        self.browser.tabs.append({"id": "t2"})
        self.assertEqual(self.portal(action="snapshot")["state"], "stopped")
        self.assertIn("--headed=false", self.browser.calls[-1][0])
        self.browser.tabs.pop()
        plan = self.portal(action="propose", step="s", url=SITE + "/candidate/1", corner="vendor")
        saved = self.portal(action="execute", step="s", url=SITE + "/candidate/1", corner="vendor",
                            approval_id=plan["approval_id"], reply="ok")
        self.assertEqual(saved["results"][0]["corner"], "vendor")
        self.assertIn("--pin-tab", self.browser.calls[-1][0])

