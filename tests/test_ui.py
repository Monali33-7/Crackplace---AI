from pathlib import Path

from streamlit.testing.v1 import AppTest

UI_PATH = str(Path(__file__).resolve().parent.parent / "ui.py")


def test_ui_shows_results_with_fake_graph(monkeypatch):
    import app

    def fake_invoke(_):
        return {
            "job_skills": ["Python", "LangGraph"],
            "my_skills": ["Python"],
            "missing_skills": ["LangGraph"],
            "roadmap": "# Week 1\nLearn LangGraph",
        }

    monkeypatch.setattr(app.graph, "invoke", fake_invoke)
    at = AppTest.from_file(UI_PATH, default_timeout=30)
    at.run()
    assert not at.exception
    at.text_area[0].input("Need Python and LangGraph")
    at.button[0].click()
    at.run()
    assert not at.exception
    assert len(at.warning) == 1
