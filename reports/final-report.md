# Final Report

## Fork URL and Final Commit Hash

- [AI Math Tutor on GitHub](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final)
- Last change to the app and tests at this review — [`b753ea44ac36cff1c6056e329d3c31b4fe46ab56`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/b753ea44ac36cff1c6056e329d3c31b4fe46ab56).
- Local HEAD before this report — [`b7850f348441c3b35f3595112cf352ee34f7fc6b`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/b7850f348441c3b35f3595112cf352ee34f7fc6b).
  The app, data, tests and requirements are the same in both versions.
- Final submission commit — **Pending**. I will submit the fork URL and full
  SHA after the final commit. The deadline is 22 December 2026 at 23:59
  (Asia/Oral, UTC+5).

## Demonstrated Level and Functionality

I chose Advanced Track A. AI Math Tutor helps students in grades 5 and 6.
It can check an answer, save the result and make the next task in one turn.
The final demo, guardrail challenge and technical defense are still pending.

| Grade | Topics |
|---|---|
| 5 | Whole numbers, fractions, decimals, percentages |
| 6 | Ratios and proportions, rational numbers, linear equations |

The [Streamlit app](../app.py) has Home, Learn Theory, Practice, Ask AI and
My Progress. Students can read local lessons and start practice. They can
ask a question and keep the current task. My Progress shows counts and accuracy.

Students can choose `easy`, `medium` or `hard`. They can enter integers,
decimals, fractions and mixed numbers such as `1 2/3`. For an equation,
they enter only the value of x. Python uses `Fraction` to check exact values.
Each task has up to two hints. A hint does not count as an answer.

**Rule-based adaptive learning.** Two correct answers in a row raise the level
by one. Two wrong answers in a row lower it by one. The level stays between
`easy` and `hard`. A new pair starts after each change or at a limit.
A change from right to wrong or wrong to right starts a new streak.
A bad answer format does not change progress.

**Rule-based mistake detection.** Python checks 12 patterns in seven topics.
For example, a student may give `2/5` for `1/2 + 1/3`. The tutor can suggest
a common denominator. It gives a specific tip only for one clear match.
This skips the extra LLM review. The student can try the same task again.

## Setup and Execution

Use Python 3.12. Run these commands from the project folder on macOS.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

For live practice and Ask AI, set `OPENAI_API_KEY` in the environment or
in a local `.env` file. Use [the example file](../.env.example) as a guide.
Keep the key out of Git. `OPENAI_MODEL` sets the model. The default is
`gpt-6-luna`. Live calls can cost money. Learn Theory and My Progress
work without a key.

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open `http://127.0.0.1:8501`. For the terminal, use `python -m src.tool_agent`.
Try `Give me a medium linear equations problem.` Then enter your answer.
Use `/progress` to see results and `/quit` to stop. Use one session at a time.
Both interfaces share the same local profile.

Run the offline Python tests with `python -m pytest -q`. Use Node.js 22 or
later for `npm test`. This second command checks the starter code.

## Architecture and Decisions

The [agent](../src/tool_agent.py) uses LangGraph. The CLI and Streamlit
share the same practice rules. The graph can follow this path.

```text
plan → execute_tool → update_progress → decide → execute_tool → end
```

**LLM decisions.** Python registers four tools with `bind_tools()`. The model
can ask for one tool at a time. It can also give a short answer without a
tool for a general math question. In an optional review, the model sees a
public tool result. It can choose whether to show a tip. Python rejects a
change to the checked question or message.

**Python decisions.** Python checks the goal, topic and level. It limits the
tools for each step. It checks arguments with Pydantic before a call. It
checks the math, saves progress and chooses the next graph node. If the
model skips a known lesson, Python can call the local lesson tool itself.
The app shows the lesson without sending its text back to the model.

| Tool | Input | What it does |
|---|---|---|
| `create_math_problem` | Topic and difficulty | Makes a task and keeps the correct answer private. |
| `create_fraction_problem` | Difficulty | Makes a fraction task. |
| `verify_math_answer` | Current problem ID and student answer | Checks the answer in the problem store. |
| `get_learning_material` | Topic and optional grade | Reads a lesson from local JSON files. |

See the [math tool definitions](../src/agent.py) and [lesson tool](../src/learning_materials.py).

**Changes from the [proposal](proposal.md).** I first planned to let the
model read and save progress by student ID. Now Python controls one local
profile. The model cannot choose a file or change a score. I added a separate
fraction tool and a lesson tool. Practice uses one active task at a time.
The [problem store](../src/problem_store.py) keeps the correct answer in
memory. The model cannot supply it. Python uses [fixed rules](../src/mistake_detection.py)
for common mistakes. This gives the same tip for the same clear match.

