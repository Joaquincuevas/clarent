# Outreach: 10 projects and people to propose integrations to

Real proposals only, one at a time, through each project's own channel. No promotion in unrelated threads.

| # | Who | Proposal |
|---|---|---|
| 1 | hesreallyhim/awesome-claude-code | Submit Clarent through their resource form (not a PR); they review skills/plugins |
| 2 | obra/superpowers (skills library) | A "competing hypotheses" debugging skill that calls `clarent ach`, as an optional companion |
| 3 | tjboudreaux/cc-thinking-skills | Their skills are prompts; offer Clarent's engines as the computing back end for ACH/KT/TRIZ |
| 4 | pytest maintainers | The `spc` and `kt` evals used pytest's CI data; share the findings and ask if a CI-health report would help them |
| 5 | Fabric (danielmiessler/fabric) | A pattern that outputs Clarent-ready JSON (hypotheses/evidence) so `clarent ach` can score it |
| 6 | MCP server registries (Glama, Smithery) | List `clarent mcp`; Glama's listing is also what awesome-mcp-servers asks for |
| 7 | TRIZ researchers who maintain matrix transcriptions | Help resolve the 29 contested matrix cells documented in methods/triz-matrix/clarent_triz/data/DATA_LICENSE.md |
| 8 | Teachers of structured analytic techniques (intelligence/decision courses) | Use Clarent's ACH and KAC as classroom tools; ask for real worked cases |
| 9 | SRE/incident tooling (e.g. open-source postmortem projects) | Feed postmortems into `clarent aar` for computed verdicts and owned actions |
| 10 | Universidad de los Andes (Ingeniería) | Workshop: "debugging with CIA and Toyota methods" for students, with good first issues as the hands-on part |

## Drafts

**2. superpowers**
> Hi! Clarent is an Apache-2.0 set of deterministic engines for classic methods (ACH, Kepner-Tregoe, TRIZ…). Your
> debugging skills already push for hypotheses before fixes; would an optional skill that hands the hypotheses to
> `clarent ach` (scoring, refusal of evidence without references, next-best test) fit superpowers? Happy to write it
> to your conventions.

**3. cc-thinking-skills**
> Hi! I like your thinking skills. Several of them (ACH, Kepner-Tregoe, TRIZ) exist in Clarent as stdlib-only engines
> that compute and can refuse bad input. Would you be open to the skills optionally calling those engines for the
> scoring step? I can open a PR for one skill so you can judge.

**4. pytest**
> Hi! While evaluating Clarent's control-chart (`spc`) and Kepner-Tregoe (`kt`) methods I used pytest's public CI
> history (228 runs / 642 job results). The analysis found the PR that cut the median CI time from 15.5 to 13.4 min
> and the two failing runs of an intermittent failure. Would a short write-up of the method, or a periodic CI-health
> report, be useful to you? No action needed if not.

**5. Fabric**
> Hi! Would a pattern that outputs "competing hypotheses + evidence" JSON in Clarent's format be welcome? It would let
> users pipe Fabric's output into a deterministic scorer (`clarent ach score`).

**7. TRIZ matrix maintainers**
> Hello! Clarent ships Altshuller's 1973 contradiction matrix with a documented chain of title; 29 of 1,248 cells
> differ between transcriptions (listed in methods/triz-matrix/clarent_triz/data/DATA_LICENSE.md). Would you be willing to compare them with your source?

**8. Structured analytic techniques teachers**
> Hello! Clarent implements ACH and the Key Assumptions Check (from the CIA's Tradecraft Primer) as small open-source
> tools that score and refuse unsupported evidence. Would it be useful in your course? I'd value real (public) cases
> to add as worked examples.

**9. Postmortem tooling**
> Hi! Clarent's `aar` turns an incident review into computed verdicts and refuses actions without an owner and a
> check. Would an export from your postmortem format into `clarent aar` input be useful? I can write the converter.

**10. UAndes (Spanish)**
> Hola: propongo un taller de 2 horas, "Depurar con métodos de la CIA y de Toyota", con Clarent (open source,
> Python). La parte práctica sería que cada grupo resuelva un "good first issue" real del proyecto y lo deje como PR.

**1 and 6** are submission forms, not messages: fill them in from the README.
