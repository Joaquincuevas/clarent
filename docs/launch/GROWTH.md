# Growth plan (Dec 2026 – Mar 2027)

Where Clarent stands on Dec 16, 2026: **2 stars, 11 forks, 11 contributors** (the owner plus 10 outside), PyPI
`clarent-methods` 0.4.0, about 30 open good first issues (7 of them first-timers-only), a 48-second demo video. The
gap is not the repo, it is that almost nobody has seen it: every channel below is about reach, and the repo work is
about turning a visit into a star and a star into a pull request.

## Goals

| Date | Stars | Contributors (all, GitHub count) | Also |
|---|--:|--:|---|
| Dec 31, 2026 | 30 | 13 | Listed in the official MCP Registry and on goodfirstissue.dev |
| Jan 31, 2027 (v0.5) | 100 | 18 | 3 outside PRs merged per week on average |
| Mar 31, 2027 (v0.6) | 250 | 25 | One integration proposal from `outreach.md` accepted |

Check every Monday (paste into the Weekly log below):

```bash
gh api repos/Joaquincuevas/clarent --jq '"\(.stargazers_count) stars, \(.forks_count) forks"'
gh api 'repos/Joaquincuevas/clarent/contributors?per_page=100' --jq length
```

Traffic sources (Insights → Traffic → Referring sites) say which channel worked; repeat what brings stars, drop
what doesn't after two tries.

## Channels, in order

Ordered by expected result per hour of effort. **Stars** come from places where developers browse; **contributors**
come from places where people look for something to work on. Every post links the repo, and the visual ones carry
the video (`docs/assets/clarent-demo.mp4`, upload it natively: X, LinkedIn and Reddit show native video far more
than links).

### For contributors

| # | Channel | How | Text |
|--:|---|---|---|
| 1 | [goodfirstissue.dev](https://goodfirstissue.dev/) | Form; Clarent meets every requirement (≥ 10 contributors, ≥ 3 labelled issues, README, CONTRIBUTING, license, active) | [listings.md](listings.md#goodfirstissuedev) |
| 2 | [up-for-grabs.net](https://up-for-grabs.net/) | PR adding `_data/projects/clarent.yml` | [listings.md](listings.md#up-for-grabsnet) |
| 3 | [awesome-for-beginners](https://github.com/MunGell/awesome-for-beginners) | PR adding one entry to `data.json` | [listings.md](listings.md#awesome-for-beginners) |
| 4 | [CodeTriage](https://www.codetriage.com/) | Sign in with GitHub, add the repo | none |
| 5 | GitHub Discussions → Announcements, pinned | Post, then pin it | [contribute.md](contribute.md) |
| 6 | r/opensource, then r/Python's Showcase | Text post | [contribute.md](contribute.md), [reddit-python.md](reddit-python.md) |
| 7 | UAndes workshop | Proposal from `outreach.md` #10 | [outreach.md](outreach.md) |

### For stars

| # | Channel | How | Text |
|--:|---|---|---|
| 1 | Official MCP Registry | Release 0.4.1, then `mcp-publisher login github` and `mcp-publisher publish` | `server.json` |
| 2 | Show HN | Tue–Thu, 11:00 Chile; stay in the thread for 3 hours | [show-hn.md](show-hn.md) |
| 3 | r/ClaudeAI | Video post | [reddit-claudeai.md](reddit-claudeai.md) |
| 4 | r/mcp | Video post | [reddit-mcp.md](reddit-mcp.md) |
| 5 | awesome-claude-code | Their resource form (they don't take PRs) | [listings.md](listings.md#awesome-claude-code) |
| 6 | MCP directories: Glama, Smithery, PulseMCP, mcp.so | Submit forms; Glama's listing is what awesome-mcp-servers asks for | [listings.md](listings.md#mcp-directories) |
| 7 | awesome-mcp-servers | PR once Glama lists Clarent | [listings.md](listings.md#awesome-mcp-servers) |
| 8 | X and LinkedIn (es) | Native video + thread | [x.md](x.md), [linkedin-es.md](linkedin-es.md) |
| 9 | r/LocalLLaMA, r/Python Showcase | Text posts | [reddit-localllama.md](reddit-localllama.md), [reddit-python.md](reddit-python.md) |
| 10 | Related projects | One real proposal at a time | [outreach.md](outreach.md) |

Rules that keep the account and the repo credible: one channel per day; never the same text in two subreddits on the
same day; answer every comment within the first hours; disclose how the project was built where a site asks (HN,
Reddit); no star-for-star swaps or vote requests.

## Dates

Dates move if a post needs answers; nothing else is scheduled on Show HN day.

| Day | Time (Chile) | Do |
|---|---|---|
| Thu Dec 17 | 9:00 | Repo About: website `https://joaquincuevas.github.io/clarent/`, topics `mcp`, `mcp-server`, `claude-code-plugin`; Settings → Social preview: `docs/assets/social-preview.png`. Release 0.4.1 and publish to the MCP Registry |
| Thu Dec 17 | 11:00 | **Show HN**; stay in the thread until 14:00 |
| Fri Dec 18 | 11:00 | r/ClaudeAI (video) |
| Fri Dec 18 | 15:00 | LinkedIn (es) + X thread (video) |
| Mon Dec 21 | 12:00 | Discussions → Announcements: `contribute.md`, pinned, video attached |
| Mon Dec 21 | 15:00 | goodfirstissue.dev form, up-for-grabs PR, awesome-for-beginners PR, CodeTriage |
| Tue Dec 22 | any | awesome-claude-code form; Glama, Smithery, PulseMCP, mcp.so |
| Dec 23 – Jan 3 | | Holidays: no posts; answer issues and PRs within 48 h |
| Tue Jan 5 | 15:00 | r/mcp (video) |
| Wed Jan 6 | 12:00 | r/opensource (`contribute.md`) |
| Fri Jan 8 | 12:00 | r/Python Showcase |
| Tue Jan 12 | 12:00 | r/LocalLLaMA |
| From Jan 12 | | `outreach.md`: one proposal a week; awesome-mcp-servers PR once Glama lists Clarent |
| v0.5 release (end of Jan) | | Release notes thank each contributor by name; post the release in Discussions, X and LinkedIn |

If Show HN already went out on Dec 16, skip it and move r/ClaudeAI to Thu Dec 17.

## In the repo

Done in the same PR as this plan: the video at the top of both READMEs (a GIF that opens the full video) and on the
docs home page; a 1280×640 social preview image; this plan and the new posts.

Already in place: README "Contribute" section first, all-contributors table, CONTRIBUTING with a one-page
architecture, a Codespace that runs the tests on start, `good first issue` / `first-timers-only` / `difficulty/*`
labels, milestones v0.5–v1.0, five roadmap epics (#80–#84).

What keeps contributors coming back:
- First reply on a new issue or PR within 48 hours; review within a week.
- Thank people by name in the PR, the CHANGELOG and the release notes (already the habit).
- Offer a second, slightly harder issue to everyone who gets a first PR merged.
- Keep at least 10 unassigned good first issues and 3 first-timers-only open; unassign after 14 days without news.

## Weekly log

| Monday | Stars | Contributors | What moved them |
|---|--:|--:|---|
| Dec 14 | 2 | 11 | |