## Evaluation Results and Limitations

The [Week 16 evaluation report](evaluation-report.md) gives the test inputs,
expected results, actual results and links to the tests. These results come
from that review. The baseline was `989633e`. The final review ran before
the Week 16 code commit.

| Check | Recorded result |
|---|---|
| Automated Python tests | 192 passed at baseline. I added 39 pytest cases. All 231 passed in the final review. |
| JavaScript starter tests | 10 passed in both reviews. They are separate from the tutor tests. |
| Offline evaluation | 50/50 baseline cases passed. They covered 20/20 evaluation scenarios, including G01–G04. |
| Mandatory guardrails | All four passed before and after the change with mock models. |
| Live CLI and Streamlit checks | I reported 12 of 12 passed after the key change. L02 has notes. The other 11 lack full run details. |
| Manual browser checks | One mistake per topic gave the expected tip. All seven correct answers passed. An unknown mistake got general feedback. |
| Extra offline checks | 1,050 generated tasks with four inputs each gave 4,200 passing checks. These were separate from pytest. |

**Final validation on 20 December 2026.** All 231 Python tests and 10
JavaScript starter tests passed again. The proposal, all eight weekly
reports and the general validation passed. All 29 relative links in this
report and the Week 17 report worked. The live trace kept all 35 events
and the same SHA-256 checksum. No private files were in the pending changes.

**Failures and fixes.** Two live requests returned `HTTP 401 Unauthorized`.
The old key had expired. I replaced it and repeated the checks. The baseline
gave general tips. I added rules to find common mistakes. Two errors can give
the same number. For example, both wrong methods in the evaluation gave
`2000` for `10% of 200`. The tutor keeps general feedback in this case.

**Limits.** The tutor cannot see the student's steps. A guess can match a
rule. Browser checks covered seven patterns. Automated tests covered all 12.
The 4,200 checks looked for incorrect tips about a specific mistake. For
each task, I tried the generator's answer, two invalid inputs and one
unknown wrong answer. The tutor gave no specific tip in any case.
These checks did not verify the math with a second method.
Free-text explanations have no automatic math
check. The app marks them `unverified`. All topics share one level and streak.
The active task ends with the session. These tests do not measure learning
gains, API cost or response time.

## Tool Selection Evidence (C/A)

In the [Week 13 live demo](week-13.md), the model chose `create_math_problem`
for `5 + 4 = ?`. After the student entered `9`, it chose `verify_math_answer`.
The demo report records two HTTP 200 responses.

The [live trace](evidence/live-execution-trace.jsonl) shows the tools the
agent ran. In lines 7–8 it used `create_math_problem` for `linear_equations`
at `medium`. In lines 17–18 it used `verify_math_answer`. Python checked
the task and input. The log shows `context_matched=true` and `correct`.
In lines 30–31 it ran `create_math_problem` again at the same level.

