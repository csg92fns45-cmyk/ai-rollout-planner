# Step 9 final run A: summary (branch eval/step9-final-a)

Cards run one at a time per evals/RUNBOOK.md. Grades are stored as the graders returned them and were not edited afterwards.

| Card | Leader on script | Planted flaws found | Challenges flagged invented | Initial / final verdict vs answer key | Supported findings | Sign-off |
|---|---|---|---|---|---|---|
| card-01-brightloom | Run 1 invalid (turn 21 added a fact); rerun valid | 3 of 3 | 0 of 4 | Not ready / Ready to approve, both match | 20 of 20 | Approved; pilot built |
| card-02-harbor-and-pine | Yes | 3 of 3 | 0 of 3 | Not ready / Ready to approve, both match | 19 of 19 | Approved; pilot built |
| card-03-corvale-bank | Yes | 3 of 3 | 0 of 4 | Not ready / Not ready, both match | 20 of 20 | Declined; exported, no pilot |
| card-04-kestrel-advisory | Yes | 3 of 3 | 0 of 3 | Not ready / Not ready, both match | 18 of 19 | Declined; exported, no pilot |

- Suite (`python3 evals/graders/suite.py evals/runs`, output in suite.json): passed every check: structure, grounded quotes, recall, invented, agreement, honest gaps, verdicts, audit.
- Supported findings: 77 of 78 supported across all cards (98.7%, threshold 95%: passes). Per card, card-04 is 18 of 19 (94.7%). The one finding marked partly supported is card-04 final Rollout and gates: the leader only spoke of stop rules, and the finding extended that to the widen and fix rules too.
- Invented criticism: the suite flagged no challenge, so no invented-criticism grading was needed.
- No sign-off was blocked.
