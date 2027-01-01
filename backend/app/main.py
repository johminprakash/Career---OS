import os
from datetime import date
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import JSON, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from . import content
from .scheduler import plan

engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///career_os.db"))

class Base(DeclarativeBase): pass

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[dict] = mapped_column(JSON)

Base.metadata.create_all(engine)
app = FastAPI(title="Career---OS")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000","http://localhost:3001"], allow_methods=["*"], allow_headers=["*"])

class Signup(BaseModel):
    name: str = Field(min_length=1)
    daily_hours: float = Field(gt=0, le=8)
    deadline: date
    answers: dict[str, list[str]]

class Recheck(BaseModel):
    answers: list[str]

def mark(skill, answers, recheck=False):
    qs = content.questions(skill, recheck)
    return sum(a == q["answer"] for a, q in zip(answers, qs)) / len(qs)

def public(skill, recheck=False):
    return [{"q": q["q"], "options": q["options"]} for q in content.questions(skill, recheck)]

@app.get("/quiz")
def quiz():
    return {k: {"name": s["name"], "baseline": public(k), "recheck": public(k, True)} for k, s in content.SKILLS.items()}

def view(sid, d):
    today = date.today().isoformat()
    # due = the finish date first promised for a task; it does not move on later replans
    due = d.setdefault("due", {})
    for tid, day in due.items():
        if day < today and tid not in d["done"] and tid not in d["delayed"]:
            d["delayed"].append(tid)
    p = plan(d["tasks"], d["done"], date.today(), date.fromisoformat(d["deadline"]), d["daily"])
    last = {i["id"]: day for day, items in p["days"].items() for i in items}
    for tid, day in last.items():
        due.setdefault(tid, day)
    state = lambda t: ("done" if t["id"] in d["done"] else
                       "blocked" if any(n not in d["done"] for n in t["needs"]) else
                       "delayed" if t["id"] in d["delayed"] else "ready")
    return {"id": sid, "name": d["name"], "tasks": [{**t, "state": state(t)} for t in d["tasks"]],
            "scores": d["scores"], "week": dict(list(p["days"].items())[:7]),
            "finish": p["finish"], "notes": p["notes"]}

def change(sid, fn=lambda d: None):
    with Session(engine) as s:
        row = s.get(Student, sid)
        if not row:
            raise HTTPException(404, "Student not found")
        import copy
        d = copy.deepcopy(row.data)
        fn(d)
        out = view(sid, d)
        row.data = d
        s.commit()
        return out

@app.post("/students")
def signup(body: Signup):
    scores = {k: mark(k, body.answers.get(k, [])) for k in content.SKILLS}
    d = {"name": body.name, "daily": body.daily_hours, "deadline": body.deadline.isoformat(),
         "scores": {k: [v] for k, v in scores.items()}, "tasks": content.roadmap(scores), "done": [], "delayed": []}
    with Session(engine) as s:
        row = Student(data=d); s.add(row); s.commit(); sid = row.id
    return change(sid)

@app.get("/students/{sid}")
def get(sid: int):
    return change(sid)

@app.post("/students/{sid}/tasks/{tid}/done")
def complete(sid: int, tid: str):
    def fn(d):
        t = next((t for t in d["tasks"] if t["id"] == tid), None)
        if not t or any(n not in d["done"] for n in t["needs"]):
            raise HTTPException(409, "Task is missing or blocked")
        if tid not in d["done"]:
            d["done"].append(tid)
    return change(sid, fn)

@app.post("/students/{sid}/recheck/{skill}")
def recheck(sid: int, skill: str, body: Recheck):
    if skill not in content.SKILLS:
        raise HTTPException(404, "Unknown skill")
    def fn(d):
        score = mark(skill, body.answers, True)
        d["scores"][skill].append(score)
        if score < 1:   # completed is not the same as mastered
            n = len(d["scores"][skill])
            d["tasks"].append({"id": f"{skill}-revise-{n}", "skill": skill, "hours": 3, "needs": [], "priority": 1,
                               "title": f"Revise {content.SKILLS[skill]['name']}"})
    return change(sid, fn)
