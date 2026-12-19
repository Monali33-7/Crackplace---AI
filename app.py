from typing import TypedDict

import chromadb
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from pypdf import PdfReader

from skill_graph import learning_order, load_graph, required_text, skills_mentioned

load_dotenv()
llm = ChatGoogleGenerativeAI(model="gemini-flash-lite-latest")
ONTOLOGY = load_graph()


class Skills(BaseModel):
    skills: list[str]


class State(TypedDict):
    jd: str
    resume: str
    my_skills: list[str]
    job_skills: list[str]
    missing_skills: list[str]
    context: str
    roadmap: str


def read_pdf(path: str) -> str:
    reader = PdfReader(path)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def build_collection(path: str):
    with open(path, encoding="utf-8") as f:
        sections = f.read().split("\n## ")
    chunks = [s.removeprefix("## ").strip() for s in sections if s.strip()]
    collection = chromadb.EphemeralClient().get_or_create_collection("notes")
    collection.upsert(
        documents=chunks,
        ids=[f"chunk-{i}" for i in range(len(chunks))],
    )
    return collection


def extract_skills(state: State) -> dict:
    prompt = (
        "List only the REQUIRED technical skills in this job description. "
        "Ignore anything listed as preferred or nice to have. "
        "If the job accepts any one of several tools, return the category once, "
        "for example 'Vector Database' instead of Chroma, Milvus, pgvector. "
        "Use short names like Python, Git, LangGraph.\n\n" + state["jd"]
    )
    result = llm.with_structured_output(Skills).invoke(prompt)
    skills = list(result.skills)
    for name in skills_mentioned(ONTOLOGY, required_text(state["jd"])):
        if name.lower() not in {s.lower() for s in skills}:
            skills.append(name)
    return {"job_skills": skills}


def match_resume(state: State) -> dict:
    prompt = (
        "From the list of job skills, return every one this resume shows the "
        "candidate already has. A skill listed under Technical Skills, Programming "
        "or Tools counts as one they have. Do not count skills listed under "
        "Currently learning or described as planned. Check each job skill one by one. "
        "Copy each skill name exactly as written in the list.\n\n"
        f"Job skills: {state['job_skills']}\n\nResume:\n{state['resume']}"
    )
    result = llm.with_structured_output(Skills).invoke(prompt)
    return {"my_skills": result.skills}

def find_gaps(state: State) -> dict:
    have = {skill.strip().lower() for skill in state["my_skills"]}
    seen = set(have)
    missing = []
    for skill in state["job_skills"]:
        name = skill.strip()
        key = name.lower()
        if key not in seen:
            missing.append(name)
            seen.add(key)
    return {"missing_skills": missing}


def retrieve(state: State) -> dict:
    if not state["missing_skills"]:
        return {"context": ""}
    collection = build_collection("notes.md")
    results = collection.query(
        query_texts=state["missing_skills"],
        n_results=min(2, collection.count()),
    )
    chunks = {doc for docs in results["documents"] for doc in docs}
    return {"context": "\n\n".join(sorted(chunks))}


def write_roadmap(state: State) -> dict:
    if not state["missing_skills"]:
        return {"roadmap": "No skill gaps found. Start applying!"}
    order = learning_order(ONTOLOGY, state["missing_skills"])
    prompt = (
        "Write a short week-by-week learning roadmap in Markdown for a student "
        "who is missing these skills. Use exactly this order, one skill per week: "
        f"{order}. Give one practice task per skill. Only use "
        "resource links that appear in the notes. If the notes don't cover a "
        "skill, say so.\n\n"
        f"Notes:\n{state['context']}"
    )
    return {"roadmap": str(llm.invoke(prompt).text)}


builder = StateGraph(State)
builder.add_node("extract_skills", extract_skills)
builder.add_node("match_resume", match_resume)
builder.add_node("find_gaps", find_gaps)
builder.add_node("retrieve", retrieve)
builder.add_node("write_roadmap", write_roadmap)
builder.add_edge(START, "extract_skills")
builder.add_edge("extract_skills", "match_resume")
builder.add_edge("match_resume", "find_gaps")
builder.add_edge("find_gaps", "retrieve")
builder.add_edge("retrieve", "write_roadmap")
builder.add_edge("write_roadmap", END)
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

    with open("roadmap.md", "w", encoding="utf-8") as f:
        f.write(result["roadmap"])
    print("Roadmap saved to roadmap.md")