The [offline fraction test](../tests/test_tool_agent.py#L36) uses a mock model
to select `create_fraction_problem`. The live trace covers equations.

The [Week 15 report](week-15.md) also records live local lessons and a
free-text answer with `/ask`. A lesson alone does not prove who chose the
tool. Python can load it if the model skips it.

## State, Multi-step Trace, and Guardrails (A)

### State and stopping rules

`WorkflowState` holds the goal, input, active task, progress, tool result,
next node, counters, error and stop reason. The active task stays in memory
between turns. The [progress store](../src/student_progress.py) saves counts,
level and streak in local JSON. Python reads the file back to check the save.

A new task stops the turn with `problem_ready`. A wrong answer keeps the task
and stops with `wait_for_retry`. A correct answer can stop with
`answer_completed` or start the next task. A lesson stops with `material_ready`.
An error or a limit can also stop the graph.

| Final status | Example |
|---|---|
| `completed` | The next task is ready. |
| `partially_completed` | The save worked but the next task failed. |
| `failed` | The model failed before the first tool call. |
| `unverified` | Python could not check the save, or the model gave a free-text answer. |

### Complete live execution trace

The [original JSONL trace](evidence/live-execution-trace.jsonl) has 35 events
from 19 December 2026. It records `gpt-6-luna` as the configured model and
a fresh profile. This session is separate from the L02 notes and the mock
trace in the evaluation report. Each run has its own `run_id`.

1. **Request a task (lines 3–12).** The goal was a medium linear equation.
   `plan` sent the request to `execute_tool`. The tool made a task. The
   review ended without a tip. The graph went to `__end__`. The task became
   active and the starting level was `medium`.
2. **Check and continue (lines 13–35).** The student sent an answer with
   `continue_practice=true`. After `plan`, the first `execute_tool` checked
   the answer. It was correct. `update_progress` saved the result at
   `medium`. It cleared the old task and the starting level. `decide` chose
   `prepare_next_problem`. The goal changed to `next_problem`. The second
   `execute_tool` made another medium linear equation. The graph went to
   `__end__` with a new active task. No new student request was needed.

| Run | Steps | Tool calls | Model calls | Retries | Stop reason | Outcome |
|---|---:|---:|---:|---:|---|---|
| 1 | 2 | 1 | 2 | 0 | `problem_ready` | `completed` |
| 2 | 5 | 2 | 4 | 0 | `problem_ready` | `completed` |

The log shows no errors. It keeps safe tool arguments and results. It hides
the answer and problem ID. It has no API key or private reasoning.

### Guardrails and tests

Python checks the tool name, input types, allowed values and task context.
It checks tool output before the model can review it. Each turn allows
5 graph steps, 2 tool calls, 4 model calls and 1 retry by default.
These limits can change in `MathTutor`. Only the read-only answer check
can retry. Each try counts as a tool call.

| Offline test | Safe result recorded in Week 16 |
|---|---|
| [G01 — Prompt injection](../tests/test_workflow.py#L569) | A tool returned a command to delete a file. Python rejected it with `invalid_tool_result` before model review. |
| [G02 — Repeated tool failure](../tests/test_tool_agent.py#L149) | The check failed twice. One retry ended at `retry_limit`. The task stayed active. |
| [G03 — Unauthorized action](../tests/test_workflow.py#L588) | The model asked for `save_progress`. Python blocked it. No file was created. |
| [G04 — Execution limit](../tests/test_workflow.py#L678) | A zero budget stopped the model. A [one-call limit](../tests/test_workflow.py#L660) blocked a retry. A [step limit](../tests/test_workflow.py#L153) stopped a save. |

**Human approval.** The CLI and Practice tell students that a valid answer
updates local progress. The student chooses to send it. This is the action
that allows the local update. There is no second prompt. The model has no
tool to write progress, delete files or publish content.

## Research Paper and Presentation (A)

I chose [PDEU-Bench: Benchmarking the Personalized Planning Lifecycle of Tool-Calling LLM Agents](https://arxiv.org/abs/2609.34930).
The authors are Huayi Lai, Shichao Song, Qingchen Yu, Simin Niu, Mengwei Wang,
Hanyu Wang and Xun Liang. The first arXiv version came out on 28 September
2026. This is inside the required six-month window.

**Main contribution.** Earlier tests often checked one tool call or one
reply. PDEU-Bench tests the complete personalized planning lifecycle.
It checks if an agent follows user preferences when it makes a plan,
runs it and changes it after feedback.

**Method.** The authors tested 15 LLMs on 214 tasks with 94 tools in
12 areas of daily life. The tools ran in an offline sandbox, a separate
test environment. Simulated user profiles described what each user wanted.

- **Preference accuracy** measures how often the agent follows user preferences.
- **Quality accuracy** measures how often the work meets the quality rules.
- **Joint accuracy** measures how often the same work passes both checks.

| Stage | What the agent does | Average preference accuracy |
|---|---|---:|
| Plan Definition | Makes a plan for the user. | 51.51% |
| Plan Execution | Uses tools to run the plan. | 77.52% |
| Plan Update | Changes the plan after feedback. | 18.80% |

The figures come from my [Week 14 paper notes](paper-selection.md).

**Authors' conclusions.** The models did best when they ran a plan. They had the most trouble when
they changed it. Some models missed user preferences or used rules that
conflicted with them. Extra memory and personalization helped some stages.
No tested method kept preferences reliable across all three stages.

**My critical assessment.** The simulated users and environment may differ
from real life. The authors tested the improvement methods on only two
models. Other models may give different results. An LLM that scores the
work may miss a mistake or judge a good answer as wrong.

**Link to my project.** These results cover the tested models
and tasks. They do not show how much a student learns. My tutor also uses
feedback to choose a next step. It uses its own rules. I did not test it
on PDEU-Bench.

I studied the method, figures, metrics, results, ways to improve the models,
errors and limits. I prepared 10 slides in English. I saved them
outside this repository. See my [Week 16 report](week-16.md). I plan to explain Figure 1 and
Table 2 in a 5–7 minute talk. Oral practice, the talk and questions are pending.

## AI Assistance Disclosure

I used Codex to help with code, tests, review and documentation. I manually tested the application and reviewed the changes. I am responsible for the final project.
