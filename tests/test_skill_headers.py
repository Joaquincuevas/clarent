"""Skill headers must be plain YAML that a strict parser reads: other installers skip a skill that is not."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = sorted(ROOT.glob("methods/*/skill/SKILL.md")) + sorted(ROOT.glob("plugins/claude-code/skills/*/SKILL.md"))


def problems(header: str) -> list[str]:
    """Values that YAML would not read as the text they look like: `: ` or ` #` need quotes."""
    out = []
    for line in header.splitlines():
        m = re.match(r"([\w-]+): (.*)$", line)
        if m and m[2][:1] not in ("'", '"') and re.search(r":(\s|$)|\s#", m[2]):
            out.append(line)
    return out


class SkillHeaders(unittest.TestCase):
    def test_every_skill_header_is_strict_yaml(self):
        self.assertTrue(SKILLS)
        for path in SKILLS:
            with self.subTest(path.relative_to(ROOT).as_posix()):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n"))
                self.assertEqual(problems(text.split("---\n")[1]), [])

    def test_the_check_catches_an_unquoted_colon(self):
        self.assertEqual(len(problems("description: own history (forecasting): similar PRs")), 1)
        self.assertEqual(problems("description: 'own history (forecasting): similar PRs'"), [])


if __name__ == "__main__":
    unittest.main()
