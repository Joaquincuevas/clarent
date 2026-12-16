# Call for contributors (Discussions → Announcements, then r/opensource)

Attach the video (`docs/assets/clarent-demo.mp4`) to the Discussions post: dragging it into the editor uploads it
and GitHub plays it inline.

**Title**

```
Clarent: implement a classic decision method as a small, tested Python tool (good first issues with specs)
```

**Body**

```markdown
Clarent turns classic methods (CIA's ACH, Kepner-Tregoe, TRIZ, control charts…) into deterministic, stdlib-only
Python tools for developers and AI agents. Ten people outside the project have already contributed (two of the
latest methods, Delphi and CARVER, came from a first-time contributor), and I'd like to grow that.

The best way in is to **implement one method**. Each one is a self-contained folder, and each issue has the
deterministic core spelled out, sources to start from and acceptance criteria:
- Pugh decision matrix (#30), Heilmeier gate (#5), Key Assumptions Check (#44), Ishikawa → ACH (#45)
- Suh's design matrix (#63), bow-tie barriers (#64), House of Quality (#65), Zwicky's morphological box (#66),
  Design Structure Matrix from imports (#67), Theory of Constraints on a delivery pipeline (#68)

Or something smaller:
- Docs: a "Which method should I use?" page (#70), a glossary in English and Spanish (#51), docs pages for fermi
  (#39) and brier (#42)
- MCP setup pages for Claude Desktop, VS Code and Windsurf (#73) and Codex CLI (#90); try the server in Cursor (#74)
- Spanish output for delphi (#95) and carver (#96); `--format json` for `ach next` (#85) and `aar report` (#86)
- A demo GIF of `clarent triz-matrix` (#69), an icon for the Claude Code plugin (#11)

Never contributed before? Issues labelled first-timers-only are kept for you:
https://github.com/Joaquincuevas/clarent/labels/first-timers-only

Codespace with the tests running on startup: https://codespaces.new/Joaquincuevas/clarent?quickstart=1
Contributing guide with a one-page architecture: https://github.com/Joaquincuevas/clarent/blob/main/CONTRIBUTING.md
All good first issues: https://github.com/Joaquincuevas/clarent/labels/good%20first%20issue

First reply within 48 h; every contributor is in the README table and thanked by name in releases.
```
