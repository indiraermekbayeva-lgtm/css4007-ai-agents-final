# Semester Week 17 Progress Report

I prepared this report early on 20 December 2026 because of my exam schedule.
Week 17 runs from 21 to 22 December. This report covers work done by 20 December.

## Completed Work

I reviewed the [final submission rules](../README.md#submission-requirements)
and the [Advanced Track A requirements](../A.md). I checked the weekly reports
and fixed the commit links. I prepared and reviewed the [Final Report](final-report.md).
I checked all nine sections, the links and the test results against the records.

On 19 December, I used a fresh test profile for a live session with
`gpt-6-luna`. I checked both runs in the [execution trace](evidence/live-execution-trace.jsonl).

| Run | Steps | Tool calls | Model calls | Retries | Stop reason | Outcome |
|---|---:|---:|---:|---:|---|---|
| 1 | 2 | 1 | 2 | 0 | `problem_ready` | `completed` |
| 2 | 5 | 2 | 4 | 0 | `problem_ready` | `completed` |

In Run 1, `create_math_problem` made a medium linear equation.
In Run 2, `verify_math_answer` marked my answer as correct. Python saved
the result. The agent chose `prepare_next_problem` and made another equation
at the same level. I did not need to ask for the next task.

**Final validation on 20 December 2026**

- All 231 Python tests and 10 JavaScript starter tests passed.
- The proposal and all eight weekly reports passed their checks.
  The full project check with `REQUIRED_WEEK=17` also passed.
- All 29 relative links in this report and the Final Report worked.
- All 35 events in the live trace stayed the same. The SHA-256 checksum matched.
- I found no private files in the pending changes. `git diff --check` passed.

## Important Commits

Week 17 has not started. The final commit and its SHA are pending.

## Current Functionality

AI Math Tutor works in Streamlit and the CLI. It has seven topics and three
levels. Students can read lessons, ask questions and practice. The tutor
accepts mixed numbers and gives up to two hints per task. LangGraph tracks
each step. The LLM selects tools. Python checks the math and uses rules to
change the level and find 12 common mistake patterns.

The [Week 16 evaluation](evaluation-report.md) recorded 192 passing Python
tests before the change and 231 after 39 new cases. All 10 JavaScript
starter tests passed. All 50 offline cases passed across 20 scenarios,
including four guardrail scenarios. I reported 12/12 live scenarios passed.
In 4,200 extra checks, the tutor gave no wrong specific tip. These checks
did not test math accuracy with a second method.

The tutor cannot see how a student solved a task. It marks free-text math
answers as `unverified`. One local profile shares one level across all topics.

## Problems Encountered

The earlier live test L02 had notes but no full log. The other 11 live
checks also lacked full details. I needed a complete trace for the final
report. I also needed to keep my answers and task IDs private.

## Solutions

I saved a separate live trace with 35 events. I checked the steps, tool
calls and changes in state. The log hides answers and task IDs. I checked
that the saved copy matched the original. I kept the earlier results separate.

## What I Learned

I learned how to use a tool result to choose the next step. I also learned
to check a saved result before reporting success. A trace helps me explain
why the agent continued or stopped without showing private answers.

## Next Week

Final submission and the project defense are pending. I still need to
create and push the final commit and submit the fork URL and full SHA.

I still need to practice my 5–7 minute talk with my 10 English slides on
[PDEU-Bench](paper-selection.md). I need to show the live workflow, explain
the guardrails, take the guardrail challenge and defend the project.
