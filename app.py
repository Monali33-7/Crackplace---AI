from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    my_skills: list[str]
    job_skills: list[str]
    missing_skills: list[str]


def find_gaps(state: State) -> dict:
    have = {skill.lower() for skill in state["my_skills"]}
    missing = [s for s in state["job_skills"] if s.lower() not in have]
    return {"missing_skills": missing}


builder = StateGraph(State)
builder.add_node("find_gaps", find_gaps)
builder.add_edge(START, "find_gaps")
builder.add_edge("find_gaps", END)
graph = builder.compile()

if __name__ == "__main__":
    result = graph.invoke({
        "my_skills": ["Python", "Git", "PyTorch"],
        "job_skills": ["Python", "Git", "LangGraph", "MCP"],
    })
    print("Missing skills:", result["missing_skills"])