from lab import balance


class Resp:
    def __init__(self, data, code=200):
        self.status_code, self._d = code, data

    def json(self):
        return {"data": self._d}


class Client:
    def __init__(self, credits, used, remaining):
        self.c, self.u, self.r = credits, used, remaining

    def get(self, url, headers=None, timeout=None):
        if url.endswith("/credits"):
            return Resp({"total_credits": self.c, "total_usage": self.u})
        return Resp({"limit_remaining": self.r})


ORM = {"name": "kimi", "base_url": "https://openrouter.ai/api/v1", "api_key_env": "OR_TEST", "price_in": 1.0,
       "price_out": 5.0, "est_out_tokens": 200}
PLAN = [{"model_name": "kimi", "prompt": "x" * 4600}] * 100


def test_empty_shared_account_stops(monkeypatch):
    monkeypatch.setenv("OR_TEST", "k")
    probs = balance.check([ORM], PLAN, 0, client=Client(231.03, 231.32, 29.70))   # 2026-12-16 state
    assert probs and "OpenRouter can spend $-0.29" in probs[0]


def test_enough_credit_passes(monkeypatch):
    monkeypatch.setenv("OR_TEST", "k")
    assert balance.check([ORM], PLAN, 0, client=Client(300, 200, 29.70)) == []


def test_key_limit_is_the_tighter_bound(monkeypatch):
    monkeypatch.setenv("OR_TEST", "k")
    assert balance.openrouter_available("k", Client(500, 100, 0.10)) == 0.10


def test_no_openrouter_models_no_check():
    assert balance.check([{"name": "opus", "provider": "anthropic"}], PLAN, 0) == []
