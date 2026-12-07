from shared.tests.skill_fixture import SkillFixture


class PipelineTests(SkillFixture):
    def test_claim_blocks_duplicate_and_week_counts_events_once(self):
        common = {"candidate": "fake-cv", "on": "2026-12-07"}
        self.assertTrue(self.invoke("pipeline", action="claim", client="fake-client", owner="one", **common)["claimed"])
        self.assertFalse(self.invoke("pipeline", action="claim", client="fake-client", owner="two", **common)["claimed"])
        self.assertFalse(self.invoke("pipeline", action="claim", client="fake-client", owner="one", **common)["claimed"])
        for _ in range(2):
            self.invoke("pipeline", action="progress", job="fake-role", stage="screening", confirmed=True, **common)
        result = self.invoke("pipeline", action="week", on="2026-12-07")
        self.assertEqual(result["activity"], [{"job": "fake-role", "stage": "screening", "count": 1}])

