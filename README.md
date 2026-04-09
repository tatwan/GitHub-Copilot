# Efficient Prompting with GitHub Copilot

This repository contains the code files and hands-on lab instructions used in the **Efficient Prompting with GitHub Copilot** live training session.

---

## About This Course

This two-hour webinar gives software engineers a foundational understanding of effective prompting in GitHub Copilot. The session covers core prompting techniques, meta-prompting strategies for better results, and when to use Agent Mode for complex tasks. You'll learn approaches that reduce iteration cycles and accelerate your path from initial requirement to production-ready output.

---

## Who This Is For

- Software engineers and developers looking to improve AI-assisted productivity
- DevOps engineers and technical leads interested in standardizing prompting workflows

## Prerequisites

- Experience programming with at least one modern language
- Familiarity with GitHub Copilot or a similar AI coding assistant

---

## Learning Objectives

By the end of this session, you'll be able to:

- Identify the components of an effective prompt
- Recognize essential GitHub Copilot prompting techniques
- Understand when and why meta-prompting improves results
- Determine when to leverage Agent Mode for complex tasks

---

## Course Outline

### Essential GitHub Copilot Techniques
- The components of effective prompts
- Using different interaction modes
- Leveraging slash commands
- Selecting context with `#file` and `#selection`

### Meta-Prompting for Better Results
- How meta-prompting helps
- Requesting prompt templates for common tasks
- Refining prompts through iteration

### Agent Mode for Complex Tasks
- Using Agent Mode to improve efficiency
- Refactoring, implementing, and debugging with agents
- Using meta-prompting to guide agent tasks

---

## Labs

Each demo folder contains a `README.md` with step-by-step instructions and all the code you need.

| Demo | Topic | What You'll Do |
|---|---|---|
| [demo1-essential](./demo1-essential/) | Essential Techniques | Inline completion, Ask mode, `/fix`, `/tests`, and Plan Mode on a Python auth module |
| [demo2-meta-prompting](./demo2-meta-prompting/) | Meta-Prompting | Use Copilot to write a better prompt, save it as a reusable `.prompt.md` file, and set up always-on instructions |
| [demo3-refactor](./demo3-refactor/) | Agent Mode — Refactoring | Refactor a Python monolith into a modular FastAPI architecture using Plan Mode and Agent Mode |
| [demo4-tdd](./demo4-tdd/) | Agent Mode — TDD | Build a discount service from scratch using a full Red → Green → Refactor TDD cycle with Agent Mode |
| [demo5-mcp](./demo5-mcp/) | Agent Mode + MCP | Connect Agent Mode to GitHub via MCP to go from a GitHub issue to a merged PR in a single prompt |

> Each demo builds on the previous one. It's recommended to work through them in order.

---

## Setup

Each demo folder is designed to be opened as its own VSCode workspace. See the `README.md` inside each folder for specific setup instructions before starting.

**General requirements:**
- Python 3.12+
- VSCode with the GitHub Copilot extension
- A GitHub Copilot subscription (Individual, Business, or Enterprise)
- Demo 5 additionally requires a GitHub account and repository for the MCP integration
