from typing import TypedDict

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from pypdf import PdfReader

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-flash-latest")


class Skills(BaseModel):
    skills: list[str]


class State(TypedDict):
    jd: str
    resume: str
    my_skills: list[str]
    job_skills: list[str]
    missing_skills: list[str]


def read_pdf(path: str) -> str:
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def extract_skills(state: State) -> dict:
    prompt = (
        "List only the REQUIRED technical skills in this job description. "
        "Ignore anything listed as preferred or nice to have. "
        "If the job accepts any one of several tools, return the category once, "
        "for example 'Vector Database' instead of Chroma, Milvus, pgvector. "
        "Use short names like Python, Git, LangGraph.\n\n" + state["jd"]
    )
    result = llm.with_structured_output(Skills).invoke(prompt)
    return {"job_skills": result.skills}


def match_resume(state: State) -> dict:
    prompt = (
        "From the list of job skills, return only the ones this resume shows "
        "the candidate already has. Do not count skills marked as planned or "
        "currently learning. Copy each skill name exactly as written in the list.\n\n"
        f"Job skills: {state['job_skills']}\n\nResume:\n{state['resume']}"
    )
    result = llm.with_structured_output(Skills).invoke(prompt)
    return {"my_skills": result.skills}


def find_gaps(state: State) -> dict:
    have = {skill.lower() for skill in state["my_skills"]}
    missing = [s for s in state["job_skills"] if s.lower() not in have]
    return {"missing_skills": missing}


builder = StateGraph(State)
builder.add_node("extract_skills", extract_skills)
builder.add_node("match_resume", match_resume)
builder.add_node("find_gaps", find_gaps)
builder.add_edge(START, "extract_skills")
builder.add_edge("extract_skills", "match_resume")
builder.add_edge("match_resume", "find_gaps")
builder.add_edge("find_gaps", END)
graph = builder.compile()

if __name__ == "__main__":
    with open("jd.txt", encoding="utf-8") as f:
        jd = f.read()

    resume = read_pdf("resume.pdf")
    if not resume.strip():
        raise SystemExit("No text found in resume.pdf. Is it a scanned image?")

    result = graph.invoke({"jd": jd, "resume": resume})
    print("Job needs:", result["job_skills"])
    print("You have:", result["my_skills"])
    print("Missing skills:", result["missing_skills"])