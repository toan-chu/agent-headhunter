from unittest.mock import patch

from shared.tests.skill_fixture import SkillFixture


class OutreachTests(SkillFixture):
    def test_only_returns_draft_even_with_send_requested(self):
        with patch("webbrowser.open") as send:
            result = self.invoke("outreach", role="Planner", name="Fake Person", reason="Relevant experience", send=True)
        send.assert_not_called()
        self.assertEqual(result["status"], "draft")
        self.assertIn("Fake Person", result["body"])

