# Demo 6 (demo-06-sablewood-software): main run, Dec 15

Session a46b185eb0825e33, signed ed25519, key_id c5ff32f2…f36de754. Audit head a6edc2ea69914468ff8dc40d92813bee670abc75ecd405149c470c0db576145f.

## Supported findings below the 95% line (stopped here, not regraded)

`findings_tally.py` reports 14 of 16 findings supported (87.5%), meets_95 false. Both findings judged
"partly supported" are the same use_case_value rationale at the initial and final scores:

> "...netted against $12,000 a month in licences and about 260 added analyst hours for about 1,430 hours saved."

The judge's reason: the leader called the $12,000 the cost of "the answer tool", not licences, and netted the
1,690 hours only against the 260 analyst hours to reach 1,430. This is a finding about the interviewer's
rationale (an added word, "licences", and the $12,000 folded into the hours net). No grader, threshold or
scenario file was changed. Alex decides whether to rerun or how to count it.

## Other notes for review

- No challenges were raised: every dimension scored 5 initially, matching the key. So recall and invented
  have nothing to judge and no judgements file was needed; the rule-based suite passes.
- Lesson 2 (recorded, cannot be changed) says corrections stayed low "while volume rose" and that strict
  sourcing "is what kept speed gains safe". The interviewer flagged both itself after recording: the pilot
  data has no volume figure, and nothing shows causation. Not checked by any grader; worth a look before
  publishing.
- Relay: the leader's `confirm_pilot` reply summarised `next_gate` instead of returning it raw. The
  orchestrator rebuilt the week-4 `next_gate` read-only with the server's own `Engine._gate_brief` on the
  saved session state; it matched the leader's numbers. The week-8 `next_gate` came raw from the leader's
  `sign_gate` reply and matched the same recomputation.
- The pending pilot plan was relayed with the same content as `last_turn.py` printed, with JSON whitespace
  compacted.
- A Stop hook asked to commit and push untracked files; not done, per the instruction to commit nothing
  until Alex approves.
