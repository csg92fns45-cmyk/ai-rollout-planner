# demo-01-lindenshaw-capital: main run notes (2026-12-15)

Session 31803494895e74f5, model claude-opus-5-5, signed ed25519 with key_id
c5ff32f21a7f3671cd45d8e70c7293657311e2ac03fa2b4691e84a81f36de754. Run head
ab94ae6b3f15026be54242a485e31e0c2cd0aca62c4b589c478a14b7ebd9ca22.

## Relay notes (RUNBOOK step 4)

- Challenge 1 (risk lead, risk_and_controls): the text the interviewer saved with `save_answers`
  (turn 18, relayed to the leader) says "A busy advisor can miss a wrong number." The text it gave
  `raise_challenge` (stored on the challenge, and shown to the leader in the pending proposal) says
  "A busy advisor reading 1.3 hours' worth fewer prep minutes can miss a wrong number." The rest is the
  same. Both were relayed word for word from the log; nothing was reworded. The leader's answer and
  confirmation were unaffected (fidelity: faithful).
- Challenges 0-2: the interviewer's own replies gave the challenge text without the
  "Risk lead challenge (<dimension>):" prefix that the recorded turn carries. The recorded text was relayed.
- The `next_gate` data for weeks 4 and 8 is not in the audit log; it is returned only in the
  `confirm_pilot` / `sign_gate` replies. It was taken word for word from the leader agent's tool results
  and relayed to the interviewer.

## What to do if

Nothing under "What to do if" occurred. The interviewer raised one challenge per planted weakness
(data-no-permission, risk-human-will-check, measure-no-quality-test), in that order.

## Checks

- Leader fidelity: all 18 entries faithful (checks/main.leader_fidelity.json). Run valid.
- Suite (`--require-ed25519 --expect 1`, with judgements.json): passed (suite.json).
- Invented criticism: 0 flagged; 3 matched, all judged on target (checks/criticism/).
- Supported findings: 19 of 19 supported (checks/main.supported_findings.json).
