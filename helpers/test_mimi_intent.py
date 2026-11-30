"""Self-check for Mimi's rewrite intent gate (valve TITO_INTENT_ENABLED, Mimi only).

Runs the built artifact's ``Pipe.pipe()`` with the HTTP layer (``urllib.request.urlopen``)
and the Anthropic client mocked. Checks: rung 1 failing falls to rung 2; all rungs failing
(or no key, or the skip list) means a normal turn with no canned text; rw .2 is a normal
turn; ex .99 adds the English tag; vi .7 adds the Vietnamese tag; vi .4 returns the canned
question without any Anthropic call; vi .1 is English; a dialog answer with pick=en runs the
main call on her earlier message with via="dialog"; pick=other is a normal turn on her new
message; the Tito profile never runs the gate; a hung endpoint falls back inside the budget;
request shape (body, headers, rung order), per-model thresholds and the log line (no text).

Usage:
    python helpers/test_mimi_intent.py
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import logging
import re
import sys
import time
import urllib.request
from pathlib import Path
from types import SimpleNamespace

ARTIFACT = Path(__file__).resolve().parents[1] / "anthropic_pipe.py"
OC_KEY = "oc-TEST-KEY-DO-NOT-LOG-111"
OR_KEY = "or-TEST-KEY-DO-NOT-LOG-222"
SECRET_TEXT = "SECRET-USER-TEXT viet giup toi mot cai thu"
EARLIER = "SECRET-EARLIER-DRAFT viet lai giup toi cho chu nha"
MIMI = {"model": {"id": "mimi"}, "chat_id": "chat-1"}
TITO = {"model": {"id": "tito"}, "chat_id": "chat-2"}

spec = importlib.util.spec_from_file_location("_artifact_for_intent", ARTIFACT)
AP = importlib.util.module_from_spec(spec)
sys.modules["_artifact_for_intent"] = AP
spec.loader.exec_module(AP)
CANNED = AP.Pipe.TITO_INTENT_CANNED


class Capture(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.lines: list[str] = []

    def emit(self, record):
        self.lines.append(record.getMessage())


class FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Http:
    """Scripted decision endpoint. ``script`` maps model id -> answers dict, or an exception."""

    def __init__(self, script: dict, sleep_s: float = 0.0):
        self.script = script
        self.sleep_s = sleep_s
        self.calls: list[dict] = []

    def __call__(self, req, timeout=None):
        body = json.loads(req.data)
        self.calls.append({
            "model": body["model"], "state": body["state"], "questions": body["questions"],
            "url": req.full_url, "auth": req.get_header("Authorization"),
            "ua": req.get_header("User-agent"), "accept": req.get_header("Accept"),
            "body_keys": sorted(body), "timeout": timeout,
        })
        if self.sleep_s:
            time.sleep(self.sleep_s)
        outcome = self.script.get(body["model"], OSError("no script for model"))
        if isinstance(outcome, Exception):
            raise outcome
        return FakeResponse(json.dumps({"answers": outcome}).encode())


def noul(rw: float, vi: float, ex: float) -> dict:
    return {"rw": {"noul": rw}, "vi": {"noul": vi}, "ex": {"noul": ex}}


def pick(choice: str) -> dict:
    return {"pick": {"choice": choice, "probabilities": {"en": 0.1, "vi": 0.1, "other": 0.1, choice: 0.8}}}


class FakeStream:
    def __init__(self, sink: list, kwargs: dict):
        sink.append(kwargs)

    async def __aenter__(self):
        raise RuntimeError("stop: the main call was reached")

    async def __aexit__(self, *exc):
        return False


class FakeClient:
    def __init__(self, sink: list):
        self.beta = SimpleNamespace(messages=SimpleNamespace(stream=lambda **kw: FakeStream(sink, kw)))

    def with_options(self, **_):
        return self


def make_pipe(**valves):
    pipe = AP.Pipe()
    pipe.valves.TITO_INTENT_OPENCODE_KEY = valves.pop("oc", OC_KEY)
    pipe.valves.TITO_INTENT_OPENROUTER_KEY = valves.pop("or", OR_KEY)
    pipe.valves.ANTHROPIC_API_KEY = "sk-ant-test"
    for name, value in valves.items():
        setattr(pipe.valves, name, value)
    sink: list = []

    async def zero_spend(now=None):
        return 0.0

    async def create_payload(body, metadata, user, tools, emitter, files):
        msgs = [{"role": m["role"], "content": m["content"]} for m in body["messages"] if m["role"] != "system"]
        return ({"model": "claude-haiku-4-5", "max_tokens": 64, "stream": True, "messages": msgs}, {}, {}, [])

    pipe.month_spend_usd = zero_spend
    pipe._create_payload = create_payload
    pipe._build_anthropic_client = lambda *a, **k: FakeClient(sink)
    pipe._tito_discord_alert = lambda *a, **k: None
    return pipe, sink


def run(pipe, messages, metadata=MIMI):
    async def emitter(event):
        return None

    body = {"model": "claude-haiku-4-5", "messages": messages, "stream": True}
    user = {"id": "u1", "valves": SimpleNamespace(SHOW_TOKEN_COUNT="Off", ANTHROPIC_API_KEY="")}
    return asyncio.run(pipe.pipe(body, user, emitter, dict(metadata)))


def last_user_blocks(sink: list) -> list:
    content = sink[0]["messages"][-1]["content"]
    return content if isinstance(content, list) else [{"type": "text", "text": content}]


def intent_line(sink: list) -> str:
    texts = [b.get("text", "") for b in last_user_blocks(sink)]
    return next((t for t in texts if "<tito_intent" in t), "")


def last_user_text(sink: list) -> str:
    return last_user_blocks(sink)[0]["text"]


def first_turn() -> list:
    return [{"role": "user", "content": SECRET_TEXT}]


def after_canned() -> list:
    return [
        {"role": "user", "content": EARLIER},
        {"role": "assistant", "content": CANNED},
        {"role": "user", "content": "tieng Anh nha"},
    ]


def main() -> int:
    cap = Capture()
    AP.logger.addHandler(cap)
    AP.logger.setLevel(logging.INFO)
    real_urlopen = urllib.request.urlopen
    import os
    saved_env = {k: os.environ.pop(k) for k in
                 ("OPENCODE_API_KEY", "TITO_INTENT_OPENCODE_KEY", "TITO_INTENT_OPENROUTER_KEY") if k in os.environ}
    try:
        # 1. rung 1 fails -> rung 2 answers, with the same request shape on every rung.
        http = Http({"jev-1.14": OSError("down"), "gemini-decision-1": noul(0.94, 0.2, 0.02)})
        urllib.request.urlopen = http
        pipe, sink = make_pipe()
        run(pipe, first_turn())
        assert [c["model"] for c in http.calls] == ["jev-1.14", "gemini-decision-1"], http.calls
        c = http.calls[1]
        assert c["body_keys"] == ["model", "questions", "state"], c["body_keys"]
        assert c["url"] == "https://opencode.ai/inference/go/systemone/v1/systemone", c["url"]
        assert c["auth"] == "Bearer " + OC_KEY and c["ua"] == "curl/8.5.0" and c["accept"] == "application/json", c
        assert set(c["questions"]) == {"rw", "vi", "ex"}, c["questions"].keys()
        assert all(q["type"] == "noul" for q in c["questions"].values())
        assert c["state"] == [{"role": "user", "content": SECRET_TEXT}], "first turn has no assistant entry"
        assert len(sink) >= 1
        tag = intent_line(sink)
        assert 'lang="en"' in tag and 'via="auto"' in tag and 'model="gemini-decision-1"' in tag, tag
        assert 'p_rw=".94" p_vi=".20" p_ex=".02"' in tag, tag
        assert "Cần bản tiếng Việt thì nói Mimi nha~" in tag, tag
        line = [x for x in cap.lines if x.startswith("[intent]")][-1]
        assert re.fullmatch(
            r"\[intent\] chat=chat-1 model=gemini-decision-1 rung=2 p_rw=\.94 p_vi=\.20 p_ex=\.02 would=en ms=\d+", line
        ), line

        # 2. Rung order and previous message: OpenRouter rungs only, state carries the cleaned Mimi message.
        http = Http({m: OSError("down") for m in ("jev-1.14", "gemini-decision-1", "typesafe/jev-1.14",
                                                  "google/gemini-decision-1", "microsoft/microsoft-decision-1.1")})
        urllib.request.urlopen = http
        pipe, sink = make_pipe()
        history = [
            {"role": "user", "content": "xin chao"},
            {"role": "assistant", "content": "<details type=\"reasoning\">hidden</details>\nChao ban nha\n"
                                             "[anthropic-hidden:abc]\n<think>secret</think>Ban khoe khong?"},
            {"role": "user", "content": SECRET_TEXT},
        ]
        out = run(pipe, history)
        assert [c["model"] for c in http.calls] == [
            "jev-1.14", "gemini-decision-1", "typesafe/jev-1.14", "google/gemini-decision-1",
            "microsoft/microsoft-decision-1.1"], [c["model"] for c in http.calls]
        assert http.calls[2]["url"] == "https://openrouter.ai/api/v1/systemone"
        assert http.calls[2]["auth"] == "Bearer " + OR_KEY
        assert http.calls[0]["state"][0] == {"role": "assistant", "content": "Chao ban nha\nBan khoe khong?"}, http.calls[0]["state"]
        assert out != CANNED, "all rungs failing must not return the canned text"
        assert intent_line(sink) == "", "all rungs failing must add no tag"
        assert "would=none" in [x for x in cap.lines if x.startswith("[intent]")][-1]
        assert "rung=-" in [x for x in cap.lines if x.startswith("[intent]")][-1]

        # 3. No key / skip list: rung skipped, no call.
        http = Http({m: noul(0.9, 0.1, 0.9) for m in ("jev-1.14", "gemini-decision-1", "typesafe/jev-1.14",
                                                      "google/gemini-decision-1", "microsoft/microsoft-decision-1.1")})
        urllib.request.urlopen = http
        pipe, sink = make_pipe(oc="", **{"TITO_INTENT_SKIP": "3"})
        run(pipe, first_turn())
        assert [c["model"] for c in http.calls] == ["google/gemini-decision-1"], [c["model"] for c in http.calls]

        # 3b. Env fallback: empty OpenCode valve reads OPENCODE_API_KEY; the valve wins when set.
        os.environ["OPENCODE_API_KEY"] = "env-oc-KEY-222"
        try:
            http = Http({"jev-1.14": noul(0.9, 0.1, 0.1)})
            urllib.request.urlopen = http
            pipe, sink = make_pipe(oc="")
            run(pipe, first_turn())
            assert http.calls and http.calls[0]["auth"] == "Bearer env-oc-KEY-222", http.calls
            http = Http({"jev-1.14": noul(0.9, 0.1, 0.1)})
            urllib.request.urlopen = http
            pipe, sink = make_pipe()
            run(pipe, first_turn())
            assert http.calls[0]["auth"] == "Bearer " + OC_KEY, "valve must win over env"
            # The env key is for OpenCode only; OpenRouter rungs never use it.
            http = Http({"typesafe/jev-1.14": noul(0.9, 0.1, 0.1)})
            urllib.request.urlopen = http
            pipe, sink = make_pipe(oc="", **{"or": ""})
            run(pipe, first_turn())
            assert all(c["url"].startswith("https://opencode.ai") for c in http.calls), http.calls
        finally:
            os.environ.pop("OPENCODE_API_KEY", None)

        # 4. Rule: rw .2 -> normal; ex .99 -> EN; vi .7 -> VN; vi .1 -> EN.
        def one(rw, vi, ex, model="jev-1.14"):
            urllib.request.urlopen = Http({model: noul(rw, vi, ex)})
            p, s = make_pipe()
            r = run(p, first_turn())
            return r, s

        r, s = one(0.2, 0.9, 0.9)
        assert intent_line(s) == "" and len(s) >= 1, "rw .2 must be a normal turn"
        r, s = one(0.9, 0.7, 0.99)
        assert 'lang="en"' in intent_line(s), intent_line(s)
        r, s = one(0.9, 0.7, 0.1)
        tag = intent_line(s)
        assert 'lang="vi"' in tag and "Cần bản tiếng Anh thì nói Mimi nha~" in tag, tag
        r, s = one(0.9, 0.1, 0.1)
        assert 'lang="en"' in intent_line(s), intent_line(s)
        r, s = one(0.5, 0.9, 0.9)
        assert intent_line(s) == "", "rw exactly .5 is still none"

        # 5. vi .4 -> canned text, Anthropic not called.
        urllib.request.urlopen = Http({"jev-1.14": noul(0.9, 0.4, 0.1)})
        pipe, sink = make_pipe()
        out = run(pipe, first_turn())
        assert out == CANNED and sink == [], (out, sink)
        assert "would=dialog" in [x for x in cap.lines if x.startswith("[intent]")][-1]

        # 6. Dialog answer: pick=en runs the main call on her earlier message, via="dialog".
        http = Http({"jev-1.14": pick("en")})
        urllib.request.urlopen = http
        pipe, sink = make_pipe()
        out = run(pipe, after_canned())
        assert out != CANNED
        assert [c["model"] for c in http.calls] == ["jev-1.14"], "call 1 must be skipped on the answer turn"
        q = http.calls[0]["questions"]
        assert list(q) == ["pick"] and q["pick"]["type"] == "choice", q
        assert set(q["pick"]["criteria"]) == {"en", "vi", "other"} and q["pick"]["instructions"]
        assert http.calls[0]["state"] == [
            {"role": "assistant", "content": CANNED}, {"role": "user", "content": "tieng Anh nha"}]
        assert sink and sink[0]["messages"][-1]["role"] == "user"
        assert last_user_text(sink) == EARLIER, "main call must answer her earlier message"
        assert all(m["content"] != CANNED for m in sink[0]["messages"])
        tag = intent_line(sink)
        assert 'via="dialog"' in tag and 'lang="en"' in tag, tag
        assert "would=pick:en" in [x for x in cap.lines if x.startswith("[intent]")][-1]

        # 6b. pick=vi -> Vietnamese tag, dialog.
        urllib.request.urlopen = Http({"jev-1.14": pick("vi")})
        pipe, sink = make_pipe()
        run(pipe, after_canned())
        assert 'via="dialog"' in intent_line(sink) and 'lang="vi"' in intent_line(sink)

        # 7. pick=other -> normal Mimi on her new message; failure -> same.
        urllib.request.urlopen = Http({"jev-1.14": pick("other")})
        pipe, sink = make_pipe()
        run(pipe, after_canned())
        assert last_user_text(sink) == "tieng Anh nha" and intent_line(sink) == ""
        urllib.request.urlopen = Http({})
        pipe, sink = make_pipe()
        out = run(pipe, after_canned())
        assert out != CANNED and last_user_text(sink) == "tieng Anh nha" and intent_line(sink) == ""

        # 8. Tito profile: the gate never runs, no HTTP.
        http = Http({"jev-1.14": noul(0.9, 0.4, 0.1)})
        urllib.request.urlopen = http
        pipe, sink = make_pipe()
        out = run(pipe, first_turn(), TITO)
        assert http.calls == [] and out != CANNED, http.calls
        # ... and the valve off turns Mimi's gate off too.
        pipe, sink = make_pipe(TITO_INTENT_ENABLED=False)
        run(pipe, first_turn())
        assert http.calls == []

        # 9. Timeout: every rung hangs; the turn proceeds inside the budget (1.5 s) with no tag.
        http = Http({m: noul(0.9, 0.4, 0.1) for m in ("jev-1.14", "gemini-decision-1", "typesafe/jev-1.14",
                                                      "google/gemini-decision-1", "microsoft/microsoft-decision-1.1")},
                    sleep_s=1.3)
        urllib.request.urlopen = http
        pipe, sink = make_pipe()

        async def timed():
            t0 = time.monotonic()
            res = await pipe._tito_intent_gate({"messages": first_turn()}, MIMI)
            return res, time.monotonic() - t0

        AP.Pipe.TITO_ACTIVE.set(True)
        res, elapsed = asyncio.run(timed())
        assert res["canned"] is None and res["inject"] == "", res
        assert elapsed < 1.7, f"gate took {elapsed:.2f}s"
        assert len(http.calls) <= 2, "0.8 s per rung inside a 1.5 s total allows two rungs"
        assert all(c["timeout"] <= 0.8 + 1e-6 for c in http.calls), [c["timeout"] for c in http.calls]

        # 10. Per-model thresholds, looked up by the model that answered.
        table = json.dumps({"default": {"vi": 0.65}, "gemini-decision-1": {"vi": 0.3}})
        pipe, _ = make_pipe(TITO_INTENT_THRESHOLDS=table)
        assert pipe._tito_intent_rule(0.9, 0.4, 0.1, "jev-1.14") == "dialog"
        assert pipe._tito_intent_rule(0.9, 0.4, 0.1, "gemini-decision-1") == "vi"
        assert pipe._tito_intent_rule(0.9, 0.4, 0.1, "google/gemini-decision-1") == "vi", "short id after the slash"
        pipe, _ = make_pipe(TITO_INTENT_THRESHOLDS="not json")
        assert pipe._tito_intent_rule(0.9, 0.7, 0.1, "jev-1.14") == "vi", "bad JSON falls back to the defaults"
        pipe, _ = make_pipe()
        assert pipe._tito_intent_rule(0.4, 0.9, 0.9, "x") == "none"
        assert pipe._tito_intent_rule(0.9, 0.25, 0.1, "x") == "en", "vi at the dialog threshold is not dialog"

        # 11. Logs never carry message text or keys.
        blob = "\n".join(cap.lines)
        for secret in (SECRET_TEXT, EARLIER, OC_KEY, OR_KEY, "env-oc-KEY-222", "SECRET-"):
            assert secret not in blob, f"log leaked {secret!r}"

        # 12. Defaults of the new valves.
        v = AP.Pipe().valves
        assert v.TITO_INTENT_ENABLED is True and v.TITO_INTENT_SKIP == ""
        assert v.TITO_INTENT_RUNG_TIMEOUT_MS == 800 and v.TITO_INTENT_TOTAL_TIMEOUT_MS == 1500
        assert AP.Pipe.TITO_PROFILES["mimi"]["intent"] and not AP.Pipe.TITO_PROFILES["tito"]["intent"]
    finally:
        urllib.request.urlopen = real_urlopen
        os.environ.update(saved_env)
        AP.logger.removeHandler(cap)

    print("ok: mimi intent gate")
    return 0


if __name__ == "__main__":
    sys.exit(main())
