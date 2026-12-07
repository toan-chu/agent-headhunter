from subprocess import CompletedProcess
from unittest.mock import patch

from shared.tests.skill_fixture import SkillFixture


class PortalTests(SkillFixture):
    def setUp(self):
        super().setUp()
        self.allow_site("https://portal.example.test")

    def test_all_write_commands_stop_before_browser(self):
        with patch("shared.engine.browser.shutil.which", return_value="fake-browser"), patch(
            "shared.engine.browser.subprocess.run"
        ) as browser:
            for action in ("click", "fill", "press", "eval", "submit", "send", "connect", "save", "open"):
                with self.subTest(action=action), self.assertRaisesRegex(ValueError, "chỉ cho xem"):
                    self.invoke("portal-sourcing", action=action, site_url="https://portal.example.test")
        browser.assert_not_called()
        self.assertFalse((self.root / ".local").exists())

    def test_attaches_and_uses_only_read_commands_with_a_durable_limit(self):
        self.configure(browser={"max_actions_per_hour": 2})
        results = [CompletedProcess([], 0, b"https://portal.example.test/profile"), CompletedProcess([], 0, b"- button Send")]
        with patch("shared.engine.browser.shutil.which", return_value="fake-browser"), patch(
            "shared.engine.browser.subprocess.run", side_effect=results
        ) as browser:
            outcome = self.invoke("portal-sourcing", action="snapshot", site_url="https://portal.example.test")
            self.assertIn("button Send", outcome["snapshot"])
            self.assertIn("--auto-connect", browser.call_args_list[0].args[0])
            self.assertEqual(browser.call_args_list[0].args[0][-2:], ["get", "url"])
            self.assertEqual(browser.call_args_list[1].args[0][-2:], ["snapshot", "-i"])
            with self.assertRaisesRegex(ValueError, "giới hạn"):
                self.invoke("portal-sourcing", action="url", site_url="https://portal.example.test")
            self.assertEqual(browser.call_count, 2)

