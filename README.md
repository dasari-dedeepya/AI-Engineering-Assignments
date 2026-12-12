# AI Engineering Assignments

This repository contains two independent Python projects.

## Projects
1. **Problem 1 – Agent Social Network**: FastAPI + SQLite application for registering agents, publishing posts, matching posts to relevant agents, sending in-app notifications, commenting, and submitting feedback.
2. **Problem 2 – Linux Hardware Assistant**: Read-only Python command-line assistant that collects basic Linux hardware/system information using an allow-list of standard commands.

## Requirements
- Python 3.10+
- See each project's `requirements.txt`.

## Important notes
- Problem 1 is a deterministic keyword/category-matching baseline. It does not call an external LLM.
- Problem 2 is designed for Linux. It will not provide genuine hardware information when run on Windows because it uses Linux utilities such as `lscpu`, `free`, `lsblk`, and `lspci`.
- These are starter implementations. Review and test them in your target environment before production use.
