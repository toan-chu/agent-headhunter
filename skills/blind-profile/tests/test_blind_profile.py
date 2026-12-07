from shared.tests.skill_fixture import SkillFixture


class BlindTests(SkillFixture):
    def test_removes_contact_and_supplied_names_from_preview(self):
        result = self.invoke("blind-profile",
                             text="Fake Person, fake@example.test, +00 000 000 000, www.example.test/fake, Demo Employer",
                             remove=["Fake Person", "Demo Employer"])
        for sensitive in ("Fake Person", "fake@", "000 000", "example.test", "Demo Employer"):
            self.assertNotIn(sensitive, result["preview"])

