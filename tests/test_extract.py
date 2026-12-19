import app


class FakeLLM:
    def __init__(self, skills):
        self.skills = skills

    def with_structured_output(self, schema):
        return self

    def invoke(self, prompt):
        return app.Skills(skills=self.skills)


def test_adds_ontology_skill_the_llm_missed(monkeypatch):
    monkeypatch.setattr(app, "llm", FakeLLM(["Python", "CI/CD"]))
    jd = "Required: Python, pytest, Git, CI/CD."
    result = app.extract_skills({"jd": jd})
    assert "pytest" in result["job_skills"]
    assert result["job_skills"].count("CI/CD") == 1


def test_keeps_llm_skills_when_text_has_none_of_ours(monkeypatch):
    monkeypatch.setattr(app, "llm", FakeLLM(["Figma"]))
    result = app.extract_skills({"jd": "Use Figma daily."})
    assert result["job_skills"] == ["Figma"]
