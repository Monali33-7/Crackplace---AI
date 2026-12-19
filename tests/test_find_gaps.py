from app import find_gaps


def test_no_missing_skills():
    state = {
        "my_skills": ["Python", "Git"],
        "job_skills": ["Python", "Git"],
    }
    assert find_gaps(state)["missing_skills"] == []


def test_all_missing_skills():
    state = {
        "my_skills": [],
        "job_skills": ["Python", "Git"],
    }
    assert find_gaps(state)["missing_skills"] == ["Python", "Git"]


def test_some_missing_skills():
    state = {
        "my_skills": ["Python"],
        "job_skills": ["Python", "LangGraph"],
    }
    assert find_gaps(state)["missing_skills"] == ["LangGraph"]


def test_case_insensitive():
    state = {
        "my_skills": ["python", "git"],
        "job_skills": ["Python", "Git"],
    }
    assert find_gaps(state)["missing_skills"] == []


def test_empty_job_skills():
    state = {
        "my_skills": ["Python"],
        "job_skills": [],
    }
    assert find_gaps(state)["missing_skills"] == []