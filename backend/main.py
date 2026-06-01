from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import loader
from backend.runner_sql import run_sql
from backend.runner_spark import run_spark

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"

app = FastAPI(title="SQL Hub")


class SubmitRequest(BaseModel):
    code: str


@app.get("/api/questions")
def list_questions(qtype: str | None = None):
    items = [loader.summary(q) for q in loader.load_all()]
    if qtype:
        items = [i for i in items if i["type"] == qtype]
    return items


@app.get("/api/questions/{qid}")
def get_question(qid: str):
    q = loader.load_one(qid)
    if not q:
        raise HTTPException(404, f"Unknown question: {qid}")
    return loader.public_view(q)


@app.post("/api/questions/{qid}/submit")
def submit(qid: str, req: SubmitRequest):
    q = loader.load_one(qid)
    if not q:
        raise HTTPException(404, f"Unknown question: {qid}")
    if q["type"] == "sql":
        return run_sql(q, req.code)
    if q["type"] == "spark":
        return run_spark(q, req.code)
    raise HTTPException(400, f"Unknown question type: {q['type']}")


@app.get("/api/questions/{qid}/solution")
def get_solution(qid: str):
    q = loader.load_one(qid)
    if not q:
        raise HTTPException(404, f"Unknown question: {qid}")
    sol = q.get("reference_solution")
    if not sol:
        raise HTTPException(404, "No reference solution available.")
    return {"reference_solution": sol}


app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
def index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/q/{qid}")
def question_page(qid: str):
    return FileResponse(str(FRONTEND_DIR / "question.html"))


@app.get("/cheatsheets/{name}")
def cheatsheet(name: str):
    allowed = {"sql", "pyspark", "spark-java"}
    if name not in allowed:
        raise HTTPException(404, f"Unknown cheat sheet: {name}")
    return FileResponse(str(FRONTEND_DIR / f"cheatsheet-{name}.html"))
