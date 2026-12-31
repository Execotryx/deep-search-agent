"""Measurement invariants on fictional outcomes, with no calls or review keys."""

import pytest

from evaluation import web_fields


def test_paired_breakdown_shows_losses_outside_a_single_field(monkeypatch):
    questions = [
        {"id": f"W{n}", "field": which, "family": "team" + which}
        for which, start in [("A", 101), ("B", 105)]
        for n in range(start, start + 4)
    ]
    jobs = [
        {"arm": arm, "question": q["id"], "family": q["family"]}
        for q in questions
        for arm in ("C", "D", "D0")
    ]

    def observation(job, _key):
        q, arm = job["question"], job["arm"]
        win = (q, arm) in {("W101", "D"), ("W105", "C")}
        return {
            "local": web_fields.localized(q),
            "correct": win,
            "captured": win,
            "unsupported": False,
            "unsupported_shared": False,
            "dependence": "independent" if win else "unknown",
            "missing": False,
        }

    monkeypatch.setattr(web_fields, "grade", observation)
    key = {q["id"]: {} for q in questions}
    rows = list(web_fields.breakdown(questions, jobs, key))
    assert len(rows) == 6
    assert rows[0]["arm"] == "C"
    assert rows[0]["D_minus_arm"] == rows[0]["lower"] == 0.3333
    assert rows[0]["D_minus_arm_wins_elsewhere"] == -1
    assert rows[2]["unknown"] == 3
    for bad in (jobs[:-1], [*jobs, jobs[0]]):
        with pytest.raises(ValueError):
            list(web_fields.breakdown(questions, bad, key))
