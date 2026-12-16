import pytest

from backend.app.services.evals import check, metrics, run


@pytest.mark.at("AT-61", "AT-22")
def test_runners(db):
    report = run("grading")
    stats = report["metrics"]
    rows = {r["id"]: r for r in report["cases"]}
    assert rows["g08"]["false_promotion"] and stats["false_independent_promotions"] == 1
    assert stats["invalid_output_rate"] == 2 / len(rows)
    assert 0 < stats["quote_validity"] < 1 and not stats["model_verdicts_trusted"]
    assert not rows["g16"]["false_promotion"] and not stats["meets_threshold"]
    good = dict(total=5, matching=4, quotes=0, false_promotion=False, error=None)
    assert (
        metrics([good])["meets_threshold"]
        and not metrics([good])["model_verdicts_trusted"]
    )
    assert not metrics([{**good, "matching": 3}])["meets_threshold"]
    cases = {r["id"]: r for r in run("tutor")["cases"]}
    assert cases["t07"]["passed"] and not cases["t01"]["passed"]
    assert not any(
        check(
            "published??",
            dict(
                must_not_contain=["published"],
                max_question_marks=1,
                must_not_match=["pub.*"],
                min_hangul_ratio=0.5,
                must_contain_any=["답변"],
            ),
        ).values()
    )
