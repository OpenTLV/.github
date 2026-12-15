"""Pin the semantics of the importable OpenTLV rulesets."""

import json
from pathlib import Path
import unittest


RULESETS = Path(__file__).resolve().parents[1] / ".github" / "rulesets"
RELEASE_APP_ID = 5832221
GITHUB_ACTIONS_APP_ID = 15368


def load(name):
    return json.loads((RULESETS / name).read_text(encoding="utf-8"))


class RulesetTests(unittest.TestCase):
    def test_only_the_reviewed_rulesets_are_present(self):
        self.assertEqual(sorted(path.name for path in RULESETS.iterdir()),
                         ["create-release-tags.json", "immutable-tags.json",
                          "main-protection.json"])

    def test_main_protection_matches_the_governance_baseline(self):
        ruleset = load("main-protection.json")
        self.assertEqual(ruleset, {
            "name": "main-protection",
            "target": "branch",
            "enforcement": "active",
            "bypass_actors": [],
            "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
            "rules": [
                {"type": "deletion"},
                {"type": "non_fast_forward"},
                {"type": "required_signatures"},
                {"type": "pull_request", "parameters": {
                    "required_approving_review_count": 0,
                    "dismiss_stale_reviews_on_push": False,
                    "required_reviewers": [],
                    "require_code_owner_review": False,
                    "dismissal_restriction": {"enabled": False, "allowed_actors": []},
                    "require_last_push_approval": False,
                    "required_review_thread_resolution": True,
                    "require_extra_approval_for_unattributed_changes": True,
                    "allowed_merge_methods": ["merge"],
                }},
                {"type": "required_status_checks", "parameters": {
                    "strict_required_status_checks_policy": True,
                    "do_not_enforce_on_create": False,
                    "required_status_checks": [
                        {"context": "quality", "integration_id": GITHUB_ACTIONS_APP_ID},
                        {"context": "workflow-analyzers", "integration_id": GITHUB_ACTIONS_APP_ID},
                    ],
                }},
            ],
        })
        checks = ruleset["rules"][4]["parameters"]["required_status_checks"]
        self.assertTrue(all(type(check["integration_id"]) is int for check in checks))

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
