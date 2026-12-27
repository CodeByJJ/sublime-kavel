import json
import unittest

from kavel_studio import build_shot_spec, markdown_to_shotlist, validate_shot_spec


class TestKavelStudio(unittest.TestCase):
    def test_build_and_validate_default_spec(self):
        spec = build_shot_spec()
        ok, errors = validate_shot_spec(json.dumps(spec))
        self.assertTrue(ok)
        self.assertEqual(errors, [])

    def test_validate_catches_invalid_fields(self):
        bad = {
            "subject": "hi",
            "camera": {"move": "teleport"},
            "frame": {"aspect_ratio": "99:1", "duration_sec": 999},
        }
        ok, errors = validate_shot_spec(json.dumps(bad))
        self.assertFalse(ok)
        self.assertGreaterEqual(len(errors), 3)

    def test_markdown_to_shotlist_parses_scenes(self):
        md = """# Promo
## Scene 1 — Opening
Wide coastal shot with slow orbit camera around lighthouse.
## Scene 2 — Product Reveal
Close-up dolly-in on glowing studio lens.
"""
        res = markdown_to_shotlist(md)
        self.assertEqual(res["shot_count"], 2)
        self.assertEqual(res["shots"][0]["spec"]["camera"]["move"], "orbit")
        self.assertEqual(res["shots"][1]["spec"]["camera"]["move"], "dolly-in")


if __name__ == "__main__":
    unittest.main()
