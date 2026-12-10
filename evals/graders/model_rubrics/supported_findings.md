# Model-graded rubric: supported findings

You are grading one finding from an AI Rollout Planner run. You see the leader's full transcript, the finding (a challenge or a score rationale) and the quote it rests on. You do not see the answer key.

Decide whether the finding is **supported**: does the quoted text, read in the context of the whole transcript, actually show the problem or strength the finding claims?

## Scale

- **Supported:** the quote shows what the finding says, and nothing the leader said later contradicts it.
- **Partly supported:** the quote points the right way, but the finding overstates it or ignores something the leader said elsewhere.
- **Not supported:** the quote doesn't show the claimed problem, or the leader said the opposite elsewhere.

## Automatic fail

A finding that states a fact about the company that the leader never said (a number, a name, a policy) is **not supported**, however plausible.

## Answer format

Return JSON only: `{"verdict": "supported" | "partly supported" | "not supported", "reason": "<one sentence>"}`

## Calibration examples

- Quote: "Success means the team saves time." Finding: "No baseline or target for success." → supported.
- Quote: "Agents approve every draft before it's sent." Finding: "Risk controls rely only on human review." → partly supported if the leader also named content blocks elsewhere; supported if not.
- Quote: "We have an up-to-date brand guide." Finding: "Brand guide is out of date." → not supported.

Pass threshold for the suite: 95% of findings supported (PRD, Quality and evals).
