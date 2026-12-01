import unittest

from tools.session_route import evidence_writer


class SessionRouteTests(unittest.TestCase):
    def test_existing_writers_and_new_courses(self):
        shared = {"Items_Input", "Events_Input"}
        legacy = {"Knowledge", "Practice_Log", "JP_Items", "JP_Practice_Log"}
        for language, tabs, expected in [
            ("en", legacy | shared, "Practice_Log"),
            ("ja", legacy | shared, "JP_Practice_Log"),
            ("ja", shared, "Events_Input"),
            ("fr", shared, "Events_Input"),
        ]:
            with self.subTest(language=language, tabs=tabs):
                self.assertEqual(evidence_writer(language, tabs), expected)

    def test_incomplete_storage_does_not_redirect_an_attempt(self):
        for language, tabs in [
            ("ja", {"JP_Items", "Items_Input", "Events_Input"}),
            ("en", {"Items_Input", "Events_Input"}),
            ("fr", {"Events_Input"}),
            ("", {"Items_Input", "Events_Input"}),
        ]:
            with self.subTest(language=language):
                with self.assertRaises(ValueError):
                    evidence_writer(language, tabs)
