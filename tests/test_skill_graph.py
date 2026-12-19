import pytest

from skill_graph import canonical_name, learning_order, load_graph, prerequisites, skills_mentioned


@pytest.fixture(scope="module")
def g():
    return load_graph()


def test_alias_maps_to_label(g):
    assert canonical_name(g, "Model Context Protocol") == "MCP"


def test_label_is_case_insensitive(g):
    assert canonical_name(g, "langgraph") == "LangGraph"


def test_unknown_skill_is_returned_unchanged(g):
    assert canonical_name(g, "Kubernetes") == "Kubernetes"


def test_direct_prerequisite(g):
    assert "Python" in prerequisites(g, "pytest")


def test_transitive_prerequisites(g):
    # LangGraph -> LangChain -> Python
    assert prerequisites(g, "LangGraph") == ["LangChain", "Python"]


def test_rag_needs_vector_db_and_langchain(g):
    assert prerequisites(g, "RAG") == ["LangChain", "Python", "Vector Database"]


def test_alias_works_for_prerequisites(g):
    assert prerequisites(g, "Model Context Protocol") == ["Python"]


def test_root_skill_has_no_prerequisites(g):
    assert prerequisites(g, "Python") == []


def test_unknown_skill_has_no_prerequisites(g):
    assert prerequisites(g, "Kubernetes") == []


def test_learning_order_puts_basics_first(g):
    order = learning_order(g, ["LangGraph", "Git", "Python"])
    assert order.index("Python") < order.index("LangGraph")
    assert order[0] in {"Git", "Python"}


def test_mentions_finds_skill_in_jd_text(g):
    text = "Experience with pytest and CI/CD pipelines, plus Python."
    assert skills_mentioned(g, text) == ["CI/CD", "Python", "pytest"]


def test_mentions_ignores_partial_words(g):
    assert "Git" not in skills_mentioned(g, "Built on GitHub")
    assert "RAG" not in skills_mentioned(g, "Cloud storage systems")


def test_mentions_matches_alias(g):
    assert "MCP" in skills_mentioned(g, "Build tools with the Model Context Protocol")
