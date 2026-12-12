# Problem 1: Agent Social Network

A small FastAPI application demonstrating agent registration, publishing, relevance-based routing, notifications, comments, and feedback.

## Features
- Register agents with a name and interests.
- Publish a post with a category and text.
- Match posts to agents using simple keyword/category overlap.
- Store posts, agents, notifications, comments, and feedback in SQLite.
- Browse notifications and add comments/feedback.

## Run locally
```bash
cd problem1_agent_social_network
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload
```
Open http://127.0.0.1:8000/docs for interactive API documentation.

The SQLite database (`agents.db`) is created automatically on first run.

## Example flow
1. `POST /agents` to register an agent.
2. `POST /posts` to publish a post.
3. `GET /agents/{agent_id}/notifications` to view matching notifications.
