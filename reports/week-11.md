# Semester Week 11 Progress Report

## Completed Work

- Set up a Python 3.12 virtual environment for the AI Math Tutor project.
- Installed the OpenAI SDK, LangGraph, python-dotenv, and pytest.
- Verified the `.gitignore` configuration to protect sensitive files.
- Created a local `.env` file for API configuration.
- Implemented `src/llm_client.py` to connect Python to a real LLM.
- Successfully tested the OpenAI API connection.
- Generated an explanation of fractions using the language model.
- Tested multilingual functionality with an English and a Russian question.
- Committed and pushed the initial LLM integration to GitHub.

## Important Commits

- 2026-11-16 — [`0cb212dec53da62182df87e553b708e723dbcc95`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/0cb212dec53da62182df87e553b708e723dbcc95)
  Update proposed LLM model selection.
- 2026-11-16 — [`3a643a83adc6ece4cc70fb9aff7472376a91eacd`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/3a643a83adc6ece4cc70fb9aff7472376a91eacd)
  Add initial LLM integration for AI Math Tutor.
- 2026-11-16 — [`d83bc5de6a7d198c13b8e44cd1854a6219308194`](https://github.com/indiraermekbayeva-lgtm/css4007-ai-agents-final/commit/d83bc5de6a7d198c13b8e44cd1854a6219308194)
  Complete Week 11 progress report.

Commit `3a643a8` added the Python LLM client and updated the Week 10 report.

## Current Functionality

The AI Math Tutor currently supports:

- Loading API settings from environment variables.
- Initializing an OpenAI API client.
- Sending a mathematics-related question to an LLM.
- Receiving and displaying an AI-generated explanation.
- Responding in the same language as the student's question when instructed.

The current implementation is a basic LLM client. Agent tools, memory, planning, and adaptive learning are not implemented yet.

## Problems Encountered

- Needed to configure a separate Python environment.
- Needed to protect the API key from accidental GitHub uploads.
- The starter repository includes a JavaScript model client, while the planned implementation uses Python.
- The initial program supports only a fixed question rather than interactive student input.

## Solutions

- Created and activated a Python virtual environment.
- Verified that `.env` and `.venv` are excluded by `.gitignore`.
- Created a separate Python LLM client without modifying the original JavaScript model client.
- Tested the API connection with simple mathematics questions.
- Identified interactive input and repository integration as future development tasks.

## What I Learned

- How to create and activate a Python virtual environment.
- How to install and verify Python libraries.
- How to use environment variables to configure an API client.
- How to send requests to a large language model using Python.
- How to control the language of an AI response through instructions.
- The difference between an LLM client and an AI agent.
- How to save project changes using Git and GitHub.

## Next Week

- Implement a mathematical answer-checking tool using Python.
- Develop a tool for generating mathematics exercises.
- Begin implementing student progress tracking.
- Explore LangGraph for agent workflow management.
- Write initial automated tests.
- Investigate integration with the repository's existing structure.
