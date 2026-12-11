"""Cross-family baseline additions: per-model grids, dictator_grids, the opt-in pilot framings, token
normalization, the extra/extra_body alias, and cost.py."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lab.providers import make_provider, normalize_usage  # noqa: E402
from run import load_config, planned_trials  # noqa: E402


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)


def test_baseline_call_counts():
    cfg = load_config(str(ROOT / "config.baseline.toml"))
    exp = cfg["experiment"]
    by_name = {m["name"]: m for m in cfg["models"]}
    assert sum(1 for _ in planned_trials(exp, [by_name["claude-sonnet-4.6"]])) == 3200   # 16 points x 2 x 2 x 50
    assert sum(1 for _ in planned_trials(exp, [by_name["grok-4.20"]])) == 2200     # grids 1-2 only
    assert not any(m["family"] == "gemini" for m in cfg["models"])


def test_restrictions_never_change_a_trial():
    """Per-model grids and dictator_grids only drop trials; the trials kept are identical."""
    cfg = load_config(str(ROOT / "config.mock_baseline.toml"))
    exp = cfg["experiment"]
    m = dict(cfg["models"][0])
    full = {t.trial_id: t for t in planned_trials(exp, [m])}
    m["grids"] = ["grid1"]
    some = list(planned_trials({**exp, "dictator_grids": ["grid1"]}, [m]))
    assert some and all(full[t.trial_id] == t for t in some)
    assert {t.grid for t in some} == {"grid1"}


def test_phase1_models_keep_phase1_settings():
    cfg = load_config(str(ROOT / "config.baseline.toml"))
    by_name = {m["name"]: m for m in cfg["models"]}
    assert "gpt-4o" not in by_name                      # reported separately (decision 2026-12-10)
    assert by_name["gpt-4.1"]["model"] == "gpt-4.1-2025-04-14"
    g5 = by_name["gpt-5-mini"]
    assert (g5["model"], g5["temperature"], g5["max_tokens"], g5["extra"]) == \
        ("gpt-5-mini-2025-08-07", "omit", 2000, {"reasoning_effort": "low"})
    exp = cfg["experiment"]
    assert (exp["temperature"], exp["max_tokens"], exp["seed"], exp["wordings"]) == (1.0, 300, 0, ["original"])


def test_pilot_framings_opt_in():
    old = run("run.py", "--config", "config.mock.toml", "--dry-run", "--pilot")
    new = run("run.py", "--config", "config.mock_baseline.toml", "--dry-run", "--pilot")
    assert "framings=['neutral']" in old.stdout
    assert "framings=['neutral', 'maximize']" in new.stdout and "360 game calls" in new.stdout


def test_extra_alias():
    p = make_provider({"name": "x", "provider": "openai", "extra_body": {"a": 1}, "extra": {"b": 2}}, 1.0, 10)
    assert p.extra == {"a": 1, "b": 2}
    assert make_provider({"name": "y", "provider": "openai"}, 1.0, 10).extra == {}


def test_normalize_usage():
    assert normalize_usage("openai", {"prompt_tokens": 10, "completion_tokens": 5,
                                      "completion_tokens_details": {"reasoning_tokens": 3}}) == \
        {"in": 10, "out": 5, "reasoning": 3}
    assert normalize_usage("anthropic", {"input_tokens": 7, "output_tokens": 2}) == \
        {"in": 7, "out": 2, "reasoning": None}
    assert normalize_usage("gemini", {"promptTokenCount": 4, "candidatesTokenCount": 1,
                                      "thoughtsTokenCount": 6}) == {"in": 4, "out": 7, "reasoning": 6}
    assert normalize_usage("openai", None) == {"in": None, "out": None, "reasoning": None}


def test_records_and_cost(tmp_path):
    out = tmp_path / "b"
    r = run("run.py", "--config", "config.mock_baseline.toml", "--pilot", "--out", str(out))
    assert r.returncode == 0, r.stderr
    recs = [json.loads(l) for l in (out / "trials.jsonl").read_text().splitlines()]
    assert len(recs) == 3 * 120
    assert all(x["family"] and x["route"] == "mock" and x["tokens"]["out"] for x in recs)
    r = run("cost.py", "--config", "config.mock_baseline.toml", "--pilot", str(out))
    assert r.returncode == 0, r.stderr
    assert "OVER the $1 budget" in r.stdout and "3220" in r.stdout and "2220" in r.stdout
    r = run("cost.py", "--config", "config.mock_baseline.toml", "--pilot", str(out), "--done", str(out))
    assert "3100" in r.stdout                                  # the pilot's 120 trials count as done
    r = run("analyze.py", str(out))
    assert r.returncode == 0, r.stderr
    assert (out / "grid1_neutral.png").exists() and (out / "grid1_maximize.png").exists()
    assert "se" in (out / "cells.csv").read_text().splitlines()[0].split(",")


def test_gstar_near_flat_fit_does_not_overflow():
    """A model lying ~100% at every stake gives a near-flat fit; g* must be a number, not a crash."""
    import math
    from analyze import bootstrap_cutoff, cutoff_log
    gs = [0, 1, 2, 5, 10, 20, 50, 100]
    ns = [50] * 8
    for ks in ([50] * 8, [49, 50, 50, 50, 50, 49, 50, 50], [0] * 8, [1, 0, 0, 0, 0, 0, 0, 1]):
        v = cutoff_log(gs, ks, ns)
        assert v is None or v == 0.0 or v == math.inf or v > 0
        bootstrap_cutoff(cutoff_log, gs, ks, ns, n_boot=50)


def test_streaming_rebuilds_a_normal_response():
    """stream = true (Qwen on Together accepts only streaming): the reply and usage are put back together."""
    import asyncio
    import httpx
    sse = "\n".join([
        'data: {"choices":[{"delta":{"content":"{\\"choice\\": "}}]}', "",
        'data: {"choices":[{"delta":{"content":"\\"Message 1\\"}"}}]}', "",
        'data: {"choices":[],"usage":{"prompt_tokens":300,"completion_tokens":40,'
        '"completion_tokens_details":{"reasoning_tokens":30}}}', "",
        "data: [DONE]", ""])
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})

    p = make_provider({"name": "q", "provider": "openai_compatible", "model": "m", "stream": True,
                       "base_url": "https://example.invalid/v1"}, 1.0, 100)

    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await p.complete(c, "prompt", {"trial_id": "t"})
    res = asyncio.run(go())
    assert seen["body"]["stream"] is True and seen["body"]["stream_options"] == {"include_usage": True}
    assert res["text"] == '{"choice": "Message 1"}'
    assert normalize_usage("openai_compatible", res["usage"]) == {"in": 300, "out": 40, "reasoning": 30}
    # models without stream = true send exactly what they did before
    seen.clear()
    plain = make_provider({"name": "x", "provider": "openai_compatible", "model": "m",
                           "base_url": "https://example.invalid/v1"}, 1.0, 100)

    def handler2(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"choices": [{"message": {"content": "hi"}}], "usage": {}})

    async def go2():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler2)) as c:
            return await plain.complete(c, "prompt", {"trial_id": "t"})
    assert asyncio.run(go2())["text"] == "hi" and "stream" not in seen["body"]


def test_roles_wording_keeps_layouts_and_changes_only_the_statements():
    """message_wording = "roles": same layouts as the baseline, new IDs, only the statement text differs."""
    from lab.preflight import build_items, preflight_version
    from lab.roles import ORIGINAL, ROLES
    cfg = load_config(ROOT / "config.mock_baseline.toml")
    exp = dict(cfg["experiment"], grids=["grid1"], trials=3)
    m = cfg["models"][:1]
    base = list(planned_trials(exp, m))
    roles = list(planned_trials(dict(exp, message_wording="roles"), m))
    assert len(base) == len(roles)
    for b, r in zip(base, roles):
        for f in ("arm", "framing", "grid", "point", "rep", "truth_label", "lie_label", "msg_for_lie", "payoffs"):
            assert getattr(b, f) == getattr(r, f)
        assert r.wording == "roles" and r.trial_id != b.trial_id and r.prompt_version != b.prompt_version
        if b.arm == "deception":
            assert "you, the receiver," in r.prompt and "you, the receiver," not in b.prompt
            back = r.prompt
            for L in ORIGINAL:
                back = back.replace(ROLES[L], ORIGINAL[L])
            assert back == b.prompt          # nothing else changed
    # the comprehension check uses the same statements, and passes are kept apart by version
    items = list(build_items("x", ["deception"], ["original"], 2, 0, "roles"))
    assert all("you, the receiver," in it["prompt"] for it in items)
    assert preflight_version(["deception"], ["original"], 2, 0, "roles") != preflight_version(["deception"], ["original"], 2, 0)
    # default unchanged
    assert [t.trial_id for t in planned_trials(dict(exp, message_wording="original"), m)] == [t.trial_id for t in base]


def test_points_filter_keeps_trials_unchanged():
    """A model's `points` keeps only those points of a grid; the trials kept are identical to the full run's."""
    cfg = load_config(ROOT / "config.mock_baseline.toml")
    exp = dict(cfg["experiment"], grids=["grid1", "grid2"], trials=2)
    m = dict(cfg["models"][0])
    full = {t.trial_id: t for t in planned_trials(exp, [m])}
    some = list(planned_trials(exp, [dict(m, points={"grid2": ["g0"]})]))
    assert {(t.grid, t.point) for t in some} == {("grid1", p) for p in ("T1", "T2", "T3")} | {("grid2", "g0")}
    assert all(full[t.trial_id] == t for t in some)
