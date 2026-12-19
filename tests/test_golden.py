import json
from pathlib import Path

import pytest

from app import find_gaps

CASES = json.loads((Path(__file__).parent / "golden_gaps.json").read_text(encoding="utf-8"))
KNOWN_LIMITS = {"alias not matched yet (known limit)"}


@pytest.mark.parametrize(
    "case",
    [
        pytest.param(
            case,
            id=case["name"],
            marks=pytest.mark.xfail(reason="Skill aliases are not handled yet", strict=True)
            if case["name"] in KNOWN_LIMITS
            else (),
        )
        for case in CASES
    ],
)
def test_golden_case(case):
    state = {"my_skills": case["my_skills"], "job_skills": case["job_skills"]}
    assert find_gaps(state)["missing_skills"] == case["expected_missing"]