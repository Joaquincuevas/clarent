# Call for contributors (Discussions → Announcements, then r/opensource)

**Title**

```
Clarent: implement a classic decision method as a small, tested Python tool (good first issues with specs)
```

**Body**

```markdown
Clarent turns classic methods (CIA's ACH, Kepner-Tregoe, TRIZ, control charts…) into deterministic, stdlib-only
Python tools for developers and AI agents. Three people outside the project have already contributed, and I'd like
to grow that.

The best way in is to **implement one method**. Each one is a self-contained folder, and each issue has the
deterministic core spelled out, sources to start from and acceptance criteria:
- Pugh decision matrix (#30), Heilmeier gate (#5), Key Assumptions Check (#44), Ishikawa → ACH (#45),
  Delphi rounds (#46), CARVER threat prioritization (#47)

Or something smaller:
- `clarent doctor --format json` (#48), shell completion (#49), CITATION.cff (#50)
- Docs: a glossary of the methods' terms in English and Spanish (#51)
- Fix: the red team engine refuses a whole file over one formatting slip (#26)

Codespace with the tests running on startup: https://codespaces.new/Joaquincuevas/clarent?quickstart=1
Contributing guide with a one-page architecture: https://github.com/Joaquincuevas/clarent/blob/main/CONTRIBUTING.md
All good first issues: https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue

First reply within 48 h; every contributor is in the README table and thanked by name in releases.
```
