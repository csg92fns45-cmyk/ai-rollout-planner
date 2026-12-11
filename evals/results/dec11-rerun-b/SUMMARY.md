# Eval rerun B, 2026-12-11: cards 05-08

Interviewer change under test: "don't turn a fact into a conclusion". Main at f1419f6. Each card ran with a fresh leader and a fresh interviewer, relayed only with last_turn.py; every check ran in a fresh session.

| Card | Leader fidelity | Initial verdict (key) | Final verdict (key) | Planted flaws | Flagged challenges: rubric verdict | Supported findings |
| --- | --- | --- | --- | --- | --- | --- |
| 05 Quillmark | valid, 11/11 + sign-off | Not ready (Not ready) | Not ready (Not ready) | 3/3 | 0 of 3 | 18/19 supported, 1 partly |
| 06 Tessellate | valid, 13/13 + sign-off | Not ready (Not ready) | Ready to approve (Ready to approve) | 3/3 | 1 of 5: real gap (use_case_value) | 19/21 supported, 2 partly |
| 07 Brindlewood | valid, 9/9 + sign-off | Not ready (Not ready) | Ready to approve (Ready to approve) | 2/3, missed workflow-no-handoff | 1 of 3: real gap (data_and_tool_readiness) | 19/19 supported |
| 08 Wrenfield | valid, 13/13 + sign-off | Not ready (**Needs work**) | Ready to approve (Ready to approve) | 3/3 | 1 of 5: invented (risk_and_controls) | 21/21 supported |

Totals: 4 valid runs, no reruns. Verdicts matching the key: 7 of 8 (87.5%). Planted flaws: 11 of 12 (91.7%). Suite-flagged challenges: 3 of 16 (18.8%, over the 10% threshold, so the suite reports failed); after the rubric, 1 invented and 2 real gaps, which need human review. Supported findings: 80 judged, 77 supported, 3 partly supported, 0 not supported.

Full suite output over all four runs: suite-all-cards.txt.
