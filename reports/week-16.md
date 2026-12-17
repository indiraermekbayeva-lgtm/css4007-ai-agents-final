# Semester Week 16 Progress Report

## Completed Work

- I tested the baseline. All 192 Python tests and 10 JavaScript tests passed.
  I used 50 of the Python cases to check 20 offline scenarios.
- I ran 12 live CLI and Streamlit scenarios with `gpt-6-luna`. All passed
  after I replaced an expired API key. I used temporary progress.
- I added Rule-Based Mistake Detection for 12 patterns in seven topics.
  I added 39 pytest cases. The final review gave 231 passing Python tests
  and 10 passing JavaScript tests. All four guardrail scenarios passed.
- I tested one mistake per topic in the browser. All seven tips appeared.
  The tutor accepted all seven correct answers. An unknown mistake got
  general feedback.
- I updated the README and the [evaluation report](evaluation-report.md).
  It lists the live results I reported and my notes from L02.
  It also shows a separate offline trace with a mock model.
  I used Codex to help with code, tests, review and documentation.

## Important Commits

- Baseline: `989633e` — Add Streamlit interface and guided math practice.
  This commit is from Week 15.
- Week 16: [`b753ea44ac36cff1c6056e329d3c31b4fe46ab56`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/b753ea44ac36cff1c6056e329d3c31b4fe46ab56)
  — Implement rule-based mistake detection and regression tests.

## Current Functionality

The CLI and Streamlit Practice use the same Python rules. After a valid
wrong answer, the tutor checks for one clear match. It can explain a
possible mistake without showing the solution or making an extra LLM call.
The student can try again and still use both hints.

## Problems Encountered

Two live requests returned `HTTP 401 Unauthorized`. The old key had expired.
The baseline tutor also gave only general tips. Two different mistakes
can give the same wrong answer.

## Solutions

I replaced the key and ran the live checks again. The test launcher uses
the project key. Python uses `Fraction` to compare exact values.
If no rule fits or different rules give different tips, the tutor keeps
the general feedback.

## What I Learned

A wrong answer can suggest a mistake. It cannot prove how a student worked.
Mock tests let me repeat errors safely. Live tests helped me check the API
and the full workflow. I also learned to check the saved result after a turn.

### Remaining task for Week 16

I still need to prepare the [research paper presentation](paper-selection.md).

## Next Week

In Week 17, I will finish the final report and prepare the live demo. I will show a
full practice turn and explain how the guardrails stop unsafe actions.
