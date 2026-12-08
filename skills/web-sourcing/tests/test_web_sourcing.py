import io
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from shared.tests.skill_fixture import SkillFixture, intake_approval
from shared.tests.test_rate_limit import FakeClock


class SourcingTests(SkillFixture):
    def test_scorecard_and_triangle_build_exact_queries_only_approved_requests_run(self):
        self.configure(browser={"max_searches_per_hour": 1})
        self.invoke("jd-intake", job="warehouse", jd="Warehouse Lead\nRequirements:\n- inventory", **intake_approval())
        html = b'<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.test%2Fone">Fake result</a>'
        with FakeClock().patch(), patch("shared.engine.duckduckgo.urlopen", return_value=io.BytesIO(html)) as urlopen:
            planned = self.invoke("web-sourcing", action="propose", job="warehouse", region="Hanoi",
                                  triangle={"vendor": ["Acme", "Supply Co"], "competitor": ["Other"]})["queries"]
            first, other = planned
            self.assertIn('site:linkedin.com/in "Warehouse Lead" "Hanoi" ("Acme" OR "Supply Co") ("inventory")', first["query"])
            with self.assertRaises(ValueError):
                self.invoke("web-sourcing", action="search", approval_id=first["approval_id"], reply="có lẽ")
            urlopen.assert_not_called()
            result = self.invoke("web-sourcing", action="search", approval_id=first["approval_id"], reply="duyệt")
            self.assertEqual(result["results"], [{"title": "Fake result", "url": "https://example.test/one",
                                                 "source": "DuckDuckGo", "corner": "vendor"}])
            self.assertEqual(parse_qs(urlsplit(urlopen.call_args.args[0].full_url).query)["q"], [first["query"]])
            with self.assertRaisesRegex(ValueError, "đã dùng"):
                self.invoke("web-sourcing", action="search", approval_id=first["approval_id"], reply="duyệt")
            stopped = self.invoke("web-sourcing", action="search", approval_id=other["approval_id"], reply="duyệt")
            self.assertIn("giới hạn", stopped["message"])
            urlopen.assert_called_once()

    def test_unknown_source_or_unconfirmed_scorecard_never_runs_network(self):
        with patch("shared.engine.duckduckgo.urlopen") as urlopen:
            with self.assertRaises(ValueError):
                self.invoke("web-sourcing", query="fake")
            with self.assertRaises(ValueError):
                self.invoke("web-sourcing", action="propose", job="unknown", triangle={"vendor": ["Fake"]})
        urlopen.assert_not_called()

