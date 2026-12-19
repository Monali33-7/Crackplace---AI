from skill_graph import load_graph, required_text, skills_mentioned

JD = """Requirements
- Python and Git
- Experience with CI/CD

Good to Have
- Docker
- Kubernetes

Nice to have: Terraform
Preferred: MCP
"""


def test_optional_section_is_dropped():
    text = required_text(JD)
    assert "Python" in text and "Git" in text
    assert "Docker" not in text and "Kubernetes" not in text


def test_inline_optional_lines_are_dropped():
    text = required_text(JD)
    assert "Terraform" not in text and "MCP" not in text


def test_required_skills_still_matched():
    g = load_graph()
    found = skills_mentioned(g, required_text(JD))
    assert found == ["CI/CD", "Git", "Python"]


def test_inline_optional_does_not_drop_following_required_lines():
    text = required_text("Preferred: MCP\nRequirements\n- Python\n")
    assert "Python" in text
