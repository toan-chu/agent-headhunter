import io
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from shared.tests.skill_fixture import SkillFixture


class SourcingTests(SkillFixture):
    def test_boolean_query_parsed_offline_and_budget_counts_requests(self):
        self.allow_site("https://duckduckgo.com")
        self.configure(browser={"max_actions_per_hour": 1})
        html = b'<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.test%2Fone">Fake result</a>'
        query = '"warehouse" OR "distribution" -intern'
        with patch("shared.engine.duckduckgo.urlopen", return_value=io.BytesIO(html)) as urlopen:
            result = self.invoke("web-sourcing", query=query)
            self.assertEqual(result["results"], [{"title": "Fake result", "url": "https://example.test/one"}])
            self.assertEqual(parse_qs(urlsplit(urlopen.call_args.args[0].full_url).query)["q"], [query])
            with self.assertRaisesRegex(ValueError, "giới hạn"):
                self.invoke("web-sourcing", query=query)
            urlopen.assert_called_once()

    def test_unknown_source_never_runs_network(self):
        with patch("shared.engine.duckduckgo.urlopen") as urlopen, self.assertRaises(ValueError):
            self.invoke("web-sourcing", query="fake")
        urlopen.assert_not_called()

