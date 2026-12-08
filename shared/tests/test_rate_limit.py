from contextlib import ExitStack
from datetime import datetime
from unittest.mock import patch

from shared.engine.rate_limit import SourcingStopped, sourcing_budget
from shared.engine.workspace import settings
from shared.tests.skill_fixture import SkillFixture


class FakeClock:
    def __init__(self, hour=9):
        self.now = datetime(2026, 12, 8, hour).timestamp()
        self.waits = []

    def sleep(self, seconds):
        self.waits.append(seconds)
        self.now += seconds

    def patch(self):
        stack = ExitStack()
        stack.enter_context(patch("shared.engine.rate_limit.time.time", side_effect=lambda: self.now))
        stack.enter_context(patch("shared.engine.rate_limit.time.sleep", side_effect=self.sleep))
        return stack


class BudgetTests(SkillFixture):
    def budget(self, session="one", channel="portal", resolved=None):
        domain = "portal.example.test" if channel == "portal" else "duckduckgo.com"
        return sourcing_budget(self.root, settings(self.root), channel, domain, session, resolved)

    def test_wait_ranges_vary_and_portal_and_web_have_separate_limits(self):
        clock = FakeClock()
        self.configure(browser={"max_actions_per_hour": 3, "max_searches_per_hour": 3})
        with clock.patch(), patch("shared.engine.rate_limit.random.uniform", side_effect=[4.5, 8.5, 11, 12, 28, 22]):
            with self.budget() as budget:
                for _ in range(3):
                    budget.reserve()
                self.assertEqual(clock.waits, [4.5, 8.5])
                self.assertEqual(budget.metrics["wait_seconds"], 13)
                with self.assertRaisesRegex(SourcingStopped, "mỗi giờ"):
                    budget.reserve()
            with self.budget(channel="web") as budget:
                for _ in range(3):
                    budget.reserve()
                self.assertEqual(clock.waits[-2:], [12, 28])
                with self.assertRaisesRegex(SourcingStopped, "mỗi giờ"):
                    budget.reserve()

    def test_office_hours_daily_profile_cap_and_break(self):
        clock = FakeClock(hour=7)
        self.configure(browser={"max_profiles_per_day": 9, "max_actions_per_hour": 20})
        with clock.patch(), patch("shared.engine.rate_limit.random.uniform", side_effect=lambda lo, hi: (lo + hi) / 2), patch(
            "shared.engine.rate_limit.random.randint", return_value=8
        ):
            with self.budget() as budget:
                with self.assertRaisesRegex(SourcingStopped, "Ngoài giờ"):
                    budget.reserve()
                clock.now += 3600
                for _ in range(9):
                    budget.reserve(profile=True)
                self.assertEqual(clock.waits, [40] * 7 + [330])
                with self.assertRaisesRegex(SourcingStopped, "trong ngày"):
                    budget.reserve(profile=True)
            self.assertEqual(len(clock.waits), 8)

    def test_blocked_session_requires_user_and_halves_rate_for_24_hours(self):
        clock = FakeClock()
        self.configure(browser={"max_actions_per_hour": 4, "max_profiles_per_day": 10})
        with clock.patch(), patch("shared.engine.rate_limit.random.uniform", return_value=7.0):
            with self.budget() as original:
                original.reserve()
                with self.assertRaises(SourcingStopped):
                    original.stop("CAPTCHA", verify=True)
            with self.budget(resolved="đã xác minh") as original:
                with self.assertRaisesRegex(SourcingStopped, "Phiên này"):
                    original.reserve()
            with self.budget("two") as following:
                with self.assertRaisesRegex(SourcingStopped, "tự mở trang"):
                    following.reserve()
            with self.budget("two", resolved="đã xác minh") as following:
                following.reserve()
                self.assertEqual(clock.waits, [14.0])
                with self.assertRaisesRegex(SourcingStopped, "mỗi giờ"):
                    following.reserve()
            clock.now += 24 * 3600
            with self.budget("three") as later:
                for _ in range(4):
                    later.reserve()
                self.assertEqual(clock.waits[-3:], [7.0] * 3)
