"""Pin the semantics of the importable OpenTLV tag rulesets."""

import json
from pathlib import Path
import unittest


RULESETS = Path(__file__).resolve().parents[1] / ".github" / "rulesets"
RELEASE_APP_ID = 5832221


def load(name):
    return json.loads((RULESETS / name).read_text(encoding="utf-8"))


class RulesetTests(unittest.TestCase):
    def test_only_the_reviewed_rulesets_are_present(self):
        self.assertEqual(sorted(path.name for path in RULESETS.iterdir()),
                         ["create-release-tags.json", "immutable-tags.json"])

    def test_immutable_tags_restricts_updates_and_deletions_without_bypass(self):
        self.assertEqual(load("immutable-tags.json"), {
            "name": "immutable-tags",
            "target": "tag",
            "enforcement": "active",
            "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["~ALL"], "exclude": []}},
            "rules": [{"type": "update"}, {"type": "deletion"}],
        })

    def test_release_tag_creation_bypassed_only_by_the_release_app(self):
        ruleset = load("create-release-tags.json")
        self.assertEqual(ruleset, {
            "name": "create-release-tags",
            "target": "tag",
            "enforcement": "active",
            "bypass_actors": [{
                "actor_type": "Integration",
                "actor_id": RELEASE_APP_ID,
                "bypass_mode": "always",
            }],
            "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
            "rules": [{"type": "creation"}],
        })
        self.assertIs(type(ruleset["bypass_actors"][0]["actor_id"]), int)


if __name__ == "__main__":
    unittest.main()
