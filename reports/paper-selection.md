# Research Paper Selection — Semester Week 14 (A level)

## Title

PDEU-Bench: Benchmarking the Personalized Planning Lifecycle of Tool-Calling LLM Agents

## Authors

Huayi Lai, Shichao Song, Qingchen Yu, Simin Niu, Mengwei Wang, Hanyu Wang, and Xun Liang.

## Original Public Release Date

September 28, 2026 (arXiv v1).

## Paper Link

[PDEU-Bench on arXiv](https://arxiv.org/abs/2609.34930)

## Relevance and Technical Contribution

The authors made a benchmark for LLM agents that use tools. It checks three stages. The agent makes a plan, uses tools, and changes the plan after feedback. The benchmark has 214 tasks, 94 tools, and 12 domains. The authors tested 15 LLMs.

My AI Math Tutor also uses a tool result to choose the next step. Python checks the answer, saves the student's progress, and sets the level for the next problem. This is a small example of using feedback in a workflow. PDEU-Bench is the paper I will present. My tutor uses its own rules and tests.

## Figure, Algorithm, or Experiment to Explain

- [Figure 1 (page 1)](https://arxiv.org/pdf/2609.34930#page=1) shows the difference between a single tool call and a plan that changes after feedback.
- [Table 2 (page 5)](https://arxiv.org/pdf/2609.34930#page=5) compares the models on easy and hard tasks. I will use it to explain how the authors compare the three stages.

The [Main Result section (page 6)](https://arxiv.org/pdf/2609.34930#page=6) gives the overall average preference accuracy for each stage. It is 51.51% for Plan Definition, 77.52% for Plan Execution, and 18.80% for Plan Update. The models followed user preferences best when they ran the plan. They had the most trouble when they had to change it.
