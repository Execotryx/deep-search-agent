import pytest
from deepsearch.contracts import Diagnostic

from evaluation.compare import assign, freeze, report, run, score
from evaluation.pilot import cases, pilot


def test_paired_and_blind():
    inputs, keys = cases()
    manifest = assign(inputs, 17, 1, dict(queries=0, opens=2))
    assert manifest == assign(inputs, 17, 1, dict(queries=0, opens=2))
    with pytest.raises(Diagnostic):
        assign(inputs, 17, 1, {}, ["f0"])
    manifest[0]["settings"]["limits"]["opens"] = 1
    assert all(not r["valid"] and r["missing"] for r in run(manifest[:2], inputs, keys))
    inputs[0]["input"]["gold"] = 1
    assert not run(assign(inputs, 17, 1, {})[:2], inputs, keys)[0]["valid"]
    p = pilot()
    assert p["report"]["decision"] == "exploratory" and not p["report"]["missing"]
    assert any(r["T"] for r in p["rows"] if r["stratum"] == "control")
    assert all(r["decision"] for r in p["rows"] if r["stratum"] in ("conflict", "single", "absent"))
    assert any(r["retrieval_failure"] for r in p["rows"])


def test_use_and_abstention():
    gold = dict(state="supported", stratum="control", decisive=["a"])
    packet = dict(
        sources=[dict(id="S1", locator="fixture:x/a")],
        observations=[dict(id="O1", source="S1")],
        claims=[dict(state="unresolved", dependence="unknown", support=[], contrary=[])],
        spent={},
    )
    s = score(gold, packet)
    assert s["use_failure"] and not s["T"] and not s["retrieval_failure"]


def sample():
    plan = dict(
        phase="confirmatory",
        gain=0.1,
        loss=0.05,
        questions=20,
        families=10,
        repeats=1,
        seed=42,
        confidence=0.95,
        resamples=200,
        percentile="lower",
        missing="adverse",
        holdout=list(range(10)),
    )
    manifest = []
    rows = []
    for i in range(10):
        for category in ("weak", "control"):
            for arm in "CD":
                job = dict(question=category + str(i), family=i, repeat=0, arm=arm, seed=42)
                manifest.append(job)
                rows.append(
                    dict(job, stratum=category, F=int(arm == "C"), T=1, missing=False, valid=True)
                )
    return plan, manifest, rows


def test_adverse_reversal_and_repeats():
    plan, m, rows = sample()
    for r in rows:
        if r["stratum"] == "weak":
            d = r["arm"] == "D"
            r.update(F=int(r["family"] < (1 if d else 3)), missing=d and r["family"] >= 7)
    out = report(m, rows + [rows[0]], plan, freeze(plan, m, []))
    assert out["assigned"] == 40 and out["missing"] == 3
    assert out["contrasts"]["weak"] == pytest.approx(0.2)
    assert out["contrasts"]["weak_adverse"] == pytest.approx(-0.1)
    assert out["decision"] == "inconclusive"


def test_plan_and_equality():
    plan, m, rows = sample()
    for k in plan:
        with pytest.raises(Diagnostic):
            freeze({key: v for key, v in plan.items() if key != k}, m, [])
    with pytest.raises(Diagnostic):
        freeze(plan, m, [0])
    with pytest.raises(Diagnostic):
        freeze(plan, m + [m[0]], [])

    def decide(p):
        return report(m, rows, p, freeze(p, m, []))["decision"]

    assert decide(plan) == "recommend review"
    assert decide(dict(plan, loss=0)) == "inconclusive"
    assert decide(dict(plan, gain=1)) == "inconclusive"
    for r in rows:
        if r["arm"] == "D":
            r["T"] = 0
    assert decide(plan) == "inconclusive"
    assert report(m, rows[:-1])["decision"] == "inconclusive"
