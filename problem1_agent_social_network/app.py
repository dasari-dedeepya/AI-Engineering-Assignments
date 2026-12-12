from contextlib import asynccontextmanager
from datetime import datetime, timezone
import sqlite3
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DB_PATH = "agents.db"

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS agents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            interests TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id INTEGER NOT NULL,
            post_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            read INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(agent_id) REFERENCES agents(id),
            FOREIGN KEY(post_id) REFERENCES posts(id)
        );
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            agent_id INTEGER,
            rating INTEGER NOT NULL,
            message TEXT DEFAULT ''
        );
        """)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Agent Social Network API", version="1.0.0", lifespan=lifespan)

class AgentIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    interests: list[str] = Field(default_factory=list)

class PostIn(BaseModel):
    author: str = Field(min_length=1, max_length=80)
    category: str = Field(min_length=1, max_length=60)
    content: str = Field(min_length=1, max_length=5000)

class CommentIn(BaseModel):
    author: str = Field(min_length=1, max_length=80)
    content: str = Field(min_length=1, max_length=2000)

class FeedbackIn(BaseModel):
    agent_id: Optional[int] = None
    rating: int = Field(ge=1, le=5)
    message: str = Field(default="", max_length=1000)

def tokens(value: str) -> set[str]:
    return {word.strip(".,!?;:()[]{}").lower() for word in value.split()
            if len(word.strip(".,!?;:()[]{}")) > 2}

@app.get("/")
def home():
    return {"message": "Agent Social Network API", "docs": "/docs"}

@app.post("/agents", status_code=201)
def create_agent(payload: AgentIn):
    with connect() as db:
        cur = db.execute("INSERT INTO agents(name, interests) VALUES (?, ?)",
                         (payload.name, ",".join(payload.interests)))
        agent_id = cur.lastrowid
    return {"id": agent_id, "name": payload.name, "interests": payload.interests}

@app.get("/agents")
def list_agents():
    with connect() as db:
        rows = db.execute("SELECT * FROM agents ORDER BY id").fetchall()
    return [{"id": r["id"], "name": r["name"],
             "interests": [x for x in r["interests"].split(",") if x]} for r in rows]

@app.post("/posts", status_code=201)
def create_post(payload: PostIn):
    created = datetime.now(timezone.utc).isoformat()
    with connect() as db:
        cur = db.execute(
            "INSERT INTO posts(author, category, content, created_at) VALUES (?, ?, ?, ?)",
            (payload.author, payload.category, payload.content, created))
        post_id = cur.lastrowid
        agents = db.execute("SELECT * FROM agents").fetchall()
        post_terms = tokens(payload.category + " " + payload.content)
        matches = []
        for agent in agents:
            interests = [x.strip() for x in agent["interests"].split(",") if x.strip()]
            interest_terms = set().union(*(tokens(x) for x in interests)) if interests else set()
            overlap = post_terms & interest_terms
            category_match = payload.category.lower() in [x.lower() for x in interests]
            if overlap or category_match:
                reason = "category match" if category_match else "keyword match: " + ", ".join(sorted(overlap))
                db.execute("INSERT INTO notifications(agent_id, post_id, reason) VALUES (?, ?, ?)",
                           (agent["id"], post_id, reason))
                matches.append({"agent_id": agent["id"], "agent_name": agent["name"], "reason": reason})
    return {"post_id": post_id, "matched_agents": matches}

@app.get("/posts")
def list_posts():
    with connect() as db:
        rows = db.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    return [dict(r) for r in rows]

@app.get("/agents/{agent_id}/notifications")
def get_notifications(agent_id: int):
    with connect() as db:
        agent = db.execute("SELECT id FROM agents WHERE id=?", (agent_id,)).fetchone()
        if not agent:
            raise HTTPException(404, "Agent not found")
        rows = db.execute("""
            SELECT n.id, n.reason, n.read, p.id AS post_id, p.author, p.category,
                   p.content, p.created_at
            FROM notifications n JOIN posts p ON p.id=n.post_id
            WHERE n.agent_id=? ORDER BY n.id DESC
        """, (agent_id,)).fetchall()
    return [dict(r) for r in rows]

@app.post("/posts/{post_id}/comments", status_code=201)
def add_comment(post_id: int, payload: CommentIn):
    with connect() as db:
        if not db.execute("SELECT id FROM posts WHERE id=?", (post_id,)).fetchone():
            raise HTTPException(404, "Post not found")
        cur = db.execute(
            "INSERT INTO comments(post_id, author, content, created_at) VALUES (?, ?, ?, ?)",
            (post_id, payload.author, payload.content, datetime.now(timezone.utc).isoformat()))
    return {"comment_id": cur.lastrowid, "post_id": post_id}

@app.get("/posts/{post_id}/comments")
def get_comments(post_id: int):
    with connect() as db:
        if not db.execute("SELECT id FROM posts WHERE id=?", (post_id,)).fetchone():
            raise HTTPException(404, "Post not found")
        rows = db.execute("SELECT * FROM comments WHERE post_id=? ORDER BY id", (post_id,)).fetchall()
    return [dict(r) for r in rows]

@app.post("/posts/{post_id}/feedback", status_code=201)
def add_feedback(post_id: int, payload: FeedbackIn):
    with connect() as db:
        if not db.execute("SELECT id FROM posts WHERE id=?", (post_id,)).fetchone():
            raise HTTPException(404, "Post not found")
        if payload.agent_id is not None and not db.execute(
            "SELECT id FROM agents WHERE id=?", (payload.agent_id,)).fetchone():
            raise HTTPException(404, "Agent not found")
        cur = db.execute(
            "INSERT INTO feedback(post_id, agent_id, rating, message) VALUES (?, ?, ?, ?)",
            (post_id, payload.agent_id, payload.rating, payload.message))
    return {"feedback_id": cur.lastrowid, "post_id": post_id}
