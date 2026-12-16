import asyncio
import json

import judge_compare as jc


def test_fake_pipeline(tmp_path):
    todo = jc.plan(tmp_path)
    assert len(todo) == 80 * len(jc.JUDGES)                 # every labelled reply, every new judge
    assert asyncio.run(jc.grade(tmp_path, todo, fake=True)) == 0
    assert jc.plan(tmp_path) == []                          # resumable: nothing left to do
    rows = jc.labels_by_judge(tmp_path)
    assert len(rows) == 80 and all(r["majority"] for r in rows.values())
    rep = jc.report(tmp_path).read_text()
    assert "FAKE JUDGES" in rep and "Fresh 40" in rep
    recs = [json.loads(x) for x in (tmp_path / "judges.jsonl").open()]
    assert all(r["fake"] for r in recs) and jc.cost(tmp_path) == {}


def test_wl2st_only_changes_avoid_rule():
    a, b = jc.au.PROMPT.splitlines(), jc.WL2ST.splitlines()
    assert len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def test_max_calls_guard(tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        asyncio.run(jc.grade(tmp_path, jc.plan(tmp_path), fake=True, max_calls=10))
