# Semester Week 14 Progress Report

## Completed Work

- I built a LangGraph workflow with typed execution state. It stores the goal, the active problem, the tool result, and the step and call counts.
- I added rules to choose the next action and change the difficulty.
- I added a local JSON file for student progress.
- I added `/progress`, `/ask`, and structured JSON logs.
- I fixed text extraction for the OpenAI Responses API.
- All 76 Python tests passed offline. I also ran a successful demo with the real OpenAI API after the fix.
- I chose PDEU-Bench for my research paper presentation.
- I used Codex to help write and check the code, tests, and report.

## Important Commits

- 2026-12-01 — [`f671d8f6d1a2c9564ab6ac6c9188bb97cd3ec5cd`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/f671d8f6d1a2c9564ab6ac6c9188bb97cd3ec5cd)
  Complete Week 14 agent workflow and research paper selection.

## Current Functionality

The LLM picks a tool. Python checks the tool name and arguments before the tool runs. Python checks the student's answer and saves the result. After a correct answer, the tutor makes a new problem on the same topic in the same turn. After a wrong answer, the student can try the same problem again. The tutor can send a public tool result to the LLM so it can choose whether to show a short tip.

Whole-number problems have three levels: `easy`, `medium`, and `hard`. Two correct answers in a row raise the level. Two wrong answers in a row lower it. The new level applies to the next whole-number problem.

The `/progress` command shows the saved answer counts, completed problems, and current difficulty. It reads the local file without an LLM call. A student can ask a math question at the start of a session or use `/ask` during practice.

### Real OpenAI Demos

In the first demo, the tutor showed `8 + 9 = ?` and then `9 + 8 = ?`. I entered `17` for each problem. Both answers were correct. Each answer took five workflow steps and two tool calls. The level moved from `easy` to `medium`, and the next problem was `30 + 17 = ?`. All five API requests in that demo returned `HTTP 200 OK`.

The `/quit` command worked. The saved JSON showed two correct answers, zero incorrect answers, two completed problems, `medium` difficulty, and a streak of zero.

After the fix, I asked "What is a fraction?" without using /ask. The tutor gave a correct explanation. It then created the problem 10 + 14 = ?. I entered 24, and the tutor marked it correct and created the next problem. I also checked /progress and /ask. All eight API requests were successful. The saved progress showed three correct answers and medium difficulty.

## Problems Encountered

The tutor needed to save progress after each turn. It also needed to choose its next action from the check result.

A question at the start of the session got `HTTP 200 OK` but the tutor did not show the explanation. The Responses API gave LangChain a list of blocks. The JSON check expected text. Chat Completions gave LangChain a text string for `/ask`.

## Solutions

- LangGraph uses the check result to choose a retry or a new problem. It stops when a result is ready, it needs student input, an error occurs, or a limit is reached.
- Each turn has a limit of 5 steps, 2 tool calls, and 4 model calls by default.
- Python saves progress in `.private/student_progress.json`. The file stores counts, the level, and the current streak. It does not store names or answers.
- Python controls which of the three tools can run at each step. The JSON logs show steps, decisions, safe tool arguments, tool results, and stop reasons. They do not show private answers or API keys.
- The tutor now reads `response.text` before it checks the JSON. This works for text from both API formats. Offline tests cover both formats.
- I updated `.env.example` to show `OPENAI_API_KEY` and `OPENAI_MODEL`.

## What I Learned

I learned to use typed state to pass a tool result to the next step. I also learned that two API endpoints can return text in different forms, even when both requests work.

## Next Week

I plan to test more failure cases and prepare the paper presentation.

### Research Paper

I selected PDEU-Bench. It studies how LLM agents make, run, and change plans. My tutor uses tool feedback to choose the next practice problem. The paper is a separate study. I will explain Figure 1 and Table 2. [Paper selection](paper-selection.md)
