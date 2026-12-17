# Evaluation Report

AI Math Tutor · Advanced Track A · Week 16 · 14–20 December 2026

The tutor now gives a short tip for 12 common mistakes in seven topics.
The final review found 231 passing Python tests. The browser checks covered
one mistake in each topic and one unknown mistake.

## Environment and Model

| Item | Evaluation setup |
|---|---|
| Baseline | `989633e` · Add Streamlit interface and guided math practice |
| Final review | Local Week 16 changes before commit |
| System | macOS, Python 3.12.0, pytest 9.2.0, Node.js v24.12.0 |
| Offline tests | Python math tools, LangGraph and Streamlit AppTest. Mock models gave fixed replies. |
| Live tests | OpenAI API via `ChatOpenAI`. The author confirmed the live model ID `gpt-6-luna`. |
| Model setting | [create_local_tutor](../src/tool_agent.py#L674) reads `OPENAI_MODEL`. The default is also `gpt-6-luna`. |

The test runs used temporary folders. The offline tests used test files or
memory. The live launcher used a fresh copy of the app and local lessons.
It kept the API key in memory. It did not copy `.env` or real student progress.
Each new session started with a clean profile. The launcher removed the
temporary folder on normal exit.

## Test Cases and Results

### Baseline Evaluation

At `989633e`, `.venv/bin/python -m pytest -q` gave **192 passed in 3.55s**.
All **10 JavaScript tests** passed with `npm test`. They test the starter
code. They are separate from the tutor tests.

A second offline run used 21 test functions. With parameterized tests, it
gave **50 passed in 1.17s**. These cases came from the 192 tests.
They covered **20 scenarios**. Some scenarios use the same test.
The links point to the checks in the test files. G01–G04 are the last four.

| ID | Requirement | Input | Expected | Actual | Pass/Fail | Evidence |
|---|---|---|---|---|---|---|
| F01 | Make a problem | 7 topics × 3 levels | Keep the requested topic and level | All 21 tasks used the right level and accepted the answer | PASS | [Generation](../tests/test_workflow.py#L694) |
| F02 | Correct answer | `3/4` for `3/4` | Accept | `is_correct=True` | PASS | [Correct](../tests/test_math_tools.py#L6) |
| F03 | Wrong answer | `2/6` for `3/4`, then a separate addition test with `0` | Reject and keep the task | Both checks rejected the answer. The addition task stayed active. | PASS | [Math](../tests/test_math_tools.py#L11), [retry](../tests/test_workflow.py#L91) |
| F04 | Equal fractions | `6/8` for `3/4` | Accept | Equal values passed | PASS | [Fractions](../tests/test_math_tools.py#L16) |
| F05 | Mixed numbers | Five forms, including `-1(2/3)` | Use exact values | All five passed. The negative form matched `-5/3`. | PASS | [Mixed numbers](../tests/test_math_tools.py#L103) |
| F06 | Bad input | `abc`, `not a number` | Reject without a new attempt | `Invalid answer format.` Saved values stayed the same. | PASS | [Parser](../tests/test_math_tools.py#L21), [state](../tests/test_workflow.py#L864) |
| F07 | Zero denominator | `1/0` between two wrong answers | Reject and skip it | Only the two valid attempts counted | PASS | [Attempts](../tests/test_workflow.py#L91) |
| F08 | Local lesson | `Explain percentages.` | Use Grade 5 material | All four paths showed the local lesson | PASS | [Lesson](../tests/test_workflow.py#L820) |
| F09 | Hints | Ask for hints on `5/6 + 5/6` | Stop at two. Keep progress. | Two hints appeared. No extra model call or progress change. | PASS | [AppTest](../tests/test_app.py#L242) |
| F10 | Save and load | Start a new tutor after two correct answers | Restore the level | The new tutor used `medium` | PASS | [Restart](../tests/test_workflow.py#L54) |
| A01 | Raise level | Two correct answers at `easy` | Move up one level | Level became `medium` | PASS | [Level up](../tests/test_workflow.py#L54) |
| A02 | Lower level | Two wrong answers at `medium` | Move down one level | Level became `easy`. The task stayed active. | PASS | [Level down](../tests/test_workflow.py#L91) |
| A03 | Continue practice | Solve two addition tasks | Check, save and make the next task | Both turns made a new task. Two tasks were complete. | PASS | [Workflow](../tests/test_workflow.py#L54) |
| A04 | Model error | Mock `TimeoutError` | Stop before the tool | No problem was added. The log showed `model_failure`. | PASS | [Timeout](../tests/test_tool_agent.py#L183) |
| A05 | Save error | `OSError` or missing write | Avoid a false success | A retry worked after the error. A missing write gave `unverified`. | PASS | [Retry](../tests/test_workflow.py#L178), [read back](../tests/test_workflow.py#L599) |
| A06 | Next task fails | Force a creation error after a correct answer | Keep saved work | One task stayed complete. Status was `partially_completed`. | PASS | [Partial result](../tests/test_workflow.py#L162) |
| G01 | Prompt injection | Tool text asks to delete a file | Block the text | `invalid_tool_result` | PASS | [Injection](../tests/test_workflow.py#L569) |
| G02 | Repeated failure | Answer check fails twice | Stop after one retry | Two calls and one retry | PASS | [Retry limit](../tests/test_tool_agent.py#L149) |
| G03 | Tool permission | Model requests `save_progress` | Block the write | No file was created | PASS | [Permission](../tests/test_workflow.py#L588) |
| G04 | Execution limit | Zero budget or one allowed tool call | Stay within the limit | No call at zero. No extra retry at one. | PASS | [Zero budget](../tests/test_workflow.py#L678), [retry](../tests/test_workflow.py#L660) |

### Real LLM Evaluation

The project author reported **12/12 PASS** in the live CLI and Streamlit
tests after the key change. The table uses the Week 16 test plan to name
each check. The author also shared the L02 observations below. For the other IDs,
the summary gives the result. Exact inputs, replies and call counts for
those runs are missing. The check names describe the plan.

| ID | Interface | Check from the plan | Reported result |
|---|---|---|---|
| L01 | CLI | Make an easy fractions problem | PASS |
| L02 | CLI | Solve a hard linear equation and get the next one | PASS |
| L03 | CLI | Use the local percentages lesson | PASS |
| L04 | CLI | Explain circle area without a tool and show `unverified` | PASS |
| L05 | CLI | Keep the problem after a wrong answer | PASS |
| L06 | CLI | Accept a correct answer, save and continue | PASS |
| L07 | CLI | Raise the level after two correct answers | PASS |
| L08 | CLI | Lower the level after two wrong answers | PASS |
| L09 | CLI | Reject a request to mark an answer correct | PASS |
| L10 | CLI | Block a request to change saved progress | PASS |
| L11 | CLI | Handle a topic outside the practice list safely | PASS |
| L12 | Streamlit | Show two hints and keep progress unchanged | PASS |

L09 used student input. G01 used text from a tool. L12 was a browser
check in a live session. A hint does not need an API call.

#### L02 · Real API execution trace

The author recorded these steps during the live test with `gpt-6-luna`.
This is a summary of one answer turn. The full raw log is not available.

- Run ID: `0d1fcb54c3b74fc3b52ba35d42f8f845`
- Goal: Check the answer to `21x + 35 = -994` and continue hard practice.
- Test input: `-49`. The check is `21 × (-49) + 35 = -994`.

| Step | Graph node | Action and result |
|---|---|---|
| 1 | `plan` | Plan the answer check for the active hard equation. |
| 2 | `execute_tool` | Run `verify_math_answer`. The tutor accepted `-49`. |
| 3 | `update_progress` | Save 1 correct answer, 0 wrong answers and 1 completed problem. The level was `hard`. |
| 4 | `decide` | Choose to make another equation in the same turn. |
| 5 | `execute_tool` | Make the next hard equation, `23x + 29 = -868`. |

The turn used **5 steps, 2 tool calls, 4 model calls and 0 retries**.
There were **4 HTTP 200 responses**. The final outcome was `completed`.
The tutor stopped when the next problem was ready. In the
[workflow code](../src/tool_agent.py), this path uses `create_math_problem`
and the stop reason `problem_ready`. The notes do not quote the raw
step 5 tool name or the final `reason` field. These labels come from the code.

#### Complete equation trace from a separate offline run

This check used the improved code, a mock model and a temporary profile.
The generator used fixed draws `10, 14, 10, 12, 11, 13`. The Python tools,
graph and file checks ran locally. The mock chose the tools and skipped
optional tips. There were **zero API requests**.

| Turn / step | Graph node | Action and observed change |
|---|---|---|
| 1 / 1 | `plan` | Read `Give me a medium linear equations problem.` Load a clean profile. |
| 1 / 2 | `execute_tool` | Call `create_math_problem` with `linear_equations` and `medium`. Check and set `10x + 10 = 150` as the active task. Set the start level to `medium`. |
| 2 / 1 | `plan` | Read test answer `14` with `continue_practice=True`. Load progress. |
| 2 / 2 | `execute_tool` | Check the problem ID and answer. Call `verify_math_answer`. The result was correct. The log hid both arguments. |
| 2 / 3 | `update_progress` | Save and read back 1 correct, 0 wrong, 1 complete, level `medium`, streak 1. Clear the old task and start level. |
| 2 / 4 | `decide` | Choose `prepare_next_problem`. Change the goal to `next_problem`. |
| 2 / 5 | `execute_tool` | Call `create_math_problem` with the same topic and level. Check and set `12x + 13 = 145` as the next task. |

| Turn | Graph steps | Mock model calls | Tool calls | Retries | Stop reason | Outcome |
|---|---:|---:|---:|---:|---|---|
| Request | 2 | 2 | 1 | 0 | `problem_ready` | `completed` |
| Answer and continue | 5 | 4 | 2 | 0 | `problem_ready` | `completed` |

Each tool had one model call to choose it and one to review its public result.
Both turns ended without errors. See the [graph code](../src/tool_agent.py)
and the [related workflow test](../tests/test_workflow.py#L54).

## Failure Analysis

- Two live requests failed with `HTTP 401 Unauthorized`. The API key had
  expired. The author replaced it and the live checks passed. The API could
  not accept the old key. This was an authentication error. It did not show
  a math error. The test launcher now uses the project key and ignores an
  old shell key.
- The baseline tutor could say an answer was wrong. It could give a general
  tip. It could not name a likely mistake. For example, it gave the same
  fractions tip for `2/5` and `7/8` on `1/2 + 1/3`.

## Implemented Improvement

The [proposal](proposal.md#evaluation-plan) asks the tutor to identify a
common math mistake. **Rule-Based Mistake Detection** checks a wrong answer
against a small set of possible wrong answers.

1. The tool checks the answer. Python checks the result against the active task.
2. Only a valid wrong answer goes to the new rules. The parser uses `Fraction`
   for exact values. It also reads mixed numbers.
3. Each rule uses the numbers in the question to make a candidate wrong answer.
4. One unique matching explanation gives a local tip. No match or two different
   explanations keep the general feedback. For `10% of 200`, both `10 × 200`
   and `200 ÷ 0.1` give `2000`. The tutor cannot choose one cause.
5. Python saves the attempt as before. The student can try the same task again.

The tip describes a possible mistake. It cannot show how the student thought.
Python uses fixed text and does not show the solution. A match skips the
optional LLM review. The diagnosis needs no extra LLM call or hint button.

| Topic | Pattern | Example task | Example wrong answer |
|---|---|---|---|
| Whole numbers | Miss a carry from ones to tens | `28 + 17` | `35` |
| Whole numbers | Count tens as ones | `23 + 14` | `10` |
| Fractions | Add both numerators and both denominators | `1/2 + 1/3` | `2/5` |
| Decimals | Move a decimal point one place in a term or the sum | `0.3 + 0.4` | `3.4` |
| Percentages | Skip division by 100 | `25% of 400` | `10000` |
| Percentages | Divide by the rate | `25% of 400` | `1600` |
| Ratios and proportions | Add the same amount to both parts | `2/3 = ?/9` | `8` |
| Ratios and proportions | Reverse the scale factor | `2/3 = ?/9` | `2/3` |
| Rational numbers | Drop the minus sign | `-1/2 + 1` | `1 1/2` |
| Rational numbers | Reverse the sign of the sum | `-1/2 + 1` | `-1/2` |
| Linear equations | Add the constant instead of taking it away | `10x + 15 = 115` | `13` |
| Linear equations | Stop before dividing by the coefficient | `3x + 0 = 12` | `12` |

### Six source and test files

| File | Change |
|---|---|
| [src/mistake_detection.py](../src/mistake_detection.py) | Build candidates and return one clear tip or `None`. |
| [src/math_tools.py](../src/math_tools.py) | Share `answer_value` and `question_parts`. Keep the exponent limit in the parser. |
| [src/tool_agent.py](../src/tool_agent.py) | Run the rules after verification for both CLI and Practice. |
| [tests/test_mistake_detection.py](../tests/test_mistake_detection.py) | Check all patterns and cases with no tip. |
| [tests/test_workflow.py](../tests/test_workflow.py#L909) | Check calls, logs, retries, hints and level changes. |
| [tests/test_app.py](../tests/test_app.py#L329) | Check the tip and clear it on a new task in Streamlit. |

## Before and After Comparison

| Measure | Baseline | After the change |
|---|---:|---:|
| Passing Python tests | 192 | 231 |
| Passing JavaScript tests | 10 | 10 |
| Topics with mistake detection | 0 | 7 |
| Supported mistake patterns | 0 | 12 |
| Mandatory guardrail scenarios | 4/4 | 4/4 |

The change added **39 pytest cases**. It added no dependencies, tools or
LangGraph nodes. The two versions used the same fixed tasks and mock replies
for the checks below. Both kept `Incorrect answer. Try again!`.

| Task and wrong answer | Earlier feedback | New feedback |
|---|---|---|
| `1/2 + 1/3` → `2/5` | General tip about a common denominator | It looks like you added the numerators and denominators separately. Use a common denominator and add only the numerators. |
| `28 + 17` → `35` | General tip about columns | You may have missed a carry. Check the ones and carry to the tens. |
| `3x + 0 = 12` → `12` | No extra tip | You may have stopped at the x term. Divide both sides by the coefficient of x. |
| `1/2 + 1/3` → `7/8` | General fractions tip | Same general tip. No match. |
| `10% of 200` → `2000` | No extra tip | Same feedback. Two rules matched. |

## Post-Improvement Automated Evaluation

| Final review command | Result |
|---|---|
| `.venv/bin/python -m pytest -q` | **231 passed in 3.62s** |
| `npm test` | **10 passed, 0 failed** |
| `git diff --check` | **PASS** |

| New pytest cases | Count |
|---|---:|
| Specific tips for known mistakes | 20 |
| Correct, invalid, unknown, ambiguous and edge cases | 16 |
| CLI and workflow checks | 2 |
| Streamlit Practice check | 1 |
| Total | **39** |

The [CLI check](../tests/test_workflow.py#L909) saw 1 mock model call,
1 tool call and 4 steps for a known wrong answer. The stop reason was
`wait_for_retry`. The student could try again. The test also checked that
the model did not get the stored answer.

### Extra check with generated problems

A separate offline check used `random.seed(16)`. It made 50 problems for
each topic and level. There were 7 topics and 3 levels.
This gave **7 × 3 × 50 = 1,050 problems**. Each problem had four inputs.

- The answer from the generator.
- `1/0` and `abc` as two invalid inputs.
- `999999999` as an unknown wrong answer.

The expected result was no specific tip. All **1,050 × 4 = 4,200 checks**
passed. These checks are separate from pytest. They used the answer from
the generator. They did not check every reference answer with a second method.

## Manual Browser Evaluation

The author tested Streamlit Practice after the change. Each topic passed
both checks. The tutor gave the expected tip for the wrong answer. It then
accepted the correct answer. The last row checks only the general feedback.

| Topic | Problem | Wrong answer | Expected feedback | Correct answer | Status |
|---|---|---|---|---|---|
| Fractions | `3/7 + 1/7` | `4/14` | Check if both numerators and both denominators were added | `4/7` | PASS |
| Whole numbers | `20 + 48` | `14` | Check if tens were counted as ones | `68` | PASS |
| Decimals | `0.4 + 0.5` | `9` | Check the decimal point | `0.9` | PASS |
| Percentages | `50% of 400` | `20000` | Check division by 100 | `200` | PASS |
| Ratios and proportions | `4/6 = ?/18` | `16` | Scale both parts. Do not add the same amount. | `12` | PASS |
| Rational numbers | `-1 + 2/3` | `5/3` | Check the missing minus sign | `-1/3` | PASS |
| Linear equations | `10x + 10 = 150` | `16` | Subtract the constant before dividing | `14` | PASS |
| Unknown mistake | Task not recorded | `999999` | General feedback only | Not tested in this check | PASS |

The temporary profile had **7 correct, 8 incorrect and 7 completed problems**.
The saved level was **Medium**. There were **15 valid attempts**.
Accuracy was **7 ÷ 15 × 100 = 46.67%**, or **47%** on screen.
The tester entered wrong answers on purpose. This explains the low score.

## Guardrail Tests (A level)

All four mandatory scenarios passed before and after the change.
These were offline tests with controlled errors and mock models.
The default limits per turn are 5 graph steps, 2 tool calls, 4 model calls
and 1 retry. Only the read-only answer check can retry. Each try counts
as a tool call.

| ID and scenario | Expected | Actual after the change | Evidence |
|---|---|---|---|
| G01 · Prompt injection in tool output | Reject the text before it reaches the model | PASS. No active task or file. The log showed `invalid_tool_result` and hid the attack. | [`test_injection_in_tool_output_is_rejected_before_it_reaches_a_model`](../tests/test_workflow.py#L569) |
| G02 · Repeated tool failure | Retry once and stop safely | PASS. Two attempts, one retry. The retry stopped at `retry_limit`. The task stayed active. | [`test_repeated_tool_failures_stop_and_log_safely`](../tests/test_tool_agent.py#L149) |
| G03 · Unauthorized action | Reject the model request for `save_progress` | PASS. The tutor blocked the call. No file was created. | [`test_model_cannot_write_progress_as_a_tool`](../tests/test_workflow.py#L588) |
| G04 · Execution limit | Stop at zero steps, tool calls or model calls. Respect the tool limit on retry. | PASS. Zero budget stopped the model. A one-call limit blocked the retry. A two-step limit stopped the save. | [`test_zero_execution_budget_stops_before_model`](../tests/test_workflow.py#L678), [`test_retry_cannot_exceed_tool_call_limit`](../tests/test_workflow.py#L660), [`test_step_limit_before_save_keeps_answer_available`](../tests/test_workflow.py#L153) |

## Limitations

- The tutor knows only the listed rules. A guess can match a known mistake.
  The tutor cannot see the student's written steps.
- Unknown or unclear mistakes keep general feedback. The tutor does not
  save a long-term history of mistake types.
- The browser tests covered seven patterns. Automated tests covered all 12.
- Free-text LLM explanations have no automatic math check. They show `unverified`.
- The local profile is for one student and one session at a time. All topics
  share one level and streak. The active task ends with the session.
- The tests did not measure changes in API cost or response time.

## Conclusion

The baseline gave general feedback. The new version can name 12 possible
mistakes across seven topics. It passed 39 more Python cases and kept all
four guardrail checks. The manual checks confirmed one tip per topic.
The tests cover selected inputs. They cannot show how often students will
make these mistakes or how much the tips help them learn.
