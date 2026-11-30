"""
title: Anthropic API Integration
id: anthropic_new
author: Podden (https://github.com/Podden/)
github: https://github.com/Podden/openwebui_anthropic_api_manifold_pipe
original_author: Balaxxe (Updated by nbellochi)
version: 0.12.9
license: MIT
requirements: pydantic>=2.0.0, anthropic~=2.0, pillow-heif>=0.18.0
environment_variables:
    - ANTHROPIC_API_KEY (required)

Supports:
- Uses Anthropic Python SDK
- File API with Skills and Code Execution
- Fetch Claude Models from API Endpoint
- Tool Call Loop (call multiple Tools in the same response)
- web_search Tool
- web_fetch Tool (URL content retrieval)
- citations for web_search
- Streaming responses
- Prompt caching (server-side) compatible with Openwebui Memory and RAG System
- Prompt Caching of System Prompts, Messages- and Tools Array (controllable via Valve)
- Comprehensive error
- Image processing
- Web_Search Toggle Action
- Fine Grained Tool Streaming
- Extended Thinking Toggle Action
- Code Execution Tool
- Compaction
- Vision
- Tool Search (BM25/Regex)
- Native PDF Upload (visual PDF analysis with charts/images)
- Agent Skills (pptx, xlsx, docx, pdf and custom skills)
- Fast Mode for Opus 5.5 / 5 / 4.8
- Programmatic Tool Calling (tools callable from code execution)
- Server-side fallback on safety refusals

Changelog (older versions: CHANGELOG.md in the repository):
v0.12.9
- mimi rewrite intent gate (valve `TITO_INTENT_ENABLED`, default on, Mimi only): before the main call, one typed-decisions request (ladder OpenCode jev-1.14, OpenCode gemini-decision-1, OpenRouter typesafe/jev-1.14, google/gemini-decision-1, microsoft/microsoft-decision-1.1; 0.8 s per rung, 1.5 s total, fails open) asks whether she wants a message written or translated and in which language. English or Vietnamese adds a `<tito_intent/>` line and a short instruction to the per-turn block; an unclear case returns one canned clarifying question without calling Anthropic, and her answer (one `pick` question) re-runs her earlier message. Keys: `TITO_INTENT_OPENCODE_KEY` (empty = env `OPENCODE_API_KEY`), `TITO_INTENT_OPENROUTER_KEY`; `TITO_INTENT_SKIP`, `TITO_INTENT_THRESHOLDS`. One `[intent]` log line per turn, never message text. Tito unchanged.
- fix: `secrets` was not imported in the compiled artifact, so the 0.12.8 error-code path raised `NameError` instead of returning the coded message.

v0.12.8
- tito/mimi: every failure gets one traceable code `E<kind>-<4 hex>` (HTTP status, TO, NET, TRUNC, STRM, UNK), shown in the chat text, the Discord alert and the log line.

v0.12.7
- mimi profile thinking ON (effort low, hidden carrier).

v0.12.6
- Profile key `hide_thinking` (mimi): thinking stays on but is never shown; the finished block rides the invisible `[anthropic-hidden]` carrier and replays next turn. Tito unchanged.

v0.12.5
- mimi thinking back on (profile `thinking` True). Deploy only together with the open-webui build where `is_tito_model` covers mimi, which renders the reasoning block folded.

v0.12.4
- Profile key `thinking`: tito keeps extended thinking (unchanged); mimi runs with thinking off, so no reasoning `<details>` carrier reaches clients (Conduit showed it raw).

v0.12.3
- Tito output guard: paragraphs, lines and list items stay at 1 to 3 sentences (`MAX_SENTENCES` 3, unchanged) and now also get word caps, each sentence at most 25 words (`MAX_SENTENCE_WORDS`) and each paragraph, line or list item at most 45 words (`MAX_UNIT_WORDS`); all three count the same way: whitespace tokens, URLs and short quoted English lines (12 words or fewer) are not counted, and a quote that closes after `.`/`!`/`?` ends its sentence. The rule text the Haiku fixer sees asks for the same limits. Every other trigger is unchanged.

v0.12.2
- System split (N1) also matches each profile's memory heading (`snapshot_heading`; mimi = "NHỮNG ĐIỀU MIMI NHỚ VỀ BẠN", must match OWUI). Tito heading tried first, unchanged.

v0.12.1
- Mimi one-turn injections (first user turn of a chat only, same slot as the VN reminder, never logged): goose once per person (no earlier mimi chat; valve `MIMI_GOOSE_INJECT`), otherwise bear news for 1 in `MIMI_BEAR_RATE` chats (valve `MIMI_BEAR_INJECT`, default rate 10, 0 = off). Tito and other models unchanged.

v0.12.0
- Tito stack is per model: a profile table (`TITO_PROFILES`) keyed by OWUI model id. `tito` keeps today's values exactly. New model `mimi` (the Mimi companion) runs the same stack with its own budget caps (`MIMI_HARD_CAP_USD` 10 / `MIMI_SOFT_CAP_USD` 6), spend sum over its own messages only, its own reminder valve (`MIMI_VN_REMINDER`, default off), its own tools file (`MIMI_TOOLS_FILE`, falls back to `TITO_TOOLS_FILE`), its own Vietnamese texts, and no output guard and no TITO_DECIDE checks. Discord alerts use the profile label.

v0.11.9
- Tito decide: when the `TITO_DECIDE_KEY` valve is empty, the key is read from env `TITO_DECIDE_KEY` (e.g. a compose `.env`). Valve still wins.

v0.11.8
- Tito decide: casual_chat question rewritten (scenario + literal-listener reading in its own instructions); held-out AUC .99 Jev / .86 MSD on 12 labeled messages.

v0.11.7
- Tito decide: main model `~typesafe/jev-latest` (valve `TITO_DECIDE_MODEL`), fallback `microsoft/microsoft-decision-1.1-20261117` (valve `TITO_DECIDE_FALLBACK_MODEL`) asked only when the main call fails, within the same `TITO_DECIDE_TIMEOUT_MS` budget per flag; then the regex (casual_chat: none). Every question carries an `instructions` field. Input flags are judged as chat messages, the `pure_vn` output check as replies. Log source per flag is jev, msd, regex or none. The fourth input flag (story) is dropped.
v0.11.6
- Tito decide shadow: new input flag `casual_chat` (casual chat about his day or feelings vs. a request for information, advice or a decision; prompt has chat and ask examples; no regex fallback, MSD failure gives no score). New output check `pure_vn` on the visible reply (fully natural Vietnamese, English only for names, brands, short terms and URLs), started with the output guard and logged as one `[TITO] decide_out` line with the guard trigger. Valve `TITO_DECIDE_INJECT` (default off): when on, the input flags are awaited before the main call and the lines of MSD-scored flags above threshold are added as one block in the VN reminder slot. Log only otherwise; fails open.

v0.11.5
- Tito output guard: Vietnamese-only rule (rule 10: English kept only for names, brands, short terms, URLs and one short English line with its Vietnamese meaning), new trigger `english_sentence` (5+ consecutive English words with 2+ English function words, outside URLs, code, links and quotes of 12 words or fewer; common unaccented Vietnamese words break a run), list items judged one by one (over 3 sentences = long_paragraph), and multiple_questions ignores a short quoted English line.

v0.11.4
- Tito decide shadow (valve `TITO_DECIDE`, default off): per Tito turn, three flags (smart_consumer, needs_search, and a story flag) are scored with OpenRouter MSD-1 in parallel, started before the main stream and awaited after it. One `[TITO] decide` line is logged; the reply is never changed or delayed. Any error or timeout falls back to a Vietnamese keyword regex per flag. The key (`TITO_DECIDE_KEY`, encrypted at rest) and message text are never logged.

v0.11.3
- Tito per-turn VN reminder (valve `TITO_VN_REMINDER`, default empty = off): one extra text block appended to the last user message of the first request of each turn, after the prompt-cache breakpoints. It carries no cache_control, is removed before the next tool-loop iteration, and is never logged (only its length).

v0.11.2
- Tito output guard sends `thinking: {"type": "disabled"}` explicitly, since Haiku 5.5 thinks by default and that added latency and parse failures (thinking ate max_tokens).

v0.11.1
- Tito output guard (valve `TITO_OUTPUT_GUARD`, default on): after a Tito reply finishes, a cheap local pre-check looks for rule breaks (no final question, more than one question, "tôi", long dashes, tool/AI/sleep wording, a paragraph over three sentences). Only then is `claude-haiku-5-5` asked for the smallest fix. An edit that loses a number, URL or digit-bearing token is rejected. On an accepted edit the message is replaced once, keeping every `<details>` block, `[anthropic-hidden-...]` carrier and metadata marker byte-for-byte. Any error leaves the streamed reply untouched; non-Tito models never reach it.

v0.11.0
- Tito model (OWUI model id `tito`): fixed config (effort medium, adaptive thinking, Opus-5-5 advisor, web_search Fresno/10 uses, tool search off), a frozen tools array loaded from `TITO_TOOLS_FILE`, a Pacific-month budget gate (`TITO_HARD_CAP_USD` 22 / `TITO_SOFT_CAP_USD` 15, fail-open) and Vietnamese-only error mapping. Gated entirely on `__metadata__["model"]["id"] == "tito"`; every other model is byte-for-byte unchanged.

v0.10.2
- Logs carry no chat content or personal data at any level, DEBUG included. The [PAYLOAD] line replaces every string in messages, system and metadata with its length and a salted hash (`‹33c#8cf3e5f8›`); type, role, ids, tool names and cache_control stay readable, so prompt-cache drift is still traceable. Before, the system prompt (memories, user name, location) went out in full and message text clipped to 20 characters.
- Also gone from the logs: stream event bodies, tool arguments and results, web/tool search queries, bash commands, code execution / web search / advisor results, citations, file names (now file ids), extracted memories, refusal explanations, task responses (titles, tags), the CACHE-DIFF message dumps, and the API key in the DEBUG Valves dump.
- The anthropic SDK logger is capped at INFO: under GLOBAL_LOG_LEVEL=DEBUG it logged every request body in full. OpenWebUI's own DEBUG logs still contain chat content; keep GLOBAL_LOG_LEVEL at INFO or above in production.

v0.10.1
- OpenWebUI Tool Search with ENABLE_TOOL_SEARCH on: Claude's native tool search wins, and the `call_tool` dispatcher OpenWebUI 0.12.3 added is dropped along with `search_tools`. Before, `call_tool` reached the model pointing at a missing `search_tools`, and calling it ended the turn with its arguments shown as message text.
- ENABLE_TOOL_SEARCH off: OpenWebUI's Tool Search now runs as OpenWebUI designed it (manifest, `search_tools`, `call_tool`, which the pipe resolves in its own tool loop) instead of being replaced by Claude's tool search anyway. Both off: no tool search.

v0.10.0
- API version 2026-10-21 and anthropic SDK 2.x (requirement `anthropic~=2.0`; OpenWebUI upgrades it when it loads the pipe).
- temperature / top_p / top_k from model params are no longer sent. 2026-10-21 rejects them on every model, and with SDK 1.9+ they already failed with a TypeError on Haiku 4.5, Sonnet 4.5 and Opus 4.5.
- SDK 2.x authenticates with `Authorization: Bearer`. A custom ANTHROPIC_BASE_URL (proxy, gateway) also gets the key as `x-api-key` so gateways that read only that header keep working.
- Fast mode on Opus 5.5 is GA and goes out without the beta header; Opus 5 and Opus 4.8 keep it.
- /v1/models: `server_tools` gates the web search and code execution tools per model, `thinking.types` picks how a thinking-on-by-default model is switched off (disabled or between_tools).
- Web fetch switched off for the organization in the Claude Console: the turn retries once without the tool and shows a warning instead of failing with a 400.

"""

import re
import os
import base64
import traceback
import inspect
import hashlib
import secrets
from datetime import datetime
from collections.abc import Awaitable
import asyncio
import contextvars
import html
import json
import logging
import time
from dataclasses import dataclass, field
from urllib.parse import quote, unquote
from typing import Any, Callable, List, Union, Dict, Optional, Tuple
from pydantic import BaseModel, Field, field_validator
from anthropic import (
    APIStatusError,
    AsyncAnthropic,
    RateLimitError,
    APIConnectionError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    PermissionDeniedError,
    NotFoundError,
    OverloadedError,
    UnprocessableEntityError,
)

from typing import Literal
from fastapi import Request

logger = logging.getLogger(__name__)
# The SDK dumps every request body (messages, system prompt, metadata) at DEBUG;
# under GLOBAL_LOG_LEVEL=DEBUG that puts chat content into the server log.
logging.getLogger("anthropic").setLevel(logging.INFO)

# =============================================================================
# COMPILED REGEX PATTERNS
# Pre-compiled patterns for performance - avoids re-compiling on every call
# =============================================================================

# NOTE: Thinking blocks must NEVER be removed from assistant messages!
# Per Anthropic API docs:
# - During tool use loops: thinking blocks MUST be preserved unmodified in assistant content
# - Multi-turn: thinking blocks from prior turns CAN be omitted (API filters them),
#   but preserving them is preferred
# - The entire sequence of consecutive thinking blocks must match the original model output
# - signature field is critical and must be preserved exactly
# - Interleaved thinking (Claude 4): thinking blocks can appear BETWEEN tool calls
# Previously PATTERN_THINKING_BLOCK was defined here but never used - removed as dead code.

# Patterns to extract memories injected by the OpenWebUI Memory System into the
# system prompt. Both forms are volatile: OpenWebUI re-retrieves and re-ranks the
# memories per request, so leaving them in `system` reports back from the API as
# cache_miss_reason=system_changed on every single turn. They are relocated to the
# last user message instead, which sits behind the cached prefix.
#
# Legacy form: everything after "\nUser Context:\n" to end of string.
PATTERN_USER_CONTEXT = re.compile(r"\nUser Context:\n(.*)$", flags=re.DOTALL)
# Current form (utils/memory.py): a <memory_context> element, appended or
# prepended to the system message depending on OpenWebUI version.
PATTERN_MEMORY_CONTEXT = re.compile(
    r"<memory_context>(.*?)</memory_context>", flags=re.DOTALL
)

# Header the relocated memories are prefixed with when they are appended to the
# last user message. Single source of truth: the injector writes it and
# _cache_last_stable_message recognises it to keep the breakpoint off a message
# carrying volatile content. If the two ever drift apart, the memories land
# inside the cached prefix and every turn pays a rewrite of the whole history.
MEMORY_CONTEXT_APPENDIX_HEADER = (
    "\n\n---\n**IMPORTANT:** The following is NOT part of the user's message, "
    "but context from a memory system to help answer the user's questions:\n\n"
)

PATTERN_EMPTY_CONTEXT = re.compile(r"<context>\s*</context>", flags=re.DOTALL)

# Pattern to find remaining source tags (for checking if all were removed)
PATTERN_SOURCE_TAGS = re.compile(r"<source[^>]*>.*?</source>", flags=re.DOTALL)

# RAG message detection: matches "### Task:...<context>...</context>" blocks
PATTERN_RAG_MESSAGE = re.compile(r"### Task:.*?<context>.*?</context>", re.DOTALL)

# Pattern to strip OpenWebUI <details type="tool_calls"> blocks from conversation history.
# These are UI-rendering artifacts that cause Claude 4.6 models to pattern-match and
# generate fake tool call HTML instead of making actual API tool_use calls.
# NOTE: negative lookahead excludes our persisted server-tool carrier blocks
# (which also use type="tool_calls" so OpenWebUI's Svelte parser groups them
# with adjacent <details type="reasoning"> / <details type="code_interpreter">).
# Those carriers are identified by data-payload-b64 and processed separately.
PATTERN_TOOL_CALLS_DETAILS = re.compile(
    r'\n?<details type="tool_calls"(?![^>]*data-payload-b64=)[^>]*>.*?</details>\n?',
    flags=re.DOTALL,
)

# Pattern to MATCH (not strip) <details type="tool_calls"> blocks for structured
# reconstruction into tool_use/tool_result Claude API blocks on replay.
# Group 1 captures the attributes string (id, name, arguments, result, done, error).
# Attribute values are html.escape()'d JSON — no raw '"' inside — so a simple
# `(\w+)="([^"]*)"` attribute parser is safe.
# Negative lookahead mirrors PATTERN_TOOL_CALLS_DETAILS so server-tool carriers
# don't get pulled into the client-side tool_use reconstruction path.
PATTERN_TOOL_CALLS_BLOCK = re.compile(
    r'\n?<details type="tool_calls"(?![^>]*data-payload-b64=)([^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)
PATTERN_TOOL_CALLS_ATTRS = re.compile(r'(\w+)="([^"]*)"')

# Pattern to MATCH <details type="reasoning"> blocks for reconstruction into
# structured Claude API ``thinking`` blocks on replay. Group 1 captures the
# attribute string (for signature extraction), group 2 captures the body
# (between </summary> and </details>) where each line is prefixed with "> ".
# The signature is stored as ``data-signature="..."`` (html.escape'd) and
# must be html.unescape'd before being sent back to the API byte-exact.
PATTERN_REASONING_BLOCK = re.compile(
    r'\n?<details type="reasoning"([^>]*)>\s*<summary>[^<]*</summary>\s*(.*?)\s*</details>\n?',
    flags=re.DOTALL,
)
# Matches a quoted-line body: strips the leading "> " prefix per line.
PATTERN_REASONING_QUOTED_LINE = re.compile(r'^>\s?', flags=re.MULTILINE)

# Patterns to MATCH persisted server-tool carrier blocks for round-trip
# reconstruction into structured Claude API blocks.
#
# CARRIER FORMAT: <details type="tool_calls" data-block-kind="server_tool_use|server_tool_result" data-payload-b64="...">
#
# type="tool_calls" is critical: OpenWebUI's Svelte parser
# (GROUPABLE_DETAIL_TYPES = {'tool_calls','reasoning','code_interpreter'})
# only merges consecutive <details> into the single "Exploring/Explored"
# bubble when all siblings use one of those three types. Using a custom type
# like "server_tool_use" placed BETWEEN reasoning and code_interpreter blocks
# breaks the group and renders as three separate collapsibles.
#
# data-block-kind disambiguates server-tool carriers from regular OpenWebUI
# tool_calls UI blocks (which we still want to strip via
# PATTERN_TOOL_CALLS_DETAILS above).
#
# The opaque block payload (id, name, input for server_tool_use;
# tool_use_id + content array for *_tool_result) is stored as a base64-encoded
# JSON blob in ``data-payload-b64`` for byte-exact round-trip — preserving
# thinking-block ordering (otherwise: 400 "thinking blocks cannot be modified")
# and prompt-cache prefix stability.
PATTERN_SERVER_TOOL_USE_BLOCK = re.compile(
    r'\n?<details type="tool_calls"([^>]*?data-block-kind="server_tool_use"[^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)
PATTERN_SERVER_TOOL_RESULT_BLOCK = re.compile(
    r'\n?<details type="tool_calls"([^>]*?data-block-kind="server_tool_result"[^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)
# Generic data-* attribute extractor for server-tool block attrs.
PATTERN_DATA_ATTR = re.compile(r'data-([\w-]+)="([^"]*)"')

# Invisible carrier for content blocks the user hid via HIDE_BLOCKS. A markdown
# link reference definition renders as nothing at all (the tokenizer folds it
# into the link table and emits no token), while still round-tripping the
# base64 API payload through OpenWebUI storage. Anchored to line starts because
# that is the only position where markdown treats it as a definition.
PATTERN_HIDDEN_BLOCK = re.compile(
    r"^[ ]{0,3}\[anthropic-hidden[^\]]*\]:[ ]*#([A-Za-z0-9+/=]+)[ ]*$\n?",
    flags=re.MULTILINE,
)

# Which block concepts the *current* request's user hid via UserValves.HIDE_BLOCKS.
# A ContextVar rather than an attribute on the Pipe instance: OpenWebUI keeps one
# Pipe object for all users, so an attribute would leak one user's preference into
# a concurrently streaming request. Formatters are reached through a long call
# chain that has no request context, and threading one through every block
# formatter for a display preference is not worth the churn.
HIDDEN_BLOCKS: contextvars.ContextVar[frozenset] = contextvars.ContextVar(
    "anthropic_pipe_hidden_blocks", default=frozenset()
)

# Tools that must never carry `defer_loading`, split by who owns them.
#
# Anthropic server tools are executed inside the API and are addressed by
# `type`, not by a schema we send; deferring them is meaningless. The two
# tool_search tools are worse than meaningless -- deferring the tool that
# resolves deferred tools is circular. OpenWebUI's own builtins are listed so a
# default install never pays a tool_search round trip for them.
#
# Kept as a module constant so the UserValves default and the multiselect
# options below cannot drift apart.
ANTHROPIC_SERVER_TOOL_NAMES = [
    "web_search",
    "web_fetch",
    "code_execution",
    "bash_code_execution",
    "text_editor_code_execution",
    "tool_search_tool_regex",
    "tool_search_tool_bm25",
    "advisor",
    "mcp_toolset",
    "memory",
    "bash",
    "str_replace_based_edit_tool",
    "computer",
]

OPENWEBUI_BUILTIN_TOOL_NAMES = [
    "add_memory", "ask_user", "calculate_timestamp", "create_automation",
    "create_calendar_event", "create_tasks", "delegate_task",
    "delete_automation", "delete_calendar_event", "delete_memory",
    "edit_image", "execute_code", "fetch_url", "generate_image",
    "get_current_timestamp", "grep_chat_files", "grep_knowledge_files",
    "list_automations", "list_chat_files", "list_knowledge",
    "list_knowledge_bases", "list_memories", "list_memory_paths",
    "notify", "query_chat_files", "query_knowledge_bases",
    "query_knowledge_files", "read_memory_path", "replace_memory_content",
    "replace_note_content", "search_calendar_events",
    "search_channel_messages", "search_channels", "search_chats",
    "search_knowledge_bases", "search_knowledge_files", "search_memories",
    "search_notes", "search_web", "timer", "toggle_automation",
    "update_automation", "update_calendar_event", "update_memory",
    "update_task", "view_channel_message", "view_channel_thread",
    "view_chat", "view_file", "view_knowledge_file", "view_note",
    "view_skill", "read_skill_file", "create_skill", "update_skill_files",
    "write_note",
    # Open Terminal / kb tools
    "kb_exec",
    "display_file", "get_process_status", "glob_search", "grep_search",
    "kill_process", "list_files", "list_processes", "read_file",
    "replace_file_content", "run_command", "send_process_input",
    "write_file",
]

DEFAULT_TOOL_SEARCH_EXCLUDE_TOOLS = (
    ANTHROPIC_SERVER_TOOL_NAMES + OPENWEBUI_BUILTIN_TOOL_NAMES
)

# OpenWebUI >= 0.12 Tool Search (open_webui/utils/tool_search.py): its
# search tool, its `call_tool` dispatcher (0.12.3+) and the `<available_tools>`
# manifest it appends to the system prompt. Replaced by Claude's native tool
# search while ENABLE_TOOL_SEARCH is on, see request/tools.py.
OWUI_SEARCH_TOOL_NAME = "search_tools"
OWUI_CALL_TOOL_NAME = "call_tool"
OWUI_TOOL_MANIFEST_RE = re.compile(r"\n?<available_tools>\n.*?</available_tools>", re.DOTALL)


def normalize_tool_name_list(value: Any) -> set[str]:
    """Flatten a tool-name valve into a set of bare names.

    Accepts what the valve actually contains rather than what its type says.
    OpenWebUI renders a `List[str]` without a multiselect hint as a single
    comma-joined text field, and versions of this pipe before 0.9.28 shipped the
    default as one multi-line blob string inside a one-element list -- so stored
    values in the wild are any of: a proper list, a comma-separated string, or a
    list holding one comma-separated string. Membership tests against the raw
    value silently fail on the last two, which is how every excluded tool ended
    up deferred anyway.
    """
    if value is None:
        return set()
    items = value if isinstance(value, (list, tuple, set)) else [value]
    return {
        name.strip()
        for item in items
        for name in str(item).split(",")
        if name.strip()
    }

# True while serving an OpenWebUI sub-agent run (request.state.internal). The
# response is then not read by a human but pasted verbatim into the PARENT
# agent's context, so every decoration is pure token cost there: collapsibles
# carry markup a human never sees, and the invisible base64 carriers exist only
# to rebuild API blocks on a later turn -- which cannot happen, because a
# sub-agent run is a single request (its iteration cap is the in-request tool
# loop, not a multi-turn conversation). Same ContextVar reasoning as
# HIDDEN_BLOCKS: one Pipe object serves concurrent requests.
SLIM_OUTPUT: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "anthropic_pipe_slim_output", default=False
)

# Human-in-the-loop tool approval (OpenWebUI 0.11.1+). OpenWebUI enforces its own
# approval gate inside `utils/middleware.py`, which only covers ITS tool loop --
# a manifold that runs its own loop bypasses the gate entirely. We re-implement
# it at the single point where a tool coroutine is actually awaited.
#
# Holds `(mode, event_call)` for the current request: `mode` is
# `__metadata__["params"]["tool_approval_mode"]` ("full" = run freely, "ask" =
# confirm each call), `event_call` is OpenWebUI's blocking `__event_call__`.
# Same ContextVar reasoning as HIDDEN_BLOCKS: one Pipe object serves concurrent
# requests, so this must not live on `self`.
TOOL_APPROVAL: contextvars.ContextVar[tuple] = contextvars.ContextVar(
    "anthropic_pipe_tool_approval", default=("full", None)
)

# Pattern to strip OpenWebUI <details type="code_interpreter"> blocks from conversation history.
PATTERN_CODE_INTERPRETER_DETAILS = re.compile(
    r'\n?<details type="code_interpreter"[^>]*>.*?</details>\n?',
    flags=re.DOTALL,
)

# Pattern to strip debug-only cache trace blocks from assistant replay.
# These blocks are written to OpenWebUI message content for post-mortem analysis,
# but they were never part of Anthropic's assistant response and must not be sent
# back on the next turn (otherwise the trace feature breaks the very cache it
# diagnoses).
PATTERN_CACHE_TRACE_DETAILS = re.compile(
    r'\n*<details type="cache-trace"[^>]*>.*?</details>\n*',
    flags=re.DOTALL,
)

# Pattern to extract compaction blocks from assistant messages for API reconstruction.
PATTERN_COMPACTION_DETAILS = re.compile(
    r'<details type="compaction"[^>]*>\s*<summary>[^<]*</summary>\s*(.*?)\s*</details>',
    flags=re.DOTALL,
)

# Pattern to detect base64 image data URIs embedded in a client tool's raw
# result string (e.g. a file-reading tool returning a PNG/JPEG). Used to
# convert them into real Anthropic image blocks instead of raw base64 TEXT.
PATTERN_TOOL_RESULT_DATA_IMAGE = re.compile(
    r"data:image/(?P<mime>jpeg|png|gif|webp);base64,(?P<data>[A-Za-z0-9+/]+=*)"
)

# Patterns used to reduce a task request to plain prose. Task requests
# (title/tag/follow-up generation, and OpenWebUI's memory background review)
# are one-shot: nothing is replayed, so every collapsible, carrier and inline
# marker in the transcript is pure noise that the task model has to pay for and
# reason around. The memory reviewer is the worst case — it truncates each
# message to 1600 characters, so a cache-diagnostics dump can crowd out the
# actual conversation it is supposed to review.
PATTERN_ANY_DETAILS = re.compile(r"\n?<details[^>]*>.*?</details>\n?", flags=re.DOTALL)
PATTERN_INLINE_METADATA_MARKER = re.compile(r"[ ]?\[\]\(anthropic:[^)]*\)[ ]?")
# Removing a marker or carrier leaves the line it sat on whitespace-only, which
# the blank-line collapse below would otherwise treat as content.
PATTERN_TRAILING_SPACES = re.compile(r"[ \t]+$", flags=re.MULTILINE)
PATTERN_EXCESS_BLANK_LINES = re.compile(r"\n{3,}")

# Note: Some patterns are compiled dynamically at runtime because they depend
# on user-provided data (filenames). See:
#   - _remove_specific_sources_from_rag_message() - dynamic filename pattern

# =============================================================================
# IMPORTS
# =============================================================================

# =============================================================================
# SECRET VALVE ENCRYPTION
# =============================================================================
# OpenWebUI can encrypt valves at rest itself since 0.10.0, but only when
# ENABLE_VALVE_ENCRYPTION is set -- it defaults to False (see
# open_webui/env.py and open_webui/utils/valves.py). On a default install of any
# version the API key therefore sits in the functions table in plaintext, which
# is what this covers.
#
# The key derivation below matches OpenWebUI's own (_fernet in utils/valves.py)
# on purpose, so both layers behave identically where they overlap. With their
# flag on, the value ends up encrypted twice, which is harmless. Every step here
# is a no-op for values that are not encrypted, so existing plaintext valves
# keep working and nothing has to be migrated.
try:
    from cryptography.fernet import Fernet, InvalidToken

    VALVE_ENCRYPTION_AVAILABLE = True
except ImportError:
    Fernet = None
    InvalidToken = Exception
    VALVE_ENCRYPTION_AVAILABLE = False

from pydantic_core import core_schema

ENCRYPTED_VALVE_PREFIX = "encrypted:"

try:
    from open_webui.env import VERSION as OPENWEBUI_VERSION
except Exception:
    OPENWEBUI_VERSION = "unknown"


def _owui_version_below(target: tuple) -> bool:
    """True when the running OpenWebUI is older than `target`; False if unknown."""
    try:
        parts = tuple(int(p) for p in str(OPENWEBUI_VERSION).split("-")[0].split(".")[:3])
    except ValueError:
        return False
    return parts < target


# OpenWebUI < 0.10 defaults function_calling to the prompt-based mode, which
# bypasses the pipe's own tool loop. Since 0.10 an unset value means native.
try:
    from open_webui.models.models import Models, ModelForm

    MODELS_AVAILABLE = True
except ImportError:
    Models = None
    ModelForm = None
    MODELS_AVAILABLE = False

# Whether OpenWebUI encrypts valves at rest itself. Checked instead of comparing
# version numbers: the constant only exists from 0.10.0, and it reflects the
# actual ENABLE_VALVE_ENCRYPTION setting rather than what the release could do.
# Missing (older releases) or False means the key would land in the DB in
# plaintext, so the pipe encrypts it itself.
try:
    from open_webui.env import ENABLE_VALVE_ENCRYPTION as OPENWEBUI_ENCRYPTS_VALVES
except Exception:
    OPENWEBUI_ENCRYPTS_VALVES = False


def _valve_encryption_key() -> Optional[bytes]:
    """Fernet key from WEBUI_SECRET_KEY, derived the same way OpenWebUI does it.

    Returns None when encryption is unavailable or no secret is configured; the
    callers then pass values through unchanged rather than failing.
    """
    if not VALVE_ENCRYPTION_AVAILABLE:
        return None
    secret = os.environ.get("WEBUI_SECRET_KEY", "").strip()
    if not secret:
        return None
    # A 44-char secret may already be a valid Fernet key; use it directly.
    if len(secret) == 44:
        try:
            Fernet(secret.encode())
            return secret.encode()
        except Exception:
            pass
    return base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())


def encrypt_valve_secret(value: str) -> str:
    """Encrypt a valve value. Idempotent, and a no-op without a secret key.

    Skipped when OpenWebUI encrypts valves itself -- doing it twice with the
    same cipher and the same key buys nothing and only adds a way to fail.

    Idempotency is load-bearing: OpenWebUI re-validates the whole Valves model
    every time an admin saves the valve page, so an already-encrypted value is
    handed back in. Encrypting it again each save would nest the ciphertext.
    """
    if not value or value.startswith(ENCRYPTED_VALVE_PREFIX):
        return value
    if OPENWEBUI_ENCRYPTS_VALVES:
        return value
    key = _valve_encryption_key()
    if not key:
        return value
    try:
        return ENCRYPTED_VALVE_PREFIX + Fernet(key).encrypt(value.encode()).decode()
    except Exception as e:
        logger.warning(f"Could not encrypt valve value, storing as-is: {e}")
        return value


def decrypt_valve_secret(value: Any) -> str:
    """Return the plaintext behind a valve value.

    Values without the marker prefix are returned unchanged, which covers
    plaintext valves from installs that predate this, defaults, and setups
    without WEBUI_SECRET_KEY.

    Deliberately not gated on OPENWEBUI_ENCRYPTS_VALVES: a key encrypted while
    that flag was off must stay readable after an admin turns it on.
    """
    text = str(value or "")
    if not text.startswith(ENCRYPTED_VALVE_PREFIX):
        return text
    token = text[len(ENCRYPTED_VALVE_PREFIX) :]
    key = _valve_encryption_key()
    if not key:
        raise ValueError(
            "Stored API key is encrypted but WEBUI_SECRET_KEY is not available. "
            "Restore the original secret key, or re-enter the API key in the valves."
        )
    try:
        return Fernet(key).decrypt(token.encode()).decode()
    except InvalidToken as e:
        raise ValueError(
            "Stored API key could not be decrypted -- WEBUI_SECRET_KEY appears to "
            "have changed. Re-enter the API key in the valves."
        ) from e


class EncryptedStr(str):
    """Valve field type that keeps its value encrypted at rest.

    OpenWebUI persists `Valves(**form_data).model_dump()`, so the value the
    validator returns is what reaches the database.
    """

    @classmethod
    def _validate(cls, value: Any) -> "EncryptedStr":
        return cls(encrypt_valve_secret(str(value or "")))

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        return core_schema.no_info_after_validator_function(
            cls._validate, core_schema.str_schema()
        )


# Import OpenWebUI builtin tools helper
try:
    from open_webui.utils.tools import get_builtin_tools

    BUILTIN_TOOLS_AVAILABLE = True
except ImportError:
    get_builtin_tools = None
    BUILTIN_TOOLS_AVAILABLE = False

# Import process_tool_result for Rich UI (HTMLResponse, embeds, files)
try:
    from open_webui.utils.middleware import process_tool_result

    PROCESS_TOOL_RESULT_AVAILABLE = True
except ImportError:
    process_tool_result = None
    PROCESS_TOOL_RESULT_AVAILABLE = False

# Import OpenWebUI Files and Storage for PDF native upload
try:
    from open_webui.models.files import Files
    from open_webui.storage.provider import Storage
    from pathlib import Path

    FILES_AVAILABLE = True
except ImportError:
    Files = None
    Storage = None
    Path = None
    FILES_AVAILABLE = False

# Import OpenWebUI Chats for persisting usage to chat_message table (0.9.0+ analytics)
try:
    from open_webui.models.chats import Chats

    CHATS_AVAILABLE = True
except ImportError:
    Chats = None
    CHATS_AVAILABLE = False

# Import Pillow for downscaling images embedded in client tool results.
# Optional: degrade gracefully (send original image / skip resize) if absent.
try:
    from PIL import Image as PILImage

    PIL_AVAILABLE = True
except Exception:
    PILImage = None
    PIL_AVAILABLE = False

@dataclass
class PipeRenderStrategy:
    """Per-request rendering strategy toggles (no shared state across users)."""

    stream_reasoning_live: bool = True
    stream_code_execution_live: bool = False
    stream_tool_results_live: bool = False


# BEGIN GENERATED SECTION: anthropic_pipe.response.state
from dataclasses import dataclass, field


@dataclass
class TextState:
    chunk: str = ""
    chunk_count: int = 0
    current_search_query: str = ""
    citation_counter: int = 0
    pending_citation_markers: list[int] = field(default_factory=list)

    def reset_for_iteration(self) -> None:
        self.chunk = ""
        self.chunk_count = 0
        self.current_search_query = ""
        self.citation_counter = 0
        self.pending_citation_markers = []

    def reset_for_retry(self) -> None:
        self.reset_for_iteration()


@dataclass
class ThinkingState:
    is_active: bool = False
    message: str = ""
    signature: str = ""
    start_time: Optional[float] = None
    stream_start_idx: int = -1
    last_block: str = ""

    def reset_for_retry(self) -> None:
        self.message = ""
        self.signature = ""
        self.start_time = None
        self.stream_start_idx = -1
        self.last_block = ""


@dataclass
class CompactionState:
    content: str = ""
    last_block: str = ""


@dataclass
class ToolUseState:
    current_block_type: Optional[str] = None
    tools_buffer: str = ""
    input_buffer: str = ""
    tool_id_at_start: str = ""
    tool_name_at_start: str = ""
    running_tasks: list[Any] = field(default_factory=list)
    progress_blocks: dict[str, str] = field(default_factory=dict)
    api_passthrough: bool = False
    # Tool calls the caller has to execute itself: tools that arrived in
    # body.tools with no callable attached. Kept in OpenAI shape so a
    # non-streaming response can hand them back as `tool_calls` instead of
    # dumping the arguments into the message text.
    passthrough_calls: list[dict[str, Any]] = field(default_factory=list)
    # Text as it stood before the first passthrough call appended its arguments.
    # None means no passthrough call happened in this turn.
    text_before_passthrough: Optional[str] = None

    def reset_for_iteration(self) -> None:
        self.running_tasks = []
        self.progress_blocks = {}
        self.api_passthrough = False
        # `passthrough_calls` deliberately survives: it is the turn's result,
        # not per-iteration bookkeeping, and is read after the loop ends.


@dataclass
class ServerToolState:
    active_name: Optional[str] = None
    active_id: Optional[str] = None
    input_buffer: str = ""
    use_carriers: dict[str, dict[str, Any]] = field(default_factory=dict)

    text_editor_file_content: str = ""
    text_editor_file_path: str = ""
    text_editor_command: str = ""
    bash_command: str = ""
    code_execution_code: str = ""

    in_code_execution: bool = False
    is_web_filtering: bool = False
    has_user_tools: bool = False
    had_web_tools: bool = False
    tool_calls_info: list[dict[str, Any]] = field(default_factory=list)
    stream_start_idx: int = -1
    last_block: str = ""
    current_code: str = ""
    current_lang: str = "python"
    start_time: float = 0.0
    last_code_language: str = "bash"
    last_code_content: str = ""
    has_explicit_code_execution: bool = False

    def end_code_execution(self) -> None:
        self.in_code_execution = False
        self.is_web_filtering = False
        self.has_user_tools = False
        self.had_web_tools = False
        self.tool_calls_info = []
        self.stream_start_idx = -1

    def reset_for_retry(self) -> None:
        self.active_name = None
        self.active_id = None
        self.input_buffer = ""
        self.text_editor_file_content = ""
        self.text_editor_file_path = ""
        self.text_editor_command = ""
        self.bash_command = ""
        self.code_execution_code = ""
        self.current_code = ""
        self.last_block = ""
        self.last_code_content = ""
        self.end_code_execution()


@dataclass
class StreamState:

    text: TextState = field(default_factory=TextState)
    thinking: ThinkingState = field(default_factory=ThinkingState)
    compaction: CompactionState = field(default_factory=CompactionState)
    tool_use: ToolUseState = field(default_factory=ToolUseState)
    server_tool: ServerToolState = field(default_factory=ServerToolState)

    def reset_current_block(self) -> None:
        self.tool_use.current_block_type = None
# END GENERATED SECTION: anthropic_pipe.response.state

@dataclass
class PipeRequestContext:
    """Request-scoped helpers and stream state — the single object handlers receive.

    Handlers take ``(event, ctx)`` and reach everything through here instead of
    accepting a pile of keyword arguments and returning dicts the caller has to
    unpack back into locals. Mutable per-block state lives on ``state``; the
    request-scoped dependencies below are populated by ``pipe()`` once auth and
    tool resolution are done.
    """

    pipe: Any
    event_emitter: Callable[[Dict[str, Any]], Awaitable[None]]
    render_strategy: PipeRenderStrategy = field(default_factory=PipeRenderStrategy)
    final_message: list[str] = field(default_factory=list)
    state: StreamState = field(default_factory=StreamState)
    # Correlation id for one `pipe()` invocation. Logged on every lifecycle line
    # so interleaved runs — retries, concurrent turns, two runs writing into the
    # same OpenWebUI message — can be told apart in the container log.
    run_id: str = field(default_factory=lambda: os.urandom(4).hex())
    # Tito timing marks (monotonic seconds), read once by _tito_log_timing.
    timing: dict = field(default_factory=dict)

    # Populated by pipe() after auth/tool setup; handlers read them via ctx.
    # `status` is a StatusEmitter, typed loosely because its class is compiled
    # into a generated section further down this file.
    status: Any = None
    user: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    tools: Optional[Dict[str, Any]] = None
    builtin_tools: Dict[str, Any] = field(default_factory=dict)
    api_tool_names: List[str] = field(default_factory=list)
    api_key: str = ""

    async def emit_event(self, event: dict) -> None:
        """Forward an event to the pipe's event emitter."""
        await self.pipe.emit_event(event, self.event_emitter)

    async def emit_delta(self, content: str) -> None:
        """Emit a streaming content delta and append it to the accumulated message."""
        if content and "first_text" not in self.timing:
            self.timing["first_text"] = time.monotonic()
        await self.emit_event({"type": "message", "data": {"content": content}})
        self.final_message.append(content)

    async def emit_block(self, block: str) -> None:
        """Emit a rendered block, guaranteeing it starts on its own line.

        Separating a block from preceding prose is the block's job, not the text
        handler's. Text content_blocks are arbitrary fragments — Anthropic splits
        them mid-table, mid-list and mid-bold around citations — so a newline added
        when a text block *ends* lands inside markdown constructs and breaks them.
        Same rule as `_append_block_to_text`, applied on the streaming delta path.
        """
        if (
            block
            and self.final_message
            and not self.text().endswith(("\n", "\r"))
            and not block.startswith(("\n", "\r"))
        ):
            block = "\n" + block
        await self.emit_delta(block)

    async def emit_replace(self, content: str) -> None:
        """Emit a full-content replace event and reset the accumulated message to it."""
        await self.emit_event({"type": "replace", "data": {"content": content}})
        self.final_message.clear()
        self.final_message.append(content)

    async def update_content_block(self, old_block: str, new_block: str) -> None:
        """Replace old_block in accumulated content with new_block, preserving surrounding text."""
        if not old_block and not new_block:
            # Slim (sub-agent) output formats every collapsible to "". Without
            # this the fall-through below would append nothing and still emit a
            # full replace per block lifecycle event.
            return
        if old_block:
            text = self.text()
            idx = text.find(old_block)
            if idx != -1:
                text = text[:idx] + new_block + text[idx + len(old_block):]
                await self.emit_replace(text)
                return
        # First emit or old block not found — append and replace with full text
        text = self.pipe._append_block_to_text(self.text(), new_block)
        await self.emit_replace(text)

    def text(self) -> str:
        """Return the accumulated message content as a single string."""
        return "".join(self.final_message)


# Generated sections are filled in place by helpers/build_anthropic_pipe.py.
# Their ORDER here is the order in the compiled artifact, and it is load-bearing:
# the build strips `from __future__ import annotations`, so a name must already
# exist when a later section annotates against it. Handlers and registry sit
# below PipeRequestContext because they annotate `ctx: PipeRequestContext`.

# BEGIN GENERATED SECTION: anthropic_pipe.request_payload
async def create_request_payload(
    pipe,
    body: Dict,
    __metadata__: dict[str, Any],
    __user__: Dict[str, Any],
    __tools__: Optional[Dict[str, Dict[str, Any]]],
    __event_emitter__: Callable[[Dict[str, Any]], Awaitable[None]],
    __files__: Optional[List[Dict[str, Any]]] = None,
) -> tuple[dict, dict, List[str], List[str]]:

    status = StatusEmitter(__event_emitter__)

    # Tito (SPEC D1/D3): gated on the OWUI model id in metadata, never on the
    # (already-rewritten) body model. Keys covered by TITO_CONFIG override the
    # matching valves; everything else falls through untouched.
    _is_tito_fn = getattr(pipe, "_is_tito", None)
    is_tito = bool(_is_tito_fn is not None and _is_tito_fn(__metadata__))
    _tito_cfg = {}
    if is_tito:
        _tito_cfg_fn = getattr(pipe, "_tito_config", None)
        _tito_cfg = _tito_cfg_fn() if callable(_tito_cfg_fn) else (_tito_cfg_fn or {})

    ## General payload creation
    actual_model_name = body["model"].split("/")[-1]
    model_info = pipe.get_model_info(actual_model_name)
    max_tokens_limit = model_info["max_tokens"]
    requested_max_tokens = body.get("max_tokens", max_tokens_limit)
    max_tokens = min(requested_max_tokens, max_tokens_limit)
    payload: dict[str, Any] = {
        "model": actual_model_name,
        "max_tokens": max_tokens,
        "stream": body.get("stream", True),
        "metadata": body.get("metadata", {}),
    }
    # temperature / top_p / top_k from OpenWebUI's model params are dropped on
    # purpose: API version 2026-10-21 answers them with a 400 on every model,
    # and anthropic SDK 2.x no longer accepts them as arguments.

    # Add data residency if set to US (1.1x token cost)
    if pipe.valves.DATA_RESIDENCY == "us":
        payload["inference_geo"] = "us"

    # Add Fast Mode if enabled and model supports it (Opus 4.8 / Opus 5).
    # Two ways in: the admin valve turns it on for every request, the toggle
    # filter turns it on for a single message. Fast mode is a per-request
    # trade (latency against depth), so the per-message switch is the one
    # people actually want -- OR them rather than letting the valve win.
    fast_requested = pipe.valves.ENABLE_FAST_MODE or (__metadata__ or {}).get(
        "anthropic_fast", False
    )
    if fast_requested and model_info.get("supports_fast_mode", False):
        payload["speed"] = "fast"
        logger.debug("Fast Mode enabled for this request")
        
    # Handle "Effort" parameter (maps from OpenWebUI's reasoning_effort or user valves)
    # Effort works differently based on model capabilities
    effort_config = None
    effective_effort = None

    if model_info["supports_effort"]:
        # Clamp an effort value to what the current model supports.
        #   xhigh -> high if the model doesn't advertise xhigh (Opus 4.7 only)
        #   max   -> high if the model doesn't advertise max   (Opus 4.7/4.6, Sonnet 4.6)
        def _clamp_effort(value: str) -> str:
            if value == "xhigh" and not model_info.get("supports_effort_xhigh"):
                return "high"
            if value == "max" and not model_info.get("supports_effort_max"):
                return "high"
            return value

        body_effort = body.get("reasoning_effort")
        if is_tito:
            # Tito: reasoning_effort is ignored; effort is pinned to TITO_CONFIG,
            # unless the profile pins its own (mimi: "low", Tony 2026-11-23).
            _pf = getattr(pipe, "_tito_profile", None)
            _pe = ((_pf(__metadata__) if callable(_pf) else None) or {}).get("effort")
            effective_effort = str(_pe or _tito_cfg.get("effort") or "medium")
        elif body_effort in ("low", "medium", "high", "xhigh", "max"):
            effective_effort = _clamp_effort(body_effort)
        else:
            effective_effort = _clamp_effort(__user__["valves"].EFFORT)

        effort_config = {"effort": effective_effort}
        logger.debug(f"Effort level set to: {effective_effort}")

    # Handle Thinking
    _tito_profile_fn = getattr(pipe, "_tito_profile", None)
    _tito_prof = (_tito_profile_fn(__metadata__) if (is_tito and callable(_tito_profile_fn)) else None) or {}
    enable_thinking = (
        bool(_tito_prof.get("thinking", True))
        if is_tito
        else (
            __user__["valves"].ENABLE_THINKING
            or __metadata__.get("anthropic_thinking", False)
        )
    )
    if not enable_thinking and model_info.get("thinking_always_on"):
        # Opus 5.5 400s on thinking:{"type":"disabled"}; effort is the only
        # knob, so "thinking off" becomes the cheapest effort instead.
        if effort_config is not None:
            logger.debug(
                f"Thinking can't be disabled on {actual_model_name}: "
                f"effort '{effective_effort}' -> 'low'"
            )
            effective_effort = "low"
            effort_config = {"effort": "low"}
        enable_thinking = True
    if enable_thinking and model_info["supports_thinking"]:
        # Tito: thinking is pinned to adaptive (no display key, no budget_tokens).
        if is_tito:
            thinking_config = dict(_tito_cfg.get("thinking") or {"type": "adaptive"})
        # Opus 4.6 (supports adaptive thinking) uses effort as the control
        elif model_info["supports_adaptive_thinking"]:
            thinking_config = {"type": "adaptive"}
        else:
            user_budget = __user__["valves"].THINKING_BUDGET_TOKENS
            max_tokens = min(
                body.get("max_tokens", model_info["max_tokens"]),
                model_info["max_tokens"],
            )
            context_limit = model_info.get("context_length", 200000)

            # For Claude 4 models with interleaved thinking+tools, allow up to context window
            if model_info.get("supports_thinking") and model_info.get(
                "supports_programmatic_calling"
            ):
                thinking_budget = min(user_budget, context_limit)
            else:
                # budget_tokens must be < max_tokens
                thinking_budget = (
                    min(user_budget, max_tokens - 1) if max_tokens > 1 else 1
                )
            thinking_config = {
                "type": "enabled",
                "budget_tokens": thinking_budget,
            }
            logger.debug(
                f"Using manual thinking with budget_tokens: {thinking_budget}, effort: {effective_effort}"
            )

        thinking_display = __user__["valves"].THINKING_DISPLAY
        if not is_tito and thinking_display in ("omitted", "summarized", "updates"):
            thinking_config["display"] = thinking_display

        # Replayed thinking blocks are bound to the request prefix (system,
        # tools, earlier messages) on Fable 5.1 / Opus 5.5. block_binding is
        # deliberately NOT sent here: on accounts created before 2026-08-31 it
        # opts the request in to the check, and blocks the model could still
        # read get dropped (live-verified 2026-09-22). Newer accounts get a 400
        # instead, which the orchestrator retries once with drop_block.

        payload["thinking"] = thinking_config
    elif model_info.get("thinking_on_by_default"):
        # Opus 5 / Sonnet 5 think unless told otherwise, so simply omitting the
        # `thinking` field no longer honours the toggle — send the explicit
        # disable. Sonnet 5.5 400s on "disabled"; its lowest setting is
        # "between_tools". Both are rejected at effort xhigh/max with a 400, so
        # the toggle also caps effort at high.
        off_type = model_info.get("thinking_off_type", "disabled")
        payload["thinking"] = {"type": off_type}
        if effective_effort in ("xhigh", "max"):
            logger.info(
                f"Thinking off on {actual_model_name}: effort "
                f"'{effective_effort}' is incompatible with thinking:{off_type}, "
                "clamping to 'high'"
            )
            effective_effort = "high"
            effort_config = {"effort": "high"}

    raw_messages = body.get("messages", []) or []

    system_messages, processed_messages, previous_marker_metadata = (
        pipe._convert_messages_to_claude_format(raw_messages)
    )
    new_marker_metadata: List[str] = []

    # Extract container_id from previous metadata markers for multi-turn container reuse
    previous_container_id = None
    for metadata_entry in previous_marker_metadata:
        # Format: "N:container_id:ENCODED_VALUE"
        parts = metadata_entry.split(":", 2)
        if len(parts) >= 3 and parts[1] == "container_id":
            previous_container_id = unquote(parts[2])
            logger.debug(f"📦 Restored container_id from marker: {previous_container_id}")

    # Track if Files API uploaded any files (for auto-enabling code execution)
    has_files_api_uploads = False
    user_valves_for_features = __user__["valves"]
    requested_skills = [
        s.strip()
        for s in (getattr(user_valves_for_features, "SKILLS", []) or [])
        if s and s.strip()
    ]
    use_files_api = bool(getattr(user_valves_for_features, "USE_FILES_API", False)) or bool(
        __metadata__.get("enforce_files_api")
    )
    has_full_files_attached = any(
        file.get("type") == "file" and file.get("context", "full") == "full"
        for file in (__files__ or [])
    )

    if requested_skills and has_full_files_attached and not use_files_api:
        await status.activity("Skills require Files API for attached files")
        await status.notification(
            "Anthropic API Skills cannot access attached files through OpenWebUI RAG or native PDF upload. "
            "Enable USE_FILES_API, use the Files API Toggle, or attach the Companion Filter so files are routed to Anthropic Files API."
        )

    if __files__ and use_files_api and not FILES_AVAILABLE:
        await status.complete("Files API unavailable")
        await status.notification(
            "Anthropic Files API mode was requested, but OpenWebUI Files/Storage support is unavailable in this runtime. "
            "Enable OpenWebUI Files support or disable Files API mode for this request."
        )

    # Native-PDF anchors persisted on earlier turns. OpenWebUI drops full-context
    # files from __files__ on follow-up turns (it only sends a file in __files__
    # the turn it was attached). Without restoring the document block from these
    # markers, the native PDF vanishes from the cache prefix on every later turn,
    # which both hides the PDF from the model and forces a full cache rebuild.
    has_prior_pdf_markers = any(
        len(e.split(":", 2)) >= 3 and e.split(":", 2)[1] == "pdf"
        for e in (previous_marker_metadata or [])
    )

    if __files__ and use_files_api and FILES_AVAILABLE:
        # Files API overrules native PDF upload — all files go as container_upload
        blocks_by_user_msg, uploaded_filenames = await pipe._process_files_api_data(
            __files__, __event_emitter__, processed_messages
        )
        if blocks_by_user_msg:
            has_files_api_uploads = True
            # Insert container_upload blocks at the correct user messages
            user_msg_num = 0
            for i, msg in enumerate(processed_messages):
                if msg["role"] == "user" and user_msg_num in blocks_by_user_msg:
                    # Ensure content is a list
                    if isinstance(msg["content"], str):
                        msg["content"] = [{"type": "text", "text": msg["content"]}]
                    msg["content"] = blocks_by_user_msg[user_msg_num] + msg["content"]
                if msg["role"] == "user":
                    user_msg_num += 1

            # Remove RAG sources for uploaded files
            if uploaded_filenames:
                logger.debug(f"📋 RAG: Removing {len(uploaded_filenames)} file source(s) from RAG")
                pipe._remove_specific_sources_from_rag_message(processed_messages, uploaded_filenames)

    elif __user__["valves"].USE_PDF_NATIVE_UPLOAD and (__files__ or has_prior_pdf_markers):
        # Native PDF upload (base64 document blocks) — only PDFs.
        # Each PDF is anchored to the user-message it was first attached
        # to (tracked via metadata markers); never to msg[0]. This keeps
        # the byte-prefix of the conversation cache-stable across turns.
        # This branch also runs on follow-up turns with an empty __files__
        # as long as a prior PDF marker exists, so the document block is
        # restored at its original anchor instead of disappearing.
        native_pdf_filenames = list(dict.fromkeys(
            file.get("name")
            for file in (__files__ or [])
            if (
                file.get("type") == "file"
                and file.get("context") == "full"
                and file.get("name", "").lower().endswith(".pdf")
            )
            and file.get("name")
        ))
        pdf_blocks_by_user_msg, new_marker_metadata = (
            await pipe._get_full_context_pdfs(
                __files__, previous_marker_metadata, processed_messages, raw_messages
            )
        )
        if pdf_blocks_by_user_msg:
            user_msg_num = 0
            for msg in processed_messages:
                if msg["role"] == "user":
                    if user_msg_num in pdf_blocks_by_user_msg:
                        if isinstance(msg["content"], str):
                            msg["content"] = [
                                {"type": "text", "text": msg["content"]}
                            ]
                        msg["content"] = (
                            pdf_blocks_by_user_msg[user_msg_num]
                            + msg["content"]
                        )
                    user_msg_num += 1

        # Remove RAG sources for native-PDF files on every turn, even
        # when the PDF block itself was restored from prior metadata.
        # Otherwise OpenWebUI can re-inject the same PDF as <context>
        # on the latest user message after the PDF is already attached
        # natively.
        if native_pdf_filenames:
            logger.debug(
                f"📋 RAG: Removing {len(native_pdf_filenames)} native PDF source(s) from RAG"
            )
            pipe._remove_specific_sources_from_rag_message(
                processed_messages, native_pdf_filenames
            )

    # Full-context uploads that neither the Files API nor native PDF upload
    # claimed (EPUB, DOCX, TXT, MD — and PDFs too when native upload is off).
    # OpenWebUI merges them into its <context> RAG template on the last user
    # message, where the cache-control pass must treat them as volatile and the
    # breakpoint lands in front of them: the whole file is re-sent uncached on
    # every turn. Anchor them like PDFs instead and cut them out of the
    # template, so the existing breakpoint covers them.
    if not has_files_api_uploads:
        (
            full_ctx_blocks_by_user_msg,
            full_ctx_markers,
            full_ctx_filenames,
        ) = await pipe._get_full_context_texts(
            __files__,
            previous_marker_metadata,
            processed_messages,
            raw_messages,
            exclude_pdfs=bool(__user__["valves"].USE_PDF_NATIVE_UPLOAD),
        )
        if full_ctx_blocks_by_user_msg:
            user_msg_num = 0
            for msg in processed_messages:
                if msg["role"] == "user":
                    if user_msg_num in full_ctx_blocks_by_user_msg:
                        if isinstance(msg["content"], str):
                            msg["content"] = [
                                {"type": "text", "text": msg["content"]}
                            ]
                        msg["content"] = (
                            full_ctx_blocks_by_user_msg[user_msg_num]
                            + msg["content"]
                        )
                    user_msg_num += 1
            new_marker_metadata.extend(full_ctx_markers)
        if full_ctx_filenames:
            logger.debug(
                f"📋 RAG: Removing {len(full_ctx_filenames)} full-context source(s) from RAG"
            )
            pipe._remove_specific_sources_from_rag_message(
                processed_messages, full_ctx_filenames
            )

    ## Tools Handling
    # Correct Order for Caching: Tools, System, Messages
    tools_list, api_tool_names = pipe._convert_tools_to_claude_format(
        __tools__, body, actual_model_name, __user__, __metadata__
    )

    activate_code_execution = __metadata__.get(
        "activate_code_execution_tool", False
    )

    # Tito: per-user opt-in (off by default) for Anthropic's hosted sandbox.
    if getattr((__user__ or {}).get("valves"), "ENABLE_CODE_EXECUTION", False):
        activate_code_execution = True

    # Auto-enable code execution when Files API uploaded files (container_upload needs it)
    if has_files_api_uploads:
        activate_code_execution = True

    # Auto-enable code execution when programmatic tool calling is active
    # (programmatic calling requires code execution to orchestrate tool calls)
    if (
        pipe.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING
        and model_info.get("supports_programmatic_calling", False)
        and tools_list  # Only when there are tools to call programmatically
    ):
        activate_code_execution = True

    # Check if any dynamic filtering web tools (20260209) are in tools_list.
    # These tools cause the API to AUTO-INJECT code_execution internally.
    # We must NOT add code_execution_20250825 manually when these are present —
    # doing so triggers: "Auto-injecting tools would conflict with existing tool names"
    # However, code_execution_20260120 (programmatic) CAN coexist because we provide
    # it explicitly and the API won't auto-inject a second code_execution.
    has_dynamic_filtering_tools = any(
        t.get("type", "").endswith("_20260209") for t in tools_list
    )
    has_code_execution = any(
        t.get("name") == "code_execution" for t in tools_list
    )

    # Open Terminal bridge is mutually exclusive with the code_execution sandbox:
    # when Claude's native bash / text_editor tools are wired to the real
    # terminal session, don't also hand it Anthropic's ephemeral server sandbox
    # for the same operations. No terminal → these tools are absent and
    # code_execution is injected as usual.
    has_native_terminal_tools = any(
        t.get("name") in ("bash", "str_replace_based_edit_tool") for t in tools_list
    )

    # Determine which code_execution version to add
    use_programmatic_code_exec = (
        pipe.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING
        and model_info.get("supports_programmatic_calling", False)
    )

    if activate_code_execution and not model_info.get("supports_code_execution_tool", True):
        logger.warning(f"Code execution skipped: /v1/models reports no code execution tool for {actual_model_name}")
    elif activate_code_execution and not has_code_execution and not has_native_terminal_tools:
        if use_programmatic_code_exec:
            # Always add code_execution_20260120 for programmatic calling,
            # even alongside dynamic filtering tools (it supersedes the auto-injected one)
            code_exec_type = "code_execution_20260120"
            tools_list.insert(0, {"type": code_exec_type, "name": "code_execution"})
            has_code_execution = True
        elif not has_dynamic_filtering_tools:
            # Only add code_execution_20250825 if no dynamic filtering
            # (dynamic filtering auto-injects its own code_execution)
            code_exec_type = "code_execution_20250825"
            tools_list.insert(0, {"type": code_exec_type, "name": "code_execution"})
            has_code_execution = True
        # else: dynamic filtering tools present, no programmatic → let API auto-inject

    if requested_skills and not has_code_execution:
        await status.activity("Skills require Anthropic code_execution")
        await status.notification(
            "Anthropic API Skills require Anthropic code_execution. Enable the Code Execution Toggle, "
            "or attach the Companion Filter so OpenWebUI code_interpreter requests set activate_code_execution_tool."
        )

    # Create Headers - check UserValves API key first
    user_valves = __user__.get("valves") if __user__ else None
    user_api_key = getattr(user_valves, "ANTHROPIC_API_KEY", "") if user_valves else ""
    api_key = user_api_key.strip() if user_api_key and user_api_key.strip() else pipe.valves.ANTHROPIC_API_KEY

    headers = {
        "x-api-key": api_key,
        "anthropic-version": pipe.API_VERSION,
        "content-type": "application/json",
    }

    beta_headers: list[str] = []

    if has_code_execution and activate_code_execution:
        beta_headers.append("files-api-2025-04-14")
    if (
        pipe.valves.ENABLE_INTERLEAVED_THINKING
        and model_info["supports_thinking"]
        and not model_info["supports_adaptive_thinking"]
    ):
        beta_headers.append("interleaved-thinking-2025-05-14")

    # Add Files API beta header when files were uploaded but code_execution
    # wasn't otherwise activated (standalone file upload scenario)
    if has_files_api_uploads and "files-api-2025-04-14" not in beta_headers:
        beta_headers.append("files-api-2025-04-14")

    # Skills Integration. Anthropic expects an object container:
    # {"skills": [...]}, optionally with {"id": previous_container_id} for reuse.
    if requested_skills and has_code_execution:
        if "skills-2025-10-02" not in beta_headers:
            beta_headers.append("skills-2025-10-02")
        if "files-api-2025-04-14" not in beta_headers:
            beta_headers.append("files-api-2025-04-14")

        # Validate skills (cached to avoid API calls on every turn)
        validated_skills = await pipe._validate_and_get_skills(
            requested_skills,
            api_key,
            __event_emitter__,
        )
        if validated_skills:
            container: dict[str, Any] = {"skills": validated_skills}
            if previous_container_id:
                container["id"] = previous_container_id
            payload["container"] = container
            logger.debug(f"🔧 Added {len(validated_skills)} skills")
        else:
            await status.notification(
                f"No valid Anthropic API Skills found from requested list: {', '.join(requested_skills)}. Skills ignored."
            )
    elif previous_container_id:
        # Reuse container from previous turn for code execution state continuity
        payload["container"] = previous_container_id
        logger.info(f"📦 Reusing container from previous turn: {previous_container_id}")

    # Add advisor tool beta
    if is_tito or __user__["valves"].ENABLE_ADVISOR_TOOL:
        beta_headers.append("advisor-tool-2026-03-01")

    # PATCH D: a mid-conversation system message is present -> its beta header.
    if is_tito and any(
        isinstance(_m, dict)
        and _m.get("role") == "system"
        and (
            _m.get("clear_at") == "next_user_message"
            or _m.get("mid_conversation") is True
        )
        for _m in processed_messages
    ):
        if "mid-conversation-system-clear-at-2026-08-21" not in beta_headers:
            beta_headers.append("mid-conversation-system-clear-at-2026-08-21")

    # OpenWebUI's own Context Compaction (admin setting, runs before any filter
    # or pipe) has already summarized this chat when its marker sits in the
    # system prompt. Two summarizers on one conversation is waste: OpenWebUI
    # wins for that request and the API-side compaction stays off.
    owui_compacted = any(
        isinstance(_b, dict) and "[CONVERSATION SUMMARY]" in str(_b.get("text", ""))
        for _b in (system_messages or [])
    )
    if owui_compacted and __user__["valves"].ENABLE_COMPACTION:
        logger.info("OpenWebUI context compaction detected - skipping API-side compaction for this request")

    # Add compaction if enabled and model supports it. New beta support may need
    # MODEL_CAPABILITY_OVERRIDES because API capability metadata can lag.
    if (
        __user__["valves"].ENABLE_COMPACTION
        and not owui_compacted
        and model_info.get("supports_compaction", False)
    ):
        if "context-management-2025-06-27" not in beta_headers:
            beta_headers.append("context-management-2025-06-27")
        beta_headers.append("compact-2026-01-12")

        compact_edit: dict[str, Any] = {
            "type": "compact_20260112",
            "trigger": {
                "type": "input_tokens",
                "value": __user__["valves"].COMPACTION_TRIGGER_TOKENS,
            },
        }
        if __user__["valves"].COMPACTION_INSTRUCTIONS.strip():
            compact_edit["instructions"] = __user__["valves"].COMPACTION_INSTRUCTIONS.strip()

        if "context_management" not in payload:
            payload["context_management"] = {"edits": []}
        payload["context_management"]["edits"].append(compact_edit)

    if model_info["supports_effort"] and effort_config:
        payload["output_config"] = effort_config

    # Add Fast Mode beta header whenever the request actually asks for fast
    # speed. Bind to payload["speed"] -- set above from the valve OR the
    # per-message toggle and already gated on supports_fast_mode -- so the
    # opt-in header follows the toggle, not just the admin valve. Only the
    # research-preview models (Opus 5, Opus 4.8) need it; Opus 5.5 is GA.
    if payload.get("speed") == "fast" and model_info.get("fast_mode_beta"):
        beta_headers.append("fast-mode-2026-02-01")

    if (payload.get("thinking") or {}).get("display") == "updates":
        beta_headers.append("thinking-display-updates-2026-08-18")

    # Server-side fallback on safety refusals. Claude API only — not supported on
    # Bedrock / Vertex / Foundry or the Batches API, so it stays off whenever the
    # base URL is not Anthropic's, and for models without fallback (Haiku 5.5).
    fallback_mode = getattr(pipe.valves, "REFUSAL_FALLBACK", "off")
    if (
        fallback_mode != "off"
        and pipe.valves.ANTHROPIC_BASE_URL.rstrip("/") == pipe._DEFAULT_API_BASE
        and model_info.get("supports_refusal_fallback", True)
    ):
        beta_headers.append("server-side-fallback-2026-07-01")
        # `fallbacks` is not a named SDK parameter yet, so pass it through
        # extra_body (same route as `diagnostics`) instead of as a kwarg the
        # installed SDK version may reject.
        _fallbacks = (
            "default" if fallback_mode == "default" else [{"model": fallback_mode}]
        )
        payload.setdefault("extra_body", {})["fallbacks"] = _fallbacks
        logger.debug(f"Server-side refusal fallback: {_fallbacks}")

    # Cache diagnostics beta — only meaningful with prompt caching active. Always
    # send `diagnostics.previous_message_id` (null on first turn) so the API can
    # report `cache_miss_reason` whenever the cache prefix diverged from last turn.
    if (
        getattr(pipe.valves, "ENABLE_CACHE_DIAGNOSTICS", False)
        and pipe.valves.CACHE_CONTROL != "cache disabled"
    ):
        beta_headers.append("cache-diagnosis-2026-04-07")
        chat_id_for_diag = __metadata__.get("chat_id") if __metadata__ else None
        # Prefer the response id persisted as a `cachediag` marker on the prior
        # assistant message (survives pipe restarts / multiple workers). Fall
        # back to the in-memory state dict only if no marker is present.
        previous_message_id = None
        for _entry in previous_marker_metadata:
            _parts = _entry.split(":", 2)
            if len(_parts) >= 3 and _parts[1] == "cachediag":
                previous_message_id = unquote(_parts[2])
        if previous_message_id is None and chat_id_for_diag:
            previous_message_id = pipe._cache_diagnostics_state.get(chat_id_for_diag)
        # `diagnostics` is not a native SDK parameter — pass it via extra_body
        # so the SDK forwards it as-is in the JSON request body.
        payload.setdefault("extra_body", {})["diagnostics"] = {
            "previous_message_id": previous_message_id
        }
        logger.debug(
            f"[CACHE-DIAG] previous_message_id={previous_message_id} chat_id={chat_id_for_diag}"
        )

    # A compaction block replayed from history requires the compaction beta even
    # when API-side compaction isn't enabled for this turn — otherwise Anthropic
    # 400s with "Input tag 'compaction' does not match any of the expected tags".
    # This keeps previously-compacted chats replayable regardless of valve state.
    def _messages_have_compaction_block(msgs) -> bool:
        for _m in msgs or []:
            _content = _m.get("content") if isinstance(_m, dict) else None
            if isinstance(_content, list):
                for _block in _content:
                    if isinstance(_block, dict) and _block.get("type") == "compaction":
                        return True
        return False

    if _messages_have_compaction_block(processed_messages):
        if "context-management-2025-06-27" not in beta_headers:
            beta_headers.append("context-management-2025-06-27")
        if "compact-2026-01-12" not in beta_headers:
            beta_headers.append("compact-2026-01-12")

    if beta_headers and len(beta_headers) > 0:
        headers["anthropic-beta"] = ",".join(beta_headers)
        # Add betas list to payload for beta.messages.stream
        payload["betas"] = beta_headers

    ## Tool Choice Handling
    if __metadata__.get("web_search_enforced"):
        # Check if web_search is actually in the tools list
        has_web_search = any(t.get("name") == "web_search" for t in tools_list)
        if has_web_search:
            if "thinking" not in payload and not model_info.get("supports_forced_tool_choice", True):
                payload["tool_choice"] = {"type": "auto"}
                logger.info(
                    f"{actual_model_name} rejects forced tool_choice - web_search added but not enforced (tool_choice=auto)"
                )
            elif "thinking" not in payload:
                # No thinking active - enforce web_search
                payload["tool_choice"] = {"type": "tool", "name": "web_search"}
                logger.debug("Enforcing web_search via tool_choice")
            else:
                # Thinking is active - cannot enforce web_search, but it's still available
                payload["tool_choice"] = {"type": "auto"}
                logger.debug(
                    "Thinking active - web_search added but not enforced (tool_choice=auto)"
                )
        else:
            # No enforcement - use auto tool choice
            payload["tool_choice"] = {"type": "auto"}

    # API tool_choice passthrough
    # If no tool_choice was set by web_search enforcement, pass through from body
    if "tool_choice" not in payload and body.get("tool_choice"):
        api_tc = body["tool_choice"]
        if isinstance(api_tc, dict) and "function" in api_tc:
            # OpenAI format: {"type": "function", "function": {"name": "X"}}
            payload["tool_choice"] = {
                "type": "tool",
                "name": api_tc["function"]["name"],
            }
        elif isinstance(api_tc, str):
            # OpenAI string format: "auto", "none", "required"
            mapping = {"auto": "auto", "none": "none", "required": "any"}
            payload["tool_choice"] = {"type": mapping.get(api_tc, api_tc)}
        else:
            # Already in Anthropic format or other dict format
            payload["tool_choice"] = api_tc
        if (
            isinstance(payload["tool_choice"], dict)
            and payload["tool_choice"].get("type") in ("tool", "any")
            and not model_info.get("supports_forced_tool_choice", True)
        ):
            logger.info(
                f"{actual_model_name} rejects tool_choice {payload['tool_choice']} - degrading to auto"
            )
            payload["tool_choice"] = {"type": "auto"}
        logger.debug(f"API tool_choice passthrough: {payload['tool_choice']}")

    # Filter stale tool_search references for tools toggled OFF.
    # History `tool_search_tool_result` blocks list `tool_references` for tools
    # the search surfaced on an earlier turn.  If such a user tool is no longer
    # enabled it is absent from `tools`, and replaying the reference makes the
    # API reject the request with 400 "Tool reference 'X' not found in available
    # tools".  Drop the missing references entirely rather than re-advertising a
    # disabled tool: a stub definition would let the model call a non-functional
    # tool again.  The cache is already invalidated by the tool-set change
    # (`tools_changed`), so editing history here costs nothing extra.
    _reserved_server_tool_names = {
        "web_search",
        "web_fetch",
        "code_execution",
        "bash",
        "str_replace_based_edit_tool",
        "str_replace_editor",
        "computer",
        "tool_search_tool_regex",
        "tool_search_tool_bm25",
        "advisor",
    }
    _present_tool_names = {
        t.get("name")
        for t in tools_list
        if isinstance(t, dict) and t.get("name")
    }
    for _msg in processed_messages:
        _content = _msg.get("content") if isinstance(_msg, dict) else None
        if not isinstance(_content, list):
            continue
        for _block in _content:
            if not isinstance(_block, dict) or _block.get("type") != "tool_search_tool_result":
                continue
            _inner = _block.get("content")
            if not isinstance(_inner, dict):
                continue
            _refs = _inner.get("tool_references")
            if not isinstance(_refs, list):
                continue
            _kept = [
                _ref
                for _ref in _refs
                if isinstance(_ref, dict)
                and (
                    _ref.get("tool_name") in _present_tool_names
                    or _ref.get("tool_name") in _reserved_server_tool_names
                )
            ]
            if len(_kept) != len(_refs):
                _dropped = [
                    _ref.get("tool_name")
                    for _ref in _refs
                    if _ref not in _kept
                ]
                _inner["tool_references"] = _kept
                logger.info(
                    f"[TOOL-FILTER] Dropped stale tool_search references "
                    f"(tool no longer enabled): {_dropped}"
                )

    payload["tools"] = tools_list

    # Tool search nudge: deferred tools are stripped from the prompt prefix, so the
    # model can't see them and tends to claim it lacks the capability. Tell it to
    # search first. The deferred names are listed (Anthropic's tool search tips:
    # name what can be searched for); without them the model picked web_search over
    # a deferred get_weather the user asked for. Sorted, and a function of the tool
    # set only, so it changes exactly when the tools array does -- no extra churn.
    _deferred_names = sorted(
        _t["name"] for _t in tools_list
        if isinstance(_t, dict) and _t.get("defer_loading") and _t.get("name")
    )
    if _deferred_names and not is_tito:
        _tool_search_nudge = {
            "type": "text",
            "text": (
                "Some available tools are not listed directly in this request; they are "
                "loaded on demand via the tool search tool (tool_search_tool_*). Before "
                "telling the user you cannot do something or that you lack access to a tool, "
                "call the tool search tool to find a relevant tool, then use whatever it returns. "
                "Prefer a matching tool from this list over web search: "
                + ", ".join(_deferred_names)
            ),
        }
        if isinstance(system_messages, list):
            system_messages = system_messages + [_tool_search_nudge]
        elif system_messages:
            system_messages = [{"type": "text", "text": str(system_messages)}, _tool_search_nudge]
        else:
            system_messages = [_tool_search_nudge]

    # Open Terminal + Anthropic's code execution sandbox in one request: asked to
    # "run X in the terminal", the model used the sandbox (bash_code_execution),
    # which cannot see the user's machine. Static text, only in that combination.
    _tool_names = {_t.get("name") for _t in tools_list if isinstance(_t, dict)}
    if (
        (__metadata__ or {}).get("terminal_id")
        and "code_execution" in _tool_names
        and not is_tito
    ):
        _terminal_hint = {
            "type": "text",
            "text": (
                "The user's terminal is reached only through the terminal tools "
                f"({', '.join(sorted(_tool_names & {'bash', 'run_command', 'str_replace_based_edit_tool', 'write_file', 'read_file'})) or 'run_command'}). "
                "code_execution is a separate, isolated sandbox without access to the user's "
                "terminal or files; use it only for calculations or analysis, never when the "
                "user refers to their terminal, machine or files there."
            ),
        }
        system_messages = (system_messages if isinstance(system_messages, list)
                           else ([{"type": "text", "text": str(system_messages)}] if system_messages else []))
        system_messages = system_messages + [_terminal_hint]

    # Processing Messages and Caching
    if is_tito and system_messages:
        _split = getattr(pipe, "_tito_split_system", None)
        if callable(_split):
            system_messages = _split(system_messages)
    if system_messages and len(system_messages) > 0:
        payload["system"] = system_messages

    payload["messages"] = processed_messages

    # Last step before the payload leaves: give every content block one
    # deterministic key order. Live blocks come from SDK objects and replayed
    # blocks from literal dicts, so the same content otherwise serializes to
    # different bytes -- and the prefix cache compares bytes. Done here rather
    # than at each construction site so it cannot be forgotten, and after
    # cache_control placement so those markers are ordered too.
    payload["messages"] = pipe._canonicalize_block(payload["messages"])
    if payload.get("system") is not None:
        payload["system"] = pipe._canonicalize_block(payload["system"])

    return payload, headers, new_marker_metadata, api_tool_names
# END GENERATED SECTION: anthropic_pipe.request_payload

# BEGIN GENERATED SECTION: anthropic_pipe.response.handlers
class BaseHandler:

    block_types: tuple[str, ...] = ()

    async def on_start(self, event: Any, ctx: Any) -> bool:
        return False

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        return False

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        return False


class TextBlockHandler(BaseHandler):

    block_types = ("text",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_text_block_start(getattr(event, "content_block", None), ctx)
        return True

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        delta = getattr(event, "delta", None)
        delta_type = getattr(delta, "type", None)
        if delta_type == "text_delta":
            await handle_text_delta(delta, ctx)
            return True
        if delta_type == "citations_delta":
            await handle_citations_delta(event, ctx)
            return True
        return False

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        await handle_text_block_stop(ctx)
        return True


class ThinkingBlockHandler(BaseHandler):

    block_types = ("thinking", "redacted_thinking")

    async def on_start(self, event: Any, ctx: Any) -> bool:
        block_type = getattr(getattr(event, "content_block", None), "type", None)
        if block_type == "redacted_thinking":
            await handle_redacted_thinking_block_start(ctx)
        else:
            await handle_thinking_block_start(ctx)
        return True

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        delta = getattr(event, "delta", None)
        delta_type = getattr(delta, "type", None)
        if delta_type == "thinking_delta":
            await handle_thinking_delta(delta, ctx)
            return True
        if delta_type == "signature_delta":
            handle_signature_delta(delta, ctx)
            return True
        return False

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        block_type = getattr(block, "type", None) or ctx.state.tool_use.current_block_type
        await handle_thinking_block_stop(block_type, ctx)
        return True


class CompactionBlockHandler(BaseHandler):

    block_types = ("compaction",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_compaction_block_start(ctx)
        return True

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        delta = getattr(event, "delta", None)
        if getattr(delta, "type", None) != "compaction_delta":
            return False
        await handle_compaction_delta(delta, ctx)
        return True

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        await handle_compaction_block_stop(ctx)
        return True


class ClientToolUseBlockHandler(BaseHandler):

    block_types = ("tool_use",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_tool_use_block_start(getattr(event, "content_block", None), ctx)
        return True

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        delta = getattr(event, "delta", None)
        if getattr(delta, "type", None) != "input_json_delta":
            return False
        await handle_client_tool_input_delta(getattr(delta, "partial_json", ""), ctx)
        return True

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        await handle_tool_use_block_stop(ctx)
        return True


class ServerToolUseBlockHandler(BaseHandler):

    block_types = ("server_tool_use",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_server_tool_use_block_start(getattr(event, "content_block", None), ctx)
        return True

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        delta = getattr(event, "delta", None)
        if getattr(delta, "type", None) != "input_json_delta":
            return False
        await handle_server_tool_input_delta(getattr(delta, "partial_json", ""), ctx)
        return True

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        await handle_server_tool_use_block_stop(ctx)
        return True


class WebSearchResultBlockHandler(BaseHandler):

    block_types = ("web_search_tool_result",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        await handle_web_tool_result_block_start("web_search_tool_result", block, ctx)
        return True


class WebFetchResultBlockHandler(BaseHandler):

    block_types = ("web_fetch_tool_result",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        await handle_web_tool_result_block_start("web_fetch_tool_result", block, ctx)
        return True


class CodeExecutionResultBlockHandler(BaseHandler):

    block_types = (
        "code_execution_tool_result",
        "bash_code_execution_tool_result",
        "text_editor_code_execution_tool_result",
    )

    async def on_start(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        await handle_code_execution_result_block_start(
            getattr(block, "type", ""), block, ctx
        )
        return True


class ToolSearchResultBlockHandler(BaseHandler):

    block_types = ("tool_search_tool_result",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_tool_search_result_block_start(getattr(event, "content_block", None), ctx)
        return True


class AdvisorResultBlockHandler(BaseHandler):

    block_types = ("advisor_tool_result",)

    async def on_start(self, event: Any, ctx: Any) -> bool:
        await handle_advisor_result_block_start(getattr(event, "content_block", None), ctx)
        return True


def default_handlers() -> list[Any]:
    return [
        TextBlockHandler(),
        ThinkingBlockHandler(),
        CompactionBlockHandler(),
        ClientToolUseBlockHandler(),
        ServerToolUseBlockHandler(),
        WebSearchResultBlockHandler(),
        WebFetchResultBlockHandler(),
        CodeExecutionResultBlockHandler(),
        ToolSearchResultBlockHandler(),
        AdvisorResultBlockHandler(),
    ]
# END GENERATED SECTION: anthropic_pipe.response.handlers

# BEGIN GENERATED SECTION: anthropic_pipe.response.registry
class NoopHandler:

    block_types: tuple[str, ...] = ()

    async def on_start(self, event: Any, ctx: Any) -> bool:
        return False

    async def on_delta(self, event: Any, ctx: Any) -> bool:
        return False

    async def on_stop(self, event: Any, ctx: Any) -> bool:
        return False


class HandlerRegistry:

    def __init__(self, handlers: list[Any] | None = None) -> None:
        self._handlers: dict[str, Any] = {}
        self._noop = NoopHandler()
        for handler in handlers or []:
            self.register(handler)

    def register(self, handler: Any) -> None:
        for block_type in handler.block_types:
            if block_type in self._handlers:
                raise ValueError(f"Duplicate content block handler for {block_type!r}")
            self._handlers[block_type] = handler

    def for_block_type(self, block_type: str | None) -> Any:
        if not block_type:
            return self._noop
        return self._handlers.get(block_type, self._noop)

    async def handle_start(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        block_type = getattr(block, "type", None)
        ctx.state.tool_use.current_block_type = block_type
        return await self.for_block_type(block_type).on_start(event, ctx)

    async def handle_delta(self, event: Any, ctx: Any) -> bool:
        return await self.for_block_type(ctx.state.tool_use.current_block_type).on_delta(event, ctx)

    async def handle_stop(self, event: Any, ctx: Any) -> bool:
        block = getattr(event, "content_block", None)
        block_type = getattr(block, "type", None) or ctx.state.tool_use.current_block_type
        handled = await self.for_block_type(block_type).on_stop(event, ctx)
        ctx.state.reset_current_block()
        return handled
# END GENERATED SECTION: anthropic_pipe.response.registry

# BEGIN GENERATED SECTION: anthropic_pipe.response.status_events
# Tito quiet UI, resolved once per request in ``pipe()``. A ContextVar (rather
# than a StatusEmitter ctor arg at every construction site) keeps the change in
# one place: the same Pipe object serves concurrent requests. Only status,
# source and non-error notification events are affected; message/replace and
# error notifications pass through untouched.
QUIET_UI: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "anthropic_pipe_quiet_ui", default=False
)


def _should_drop_event(event: dict[str, Any], quiet: bool | None = None) -> bool:
    if quiet is None:
        quiet = QUIET_UI.get()
    if not quiet:
        return False
    event_type = event.get("type")
    if event_type in ("status", "source"):
        return True
    if event_type == "notification":
        return (event.get("data") or {}).get("type") != "error"
    return False


class StatusEmitter:
    def __init__(
        self,
        emit_event: Callable[[dict[str, Any]], Awaitable[None]],
        quiet: bool = False,
    ):
        self._emit_event = emit_event
        self._last_payload: dict[str, Any] | None = None
        self._quiet = quiet

    async def emit(
        self,
        description: str,
        *,
        done: bool = False,
        hidden: bool | None = None,
        force: bool = False,
        **fields: Any,
    ) -> None:
        if self._quiet or QUIET_UI.get():
            return

        data: dict[str, Any] = {"description": description, "done": done}
        if hidden is not None:
            data["hidden"] = hidden
        data.update(fields)

        if not force and data == self._last_payload:
            return

        await self._emit_event({"type": "status", "data": data})
        self._last_payload = data

    # -- phases ------------------------------------------------------------
    # One method per thing that can actually be happening, so call sites read as
    # intent and the wording stays consistent across handlers.

    async def waiting(self) -> None:
        await self.emit("Waiting for response...", hidden=False, force=True)

    async def thinking(self) -> None:
        await self.emit("💭 Thinking...")

    async def responding(self) -> None:
        await self.emit("Responding...")

    async def searching_web(self, query: str = "") -> None:
        await self.emit(f"🔍 Searching: {query}" if query else "🔍 Searching the web...")

    async def web_search_done(self, urls: list[str], query: str = "") -> None:
        if not urls:
            return
        await self.emit(
            "Searched {{count}} sites",
            action="web_search",
            urls=urls,
            query=query,
            count=len(urls),
        )

    async def fetching_url(self, url: str = "") -> None:
        await self.emit(f"🌐 Fetching {url}" if url else "🌐 Fetching URL...")

    async def running_code(self) -> None:
        await self.emit("🐍 Running code...")

    async def running_command(self) -> None:
        await self.emit("💻 Running bash command...")

    async def editing_file(self) -> None:
        await self.emit("📝 Editing file...")

    async def consulting_advisor(self) -> None:
        await self.emit("🧑‍⚖️ Consulting advisor...")

    async def searching_tools(self, query: str = "") -> None:
        await self.emit(f"🔍 Searching tools: {query}" if query else "🔍 Searching tools...")

    async def running_tool(self, tool_name: str) -> None:
        await self.emit(f"🔧 Running {tool_name}..." if tool_name else "🔧 Running tool...")

    async def compacting(self) -> None:
        await self.emit("📦 Compacting conversation context...")

    async def activity(self, description: str) -> None:
        await self.emit(description, done=False)

    async def complete(self, description: str) -> None:
        await self.emit(description, done=True, force=True)

    async def notification(self, content: str, *, type: str = "warning") -> None:
        event = {"type": "notification", "data": {"type": type, "content": content}}
        if _should_drop_event(event, quiet=(self._quiet or QUIET_UI.get())):
            return
        await self._emit_event(event)
# END GENERATED SECTION: anthropic_pipe.response.status_events

# BEGIN GENERATED SECTION: anthropic_pipe.response.text_block
async def handle_text_block_start(content_block: Any, ctx: Any) -> None:
    await ctx.status.responding()
    ctx.state.text.chunk += getattr(content_block, "text", "") or ""


async def handle_text_delta(delta: Any, ctx: Any) -> None:
    text = ctx.state.text
    text.chunk += getattr(delta, "text", "")
    text.chunk_count += 1


async def handle_citations_delta(event: Any, ctx: Any) -> None:
    text = ctx.state.text
    if text.pending_citation_markers:
        text.chunk += "".join(f"[{n}]" for n in text.pending_citation_markers)
        text.pending_citation_markers = []
    text.citation_counter += 1
    text.pending_citation_markers.append(text.citation_counter)
    await ctx.pipe.handle_citation(event, ctx.event_emitter, text.citation_counter)


async def handle_text_block_stop(ctx: Any) -> None:
    text = ctx.state.text
    if text.pending_citation_markers:
        text.chunk += "".join(f"[{n}]" for n in text.pending_citation_markers)
        text.pending_citation_markers = []
    if text.chunk:
        # Flushed verbatim. A text content_block is NOT a paragraph boundary: on a
        # cited answer Anthropic splits the prose around every citation, and those
        # splits land mid-table-row ("| "), mid-bullet ("- ") and mid-bold ("**").
        # Appending a separator newline here therefore breaks the markdown it was
        # meant to protect. Blocks that need their own line prepend it themselves
        # (ctx.emit_block / _append_block_to_text).
        await ctx.emit_delta(text.chunk)
        text.chunk = ""
        text.chunk_count = 0
# END GENERATED SECTION: anthropic_pipe.response.text_block

# BEGIN GENERATED SECTION: anthropic_pipe.response.thinking_block
async def handle_thinking_block_start(ctx: Any) -> None:
    await ctx.status.thinking()
    thinking = ctx.state.thinking
    thinking.is_active = True
    thinking.start_time = time.time()
    thinking.message = ""
    thinking.signature = ""
    thinking.stream_start_idx = len(ctx.final_message)


async def handle_redacted_thinking_block_start(ctx: Any) -> None:
    await ctx.status.thinking()
    ctx.state.thinking.is_active = True


async def handle_thinking_delta(delta: Any, ctx: Any) -> None:
    thinking = ctx.state.thinking
    thinking_text = getattr(delta, "thinking", "")
    thinking.message += thinking_text
    if thinking_text:
        formatted = ctx.pipe._format_thinking_block(thinking.message, duration=None)
        await ctx.update_content_block(thinking.last_block, formatted)
        thinking.last_block = formatted


def handle_signature_delta(delta: Any, ctx: Any) -> None:
    ctx.state.thinking.signature += getattr(delta, "signature", "") or ""


async def handle_thinking_block_stop(content_type: str, ctx: Any) -> None:
    thinking = ctx.state.thinking
    if not thinking.is_active or content_type not in ("thinking", "redacted_thinking"):
        return

    if content_type == "thinking" and (thinking.message or thinking.signature):
        duration = time.time() - (thinking.start_time or time.time())
        formatted = ctx.pipe._format_thinking_block(
            thinking.message, duration, signature=thinking.signature
        )
        await ctx.update_content_block(thinking.last_block, formatted)
        thinking.last_block = ""
        logger.debug(
            "Finalized thinking block (%d chars, %.1fs, sig=%dc)",
            len(thinking.message),
            duration,
            len(thinking.signature),
        )
    elif content_type == "redacted_thinking":
        logger.debug("Redacted thinking block completed (preserved by SDK)")

    thinking.is_active = False
    thinking.message = ""
    thinking.signature = ""
    thinking.stream_start_idx = -1
# END GENERATED SECTION: anthropic_pipe.response.thinking_block

# BEGIN GENERATED SECTION: anthropic_pipe.response.compaction_block
async def handle_compaction_block_start(ctx: Any) -> None:
    ctx.state.compaction.content = ""
    ctx.state.compaction.last_block = ""
    await ctx.status.compacting()
    logger.info("Compaction block started")


async def handle_compaction_delta(delta: Any, ctx: Any) -> None:
    compaction = ctx.state.compaction
    compaction.content += getattr(delta, "content", "")
    formatted = ctx.pipe._format_compaction_block(compaction.content)
    await ctx.update_content_block(compaction.last_block, formatted)
    compaction.last_block = formatted


async def handle_compaction_block_stop(ctx: Any) -> None:
    content = ctx.state.compaction.content
    logger.info("Compaction summary complete: %d chars", len(content))
    await ctx.status.activity(f"📦 Context compacted ({len(content)} chars summary)")
# END GENERATED SECTION: anthropic_pipe.response.compaction_block

# BEGIN GENERATED SECTION: anthropic_pipe.response.client_tool
def _filter_tool_args(tool_entry: Any, args: dict) -> dict:
    if not isinstance(args, dict) or not args:
        return args if isinstance(args, dict) else {}
    spec = (tool_entry or {}).get("spec") if isinstance(tool_entry, dict) else None
    if not isinstance(spec, dict):
        return args
    params = spec.get("parameters")
    if not isinstance(params, dict) or not isinstance(params.get("properties"), dict):
        # No usable schema — passing the args through unchanged is the safer
        # guess than dropping everything.
        return args
    allowed = params["properties"].keys()
    kept = {k: v for k, v in args.items() if k in allowed}
    dropped = [k for k in args if k not in allowed]
    if dropped:
        logger.warning(
            "Tool '%s': dropped undeclared argument(s) %s not in its schema",
            spec.get("name", "?"),
            dropped,
        )
    return kept


def _resolve_owui_call_tool(tool_input: Any, tools: dict) -> tuple[str, dict, str | None]:
    try:
        if not isinstance(tool_input, dict) or set(tool_input) != {"tool_name", "params"}:
            raise ValueError("call_tool requires tool_name and params.")
        name = tool_input["tool_name"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError("tool_name must be a non-empty string.")
        if name in {OWUI_SEARCH_TOOL_NAME, OWUI_CALL_TOOL_NAME}:
            raise ValueError("call_tool cannot invoke search_tools or itself.")
        if name not in tools:
            raise ValueError(f'Tool "{name}" is not available. Search for an available tool.')
        params = tool_input["params"]
        if isinstance(params, str):
            params = json.loads(params) if params.strip() else {}
        if not isinstance(params, dict):
            raise ValueError("params must decode to a JSON object.")
    except (TypeError, ValueError) as error:
        return OWUI_CALL_TOOL_NAME, {}, f"Error: {error}"
    return name, params, None


async def handle_tool_use_block_start(content_block: Any, ctx: Any) -> None:
    tool_use = ctx.state.tool_use
    server_tool = ctx.state.server_tool
    tool_name = getattr(content_block, "name", "unknown")
    logger.debug("🔧 Tool use block started: %s", tool_name)

    # A client tool firing inside code execution means the model is calling our
    # tools programmatically, not doing the dynamic web filtering pass.
    if server_tool.in_code_execution and server_tool.is_web_filtering:
        server_tool.is_web_filtering = False
        server_tool.has_user_tools = True

    initial_input = getattr(content_block, "input", None) or {}
    tool_use.tool_name_at_start = tool_name
    tool_use.tool_id_at_start = getattr(content_block, "id", "")
    tool_use.input_buffer = ""
    if initial_input:
        logger.debug(
            "🔧 Tool input pre-populated at start: %d key(s)",
            len(initial_input),
        )
        tool_use.tools_buffer = json.dumps(
            {
                "type": content_block.type,
                "id": content_block.id,
                "name": content_block.name,
                "input": initial_input,
            },
            ensure_ascii=False,
        )
    else:
        tool_use.tools_buffer = (
            "{"
            f'"type": "{content_block.type}", '
            f'"id": "{content_block.id}", '
            f'"name": "{content_block.name}", '
            f'"input": '
        )

    if not server_tool.in_code_execution:
        # Inside code execution the call is the model's own plumbing and already
        # shown in the code block; announcing it would just churn the status line.
        await ctx.status.running_tool(tool_name)
        in_progress_block = ctx.pipe._format_tool_result_block(
            tool_use.tool_id_at_start, tool_name, initial_input or {}, "", done=False
        )
        tool_use.progress_blocks[tool_use.tool_id_at_start] = in_progress_block
        text = ctx.pipe._append_block_to_text(ctx.text(), in_progress_block)
        await ctx.emit_replace(text)


async def handle_client_tool_input_delta(partial: str, ctx: Any) -> None:
    tool_use = ctx.state.tool_use
    tool_use.tools_buffer += partial
    tool_use.input_buffer += partial

    if ctx.state.server_tool.in_code_execution:
        return
    if tool_use.tool_id_at_start not in tool_use.progress_blocks:
        return

    parsed_input = ctx.pipe._try_parse_partial_json(tool_use.input_buffer)
    if parsed_input is None:
        return
    old_block = tool_use.progress_blocks[tool_use.tool_id_at_start]
    new_block = ctx.pipe._format_tool_result_block(
        tool_use.tool_id_at_start, tool_use.tool_name_at_start, parsed_input, "", done=False
    )
    text = ctx.text().replace(old_block, new_block, 1)
    tool_use.progress_blocks[tool_use.tool_id_at_start] = new_block
    await ctx.emit_replace(text)


async def handle_tool_use_block_stop(ctx: Any) -> None:
    tool_use = ctx.state.tool_use
    pipe = ctx.pipe
    tools = ctx.tools
    builtin_tools = ctx.builtin_tools
    api_tool_names = ctx.api_tool_names
    running_tool_tasks = tool_use.running_tasks
    emit_delta = ctx.emit_delta
    emit_event = ctx.event_emitter
    tools_buffer = tool_use.tools_buffer

    if not tools_buffer:
        return

    try:
        json.loads(tools_buffer)
        logger.debug(" tools_buffer already valid JSON (%dc)", len(tools_buffer))
    except json.JSONDecodeError:
        if tools_buffer.rstrip().endswith('"input":') or tools_buffer.rstrip().endswith(
            '"input": '
        ):
            tools_buffer += " {}"
            logger.debug(" Added empty input object")
        tools_buffer += "}"
        logger.debug(" Closed tools_buffer in content_block_stop")

    logger.debug("Parsed tool call (%dc)", len(tools_buffer))

    try:
        tool_call_data = json.loads(tools_buffer)
        tool_name = tool_call_data.get("name", "")
        tool_input = tool_call_data.get("input", {})

        # OpenWebUI Tool Search dispatcher, sent only while Claude's own tool
        # search is off (request/tools.py): run the tool it names. The result
        # still answers the call_tool tool_use (tool_call_data is unchanged).
        call_tool_error = None
        if tools and (tools.get(tool_name) or {}).get("tool_id") == f"builtin:{OWUI_CALL_TOOL_NAME}":
            tool_name, tool_input, call_tool_error = _resolve_owui_call_tool(tool_input, tools)

        tool = tools.get(tool_name) if tools else None
        if call_tool_error:

            async def call_tool_error_result(message=call_tool_error):
                return message

            task = asyncio.create_task(
                pipe._await_tool_task_result(tool_call_data, call_tool_error_result())
            )
            running_tool_tasks.append(task)
        elif (
            tool_name == "bash"
            and pipe.valves.ENABLE_BASH_TOOL
            and tools
            and "run_command" in tools
        ):
            args = tool_input if isinstance(tool_input, dict) else {}
            task = asyncio.create_task(
                pipe._await_tool_task_result(
                    tool_call_data,
                    pipe._dispatch_bash_tool(args, tools, emit_event),
                    timeout_s=pipe.valves.BASH_TOOL_TIMEOUT + 15,
                )
            )
            running_tool_tasks.append(task)
            logger.debug("🚀 Started bash bridge → run_command (task #%d)", len(running_tool_tasks))
        elif (
            tool_name == "str_replace_based_edit_tool"
            and pipe.valves.ENABLE_TEXT_EDITOR_TOOL
            and tools
            and "write_file" in tools
            and "replace_file_content" in tools
        ):
            args = tool_input if isinstance(tool_input, dict) else {}
            task = asyncio.create_task(
                pipe._await_tool_task_result(
                    tool_call_data,
                    pipe._dispatch_text_editor_tool(args, tools, emit_event),
                    timeout_s=pipe.valves.BASH_TOOL_TIMEOUT + 15,
                )
            )
            running_tool_tasks.append(task)
            logger.debug(
                "🚀 Started text_editor bridge (cmd=%s, task #%d)",
                args.get("command", "?"),
                len(running_tool_tasks),
            )
        elif tool and tool.get("callable"):
            args = _filter_tool_args(tool, tool_input if isinstance(tool_input, dict) else {})
            task = asyncio.create_task(
                pipe._await_tool_task_result(tool_call_data, tool["callable"](**args))
            )
            running_tool_tasks.append(task)
            logger.debug(
                "🚀 Started immediate execution for user tool '%s' (task #%d)",
                tool_name,
                len(running_tool_tasks),
            )
        elif tool_name in builtin_tools and builtin_tools[tool_name].get("callable"):
            args = _filter_tool_args(
                builtin_tools[tool_name], tool_input if isinstance(tool_input, dict) else {}
            )
            task = asyncio.create_task(
                pipe._await_tool_task_result(
                    tool_call_data,
                    builtin_tools[tool_name]["callable"](**args),
                )
            )
            running_tool_tasks.append(task)
            logger.debug(
                "🚀 Started immediate execution for builtin tool '%s' (task #%d)",
                tool_name,
                len(running_tool_tasks),
            )
        elif tool_name in api_tool_names:
            logger.info(
                "🔄 API tool passthrough for '%s': returning tool input as response",
                tool_name,
            )
            # Record the call in OpenAI shape. A non-streaming caller gets these
            # back as a real `tool_calls` array (see the finalization phase);
            # the text emit below stays for streaming clients, which have no
            # other channel for it.
            # Snapshot the prose Claude wrote before the first passthrough call,
            # taken before the emit below appends the argument JSON to it. That
            # emit is what made the arguments show up as message text; the
            # non-streaming response uses this clean prefix as its content.
            if tool_use.text_before_passthrough is None:
                tool_use.text_before_passthrough = ctx.text()
            tool_use.passthrough_calls.append(
                {
                    "id": tool_call_data.get("id") or tool_use.tool_id_at_start,
                    "type": "function",
                    "function": {
                        "name": tool_name,
                        "arguments": json.dumps(
                            tool_input if isinstance(tool_input, dict) else {},
                            ensure_ascii=False,
                        ),
                    },
                }
            )
            await emit_delta(json.dumps(tool_input, ensure_ascii=False))
            tool_use.api_passthrough = True
        else:
            logger.warning("Tool '%s' not found in __tools__ or builtin_tools", tool_name)

            async def error_result(tn=tool_name):
                return json.dumps(
                    {
                        "error": f"Tool '{tn}' is not available. It may require server context or is not configured."
                    },
                    ensure_ascii=False,
                )

            task = asyncio.create_task(
                pipe._await_tool_task_result(tool_call_data, error_result())
            )
            running_tool_tasks.append(task)
    except Exception as e:
        logger.error("Failed to start tool execution: %s", e)

    tool_use.tools_buffer = ""
# END GENERATED SECTION: anthropic_pipe.response.client_tool

# BEGIN GENERATED SECTION: anthropic_pipe.response.server_tool
TEXT_EXTENSIONS = {
    ".md", ".txt", ".csv", ".json", ".xml", ".yaml", ".yml", ".toml",
    ".ini", ".cfg", ".log", ".rst", ".html", ".htm", ".css",
}
EXT_TO_LANG = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".sh": "bash",
    ".sql": "sql", ".r": "r", ".rb": "ruby", ".java": "java", ".c": "c",
    ".cpp": "cpp", ".go": "go", ".rs": "rust",
}
SERVER_TOOLS_TO_PERSIST = (
    "web_search", "web_fetch", "code_execution", "bash_code_execution",
    "text_editor_code_execution", "tool_search_tool_regex", "tool_search_tool_bm25",
    "advisor",
)


async def _finalize_open_code_block(ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    if not server_tool.current_code:
        return
    duration = time.time() - server_tool.start_time if server_tool.start_time else None
    block = ctx.pipe._format_code_execution_block(
        server_tool.current_code,
        server_tool.current_lang,
        done=True,
        duration=duration,
    )
    await ctx.update_content_block(server_tool.last_block, block)
    server_tool.last_block = ""


async def handle_server_tool_use_block_start(content_block: Any, ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    tool_name = getattr(content_block, "name", "")
    server_tool.active_name = tool_name
    server_tool.active_id = getattr(content_block, "id", "")
    server_tool.input_buffer = ""

    logger.debug(
        "Server tool started: %s (ID: %s)", server_tool.active_name, server_tool.active_id
    )
    server_tool.start_time = None

    if tool_name in ("web_search", "web_fetch"):
        # Deliberately silent here: the query/url arrives a few deltas later, and the
        # status history keeps every line, so announcing a generic "Searching the
        # web..." now would leave a placeholder line stranded above the real one.
        if server_tool.in_code_execution:
            server_tool.had_web_tools = True

    elif tool_name == "code_execution":
        await ctx.status.running_code()
        await _finalize_open_code_block(ctx)

        server_tool.in_code_execution = True
        # Assume the dynamic web-filtering pass until a client tool_use proves the
        # model is calling our tools programmatically instead.
        server_tool.is_web_filtering = True
        server_tool.has_user_tools = False
        server_tool.had_web_tools = False
        server_tool.tool_calls_info = []
        server_tool.stream_start_idx = len(ctx.final_message)
        server_tool.current_code = ""
        server_tool.current_lang = "python"
        server_tool.start_time = time.time()

    elif tool_name in ("bash_code_execution", "text_editor_code_execution"):
        if tool_name == "bash_code_execution":
            await ctx.status.running_command()
        else:
            await ctx.status.editing_file()
        await _finalize_open_code_block(ctx)

        server_tool.current_code = ""
        server_tool.current_lang = "bash" if tool_name == "bash_code_execution" else "python"
        server_tool.start_time = time.time()

    elif tool_name == "advisor":
        await ctx.status.consulting_advisor()


async def _stream_code_preview(ctx: Any, code: str, lang: str) -> None:
    server_tool = ctx.state.server_tool
    server_tool.current_code = code
    server_tool.current_lang = lang
    block = ctx.pipe._format_code_execution_block(code, lang)
    await ctx.update_content_block(server_tool.last_block, block)
    server_tool.last_block = block


def _shows_code_preview(server_tool: Any) -> bool:
    return not server_tool.is_web_filtering or not server_tool.had_web_tools


async def handle_server_tool_input_delta(partial: str, ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    server_tool.input_buffer += partial
    tool_name = server_tool.active_name

    # The buffer is only parseable once the JSON is complete; every earlier delta
    # raises and is skipped.
    try:
        parsed = json.loads(server_tool.input_buffer)
    except (json.JSONDecodeError, ValueError):
        return

    if tool_name == "web_search":
        query = parsed.get("query")
        if query:
            # Announced here rather than at block start: this is the first moment the
            # status can say what is actually being searched for. emit()'s dedup
            # absorbs the repeats as the remaining deltas re-parse the same JSON.
            await ctx.status.searching_web(query)
            if query != ctx.state.text.current_search_query:
                logger.debug("Web search query complete (%dc)", len(query))
                ctx.state.text.current_search_query = query

    elif tool_name == "web_fetch":
        if parsed.get("url"):
            await ctx.status.fetching_url(parsed["url"])

    elif tool_name == "code_execution":
        if "code" in parsed:
            server_tool.code_execution_code = parsed["code"]
            if _shows_code_preview(server_tool):
                await _stream_code_preview(
                    ctx, parsed["code"], parsed.get("language", "python")
                )

    elif tool_name == "bash_code_execution":
        if "command" in parsed:
            server_tool.bash_command = parsed["command"]
            logger.debug("Bash execution command (%dc)", len(server_tool.bash_command))
            if _shows_code_preview(server_tool):
                await _stream_code_preview(ctx, parsed["command"], "bash")

    elif tool_name == "text_editor_code_execution":
        if "command" in parsed:
            server_tool.text_editor_command = parsed["command"]
        if "path" in parsed:
            server_tool.text_editor_file_path = parsed["path"]
        if "file_text" in parsed:
            server_tool.text_editor_file_content = parsed["file_text"]
            if server_tool.text_editor_command == "create" and server_tool.text_editor_file_content:
                file_ext = (
                    os.path.splitext(server_tool.text_editor_file_path)[1].lower()
                    if server_tool.text_editor_file_path
                    else ""
                )
                # Plain-text files render as prose further down, not as a code block.
                if file_ext not in TEXT_EXTENSIONS:
                    await _stream_code_preview(
                        ctx,
                        server_tool.text_editor_file_content,
                        EXT_TO_LANG.get(file_ext, "python"),
                    )

    elif tool_name in ("tool_search_tool_regex", "tool_search_tool_bm25"):
        if "query" in parsed:
            logger.debug("Tool search query (%dc)", len(str(parsed["query"])))
            await ctx.status.searching_tools(parsed["query"])


def _capture_last_code(server_tool: Any) -> None:
    tool_name = server_tool.active_name
    language = ""
    content = ""

    if tool_name == "bash_code_execution" and server_tool.bash_command:
        language = "bash"
        content = server_tool.bash_command
    elif (
        tool_name == "text_editor_code_execution"
        and server_tool.text_editor_command == "create"
        and server_tool.text_editor_file_content
    ):
        file_ext = (
            os.path.splitext(server_tool.text_editor_file_path)[1].lower()
            if server_tool.text_editor_file_path
            else ""
        )
        content = server_tool.text_editor_file_content
        # The sentinel makes the result renderer show prose rather than a code block.
        language = (
            "__inline_text__" if file_ext in TEXT_EXTENSIONS else EXT_TO_LANG.get(file_ext, "python")
        )
    elif tool_name == "code_execution" and server_tool.code_execution_code:
        language = "python"
        content = server_tool.code_execution_code

    if content:
        server_tool.last_code_language = language
        server_tool.last_code_content = content


async def handle_server_tool_use_block_stop(ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    logger.debug("Server tool block stopped: %s", server_tool.active_name)

    _capture_last_code(server_tool)

    if server_tool.active_name in SERVER_TOOLS_TO_PERSIST and server_tool.active_id:
        try:
            tool_input = json.loads(server_tool.input_buffer) if server_tool.input_buffer else {}
        except (json.JSONDecodeError, ValueError):
            tool_input = {}
        # A server tool called after a client tool_use in the same response runs
        # only after the client round trip: its result opens the NEXT assistant
        # message. Replay needs to know, or it moves the call there too.
        after_client = bool(ctx.state.tool_use.progress_blocks)
        persisted_block = ctx.pipe._format_server_tool_use_block(
            tool_name=server_tool.active_name,
            tool_use_id=server_tool.active_id,
            tool_input=tool_input,
            after_client=after_client,
        )
        await ctx.emit_block(persisted_block)
        # The matching *_tool_result block pops this to merge its output into the
        # same collapsible instead of emitting a second one next to it.
        server_tool.use_carriers[server_tool.active_id] = {
            "block": persisted_block,
            "tool_name": server_tool.active_name,
            "tool_input": tool_input,
            "after_client": after_client,
        }

    server_tool.active_name = None
    server_tool.active_id = None
    server_tool.input_buffer = ""
    server_tool.text_editor_file_content = ""
    server_tool.text_editor_file_path = ""
    server_tool.text_editor_command = ""
    server_tool.bash_command = ""
    server_tool.code_execution_code = ""
# END GENERATED SECTION: anthropic_pipe.response.server_tool

# BEGIN GENERATED SECTION: anthropic_pipe.response.code_execution_results
def _suppressed_as_web_filtering(server_tool: Any) -> bool:
    return server_tool.is_web_filtering and server_tool.had_web_tools


async def _download_links_for(files_output: Any, ctx: Any) -> list[str]:
    links: list[str] = []
    for file_obj in files_output or []:
        file_id = (
            file_obj.get("file_id")
            if isinstance(file_obj, dict)
            else getattr(file_obj, "file_id", None)
        )
        if file_id:
            links.append(
                await ctx.pipe._generate_file_download_link(
                    file_id=file_id,
                    api_key=ctx.api_key,
                    user_id=ctx.user.get("id", "unknown"),
                )
            )
    return links


async def _handle_bash_result(content_block: Any, ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    logger.debug("Processing bash_code_execution_tool_result")
    await ctx.pipe._persist_server_tool_result(
        content_block,
        "bash_code_execution_tool_result",
        ctx.emit_delta,
        summary_text="🖥️ bash result",
    )
    result_block = getattr(content_block, "content", None)
    if not result_block:
        return

    if getattr(result_block, "type", "") == "bash_code_execution_tool_result_error":
        error_code = getattr(result_block, "error_code", "unknown")
        logger.warning("bash_code_execution error: %s", error_code)
        await ctx.emit_block(f"⚠️ Code execution error: {error_code}")
        server_tool.last_code_content = ""
        return

    stdout = getattr(result_block, "stdout", "")
    stderr = getattr(result_block, "stderr", "")
    return_code = getattr(result_block, "return_code", None)
    download_links = await _download_links_for(getattr(result_block, "content", []), ctx)

    if not (stdout or stderr or return_code is not None or download_links):
        return

    if _suppressed_as_web_filtering(server_tool):
        logger.debug("Suppressed bash code execution block (web filtering)")
    else:
        duration = time.time() - server_tool.start_time if server_tool.start_time else None
        block = ctx.pipe._format_code_execution_block(
            server_tool.last_code_content,
            "bash",
            done=True,
            duration=duration,
            stdout=stdout,
            stderr=stderr,
            return_code=return_code,
            download_links=download_links,
        )
        await ctx.update_content_block(server_tool.last_block, block)
        server_tool.last_block = ""
    server_tool.last_code_content = ""


async def _handle_text_editor_result(content_block: Any, ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    logger.debug("Processing text_editor_code_execution_tool_result")
    await ctx.pipe._persist_server_tool_result(
        content_block,
        "text_editor_code_execution_tool_result",
        ctx.emit_delta,
        summary_text="✏️ text_editor result",
    )
    result_block = getattr(content_block, "content", None)
    if not result_block:
        return

    result_type = getattr(result_block, "type", "")
    logger.debug("Text editor result type: %s", result_type)

    if result_type == "text_editor_code_execution_tool_result_error":
        error_code = getattr(result_block, "error_code", "unknown")
        logger.warning("text_editor_code_execution error: %s", error_code)
        await ctx.emit_block(f"⚠️ Text editor error: {error_code}")
        server_tool.last_code_content = ""
        return

    if _suppressed_as_web_filtering(server_tool):
        logger.debug("Suppressed text editor block (web filtering)")
        server_tool.last_code_content = ""
    elif result_type == "text_editor_code_execution_create_result":
        if server_tool.last_code_content and server_tool.last_code_language == "__inline_text__":
            # Plain-text files read better as prose than inside a code block.
            await ctx.emit_delta(f"\n\n{server_tool.last_code_content}\n\n")
            server_tool.last_code_content = ""
            server_tool.last_code_language = ""
        elif server_tool.last_code_content:
            duration = time.time() - server_tool.start_time if server_tool.start_time else None
            block = ctx.pipe._format_code_execution_block(
                server_tool.last_code_content,
                server_tool.last_code_language or "python",
                done=True,
                duration=duration,
            )
            await ctx.update_content_block(server_tool.last_block, block)
            server_tool.last_block = ""
            server_tool.last_code_content = ""
    elif result_type == "text_editor_code_execution_view_result":
        content = getattr(result_block, "content", "")
        if content:
            await ctx.emit_delta(
                f"\n<details>\n<summary>📄 File Content</summary>\n\n```\n{content}\n```\n</details>\n"
            )


async def _handle_generic_code_result(content_block: Any, ctx: Any) -> None:
    server_tool = ctx.state.server_tool
    logger.debug("Processing code_execution_tool_result")
    await ctx.pipe._persist_server_tool_result(
        content_block,
        "code_execution_tool_result",
        ctx.emit_delta,
        summary_text="🐍 code_execution result",
    )
    result_block = getattr(content_block, "content", None)
    stdout = ""
    stderr = ""
    return_code = None
    download_links: list[str] = []

    if result_block:
        as_dict = isinstance(result_block, dict)
        result_block_type = (
            result_block.get("type", "") if as_dict else getattr(result_block, "type", "")
        )
        if result_block_type == "code_execution_tool_result_error":
            error_code = (
                result_block.get("error_code", "unknown") if as_dict
                else getattr(result_block, "error_code", "unknown")
            )
            logger.warning("code_execution error: %s", error_code)
            await ctx.emit_block(f"⚠️ Code execution error: {error_code}")
            server_tool.last_code_content = ""
            server_tool.in_code_execution = False
            server_tool.is_web_filtering = False
            return

        if as_dict:
            stdout = result_block.get("stdout", "")
            stderr = result_block.get("stderr", "")
            return_code = result_block.get("return_code", None)
            files_output = result_block.get("content", []) or []
        else:
            stdout = getattr(result_block, "stdout", "")
            stderr = getattr(result_block, "stderr", "")
            return_code = getattr(result_block, "return_code", None)
            files_output = getattr(result_block, "content", []) or []

        if files_output:
            logger.debug("Found %d generic code_execution file outputs", len(files_output))
        download_links = await _download_links_for(files_output, ctx)

    has_output = (
        stdout or stderr or return_code is not None
        or server_tool.tool_calls_info or download_links
    )
    if _suppressed_as_web_filtering(server_tool):
        logger.debug("Suppressed code_execution_tool_result (web filtering)")
        server_tool.last_code_content = ""
    elif has_output:
        duration = time.time() - server_tool.start_time if server_tool.start_time else None
        block = ctx.pipe._format_code_execution_block(
            server_tool.last_code_content or server_tool.current_code,
            "python",
            done=True,
            duration=duration,
            stdout=stdout,
            stderr=stderr,
            return_code=return_code,
            tool_calls_info=server_tool.tool_calls_info,
            download_links=download_links,
        )
        await ctx.update_content_block(server_tool.last_block, block)
        server_tool.last_block = ""
        server_tool.last_code_content = ""

    server_tool.end_code_execution()


_RESULT_HANDLERS = {
    "bash_code_execution_tool_result": _handle_bash_result,
    "text_editor_code_execution_tool_result": _handle_text_editor_result,
    "code_execution_tool_result": _handle_generic_code_result,
}


async def handle_code_execution_result_block_start(
    content_type: str, content_block: Any, ctx: Any
) -> None:
    handler = _RESULT_HANDLERS.get(content_type)
    if handler:
        await handler(content_block, ctx)
# END GENERATED SECTION: anthropic_pipe.response.code_execution_results

# BEGIN GENERATED SECTION: anthropic_pipe.response.web_tool_results
async def handle_web_tool_result_block_start(
    content_type: str,
    content_block: Any,
    ctx: Any,
) -> None:
    pipe = ctx.pipe
    server_tool_use_carriers = ctx.state.server_tool.use_carriers
    update_content_block = ctx.update_content_block
    if content_type == "web_search_tool_result":
        logger.debug(" Processing web search result event")
        content_items = getattr(content_block, "content", None)
        tool_use_id = getattr(content_block, "tool_use_id", "") or ""
        error_code = None
        if content_items and not isinstance(content_items, list):
            content_inner_type = getattr(content_items, "type", "")
            if content_inner_type == "web_search_tool_result_error":
                error_code = getattr(content_items, "error_code", "unknown")
        if error_code:
            error_msg = f"⚠️ Web search error: {error_code}"
            logger.warning("web_search error: %s", error_code)
            err_payload = {"type": "web_search_tool_result_error", "error_code": error_code}
            carrier_info = server_tool_use_carriers.pop(tool_use_id, None) if tool_use_id else None
            if carrier_info:
                merged = pipe._format_server_tool_use_block(
                    tool_name=carrier_info["tool_name"],
                    tool_use_id=tool_use_id,
                    tool_input=carrier_info["tool_input"],
                    after_client=carrier_info.get("after_client", False),
                    result_payload=err_payload,
                    result_block_type="web_search_tool_result",
                    result_summary=error_msg,
                    result_display_body=f"**{error_msg}** `{error_code}`",
                )
                await update_content_block(carrier_info["block"], merged)
        elif content_items and isinstance(content_items, list) and len(content_items) > 0:
            first_result = content_items[0] if content_items else None
            result_title = getattr(first_result, "title", "") if first_result else ""
            result_count = len(content_items)
            if result_title and result_count > 0:
                status_desc = f"Found {result_count} results - {result_title}"
                if result_count > 1:
                    status_desc += f" +{result_count-1} more"
            else:
                status_desc = "Web Search Complete"

            if tool_use_id:
                serialized_items = []
                display_lines = []
                for item in content_items:
                    if hasattr(item, "model_dump"):
                        item_d = item.model_dump(exclude_none=True)
                    elif isinstance(item, dict):
                        item_d = item
                    else:
                        continue
                    serialized_items.append(item_d)
                    title = item_d.get("title") or ""
                    url = item_d.get("url") or ""
                    if url:
                        display_lines.append(f"- [{html.escape(title or url)}]({url})")
                display_body = "\n".join(display_lines[:10])
                if status_desc:
                    display_body = f"**{status_desc}**\n\n{display_body}" if display_body else f"**{status_desc}**"
                # Hand the result urls to OpenWebUI's native web_search renderer so
                # the status line becomes a clickable source list instead of prose.
                await ctx.status.web_search_done(
                    [d.get("url") for d in serialized_items if d.get("url")],
                    query=ctx.state.text.current_search_query,
                )
                carrier_info = server_tool_use_carriers.pop(tool_use_id, None)
                if carrier_info:
                    merged = pipe._format_server_tool_use_block(
                        tool_name=carrier_info["tool_name"],
                        tool_use_id=tool_use_id,
                        tool_input=carrier_info["tool_input"],
                        after_client=carrier_info.get("after_client", False),
                        result_payload=serialized_items,
                        result_block_type="web_search_tool_result",
                        result_summary=status_desc,
                        result_display_body=display_body,
                    )
                    await update_content_block(carrier_info["block"], merged)
        return

    if content_type == "web_fetch_tool_result":
        logger.debug("Processing web_fetch_tool_result")
        result_content = getattr(content_block, "content", None)
        tool_use_id = getattr(content_block, "tool_use_id", "") or ""
        error_code = None
        if result_content:
            content_type_inner = getattr(result_content, "type", "")
            if content_type_inner == "web_fetch_tool_error":
                error_code = getattr(result_content, "error_code", "unknown")
        if error_code:
            if tool_use_id:
                err_payload = {"type": "web_fetch_tool_error", "error_code": error_code}
                carrier_info = server_tool_use_carriers.pop(tool_use_id, None)
                if carrier_info:
                    merged = pipe._format_server_tool_use_block(
                        tool_name=carrier_info["tool_name"],
                        tool_use_id=tool_use_id,
                        tool_input=carrier_info["tool_input"],
                        after_client=carrier_info.get("after_client", False),
                        result_payload=err_payload,
                        result_block_type="web_fetch_tool_result",
                        result_summary=f"🌐 Fetch failed: {error_code}",
                        result_display_body=f"**🌐 Fetch failed:** `{error_code}`",
                    )
                    await update_content_block(carrier_info["block"], merged)
        elif tool_use_id and result_content is not None:
            if hasattr(result_content, "model_dump"):
                serialized = result_content.model_dump(exclude_none=True)
            elif isinstance(result_content, dict):
                serialized = result_content
            else:
                serialized = None
            if serialized is not None:
                fetch_url = serialized.get("url") or "" if isinstance(serialized, dict) else ""
                display_body = f"**🌐 URL fetched:** {fetch_url}" if fetch_url else "**🌐 URL fetched**"
                carrier_info = server_tool_use_carriers.pop(tool_use_id, None)
                if carrier_info:
                    merged = pipe._format_server_tool_use_block(
                        tool_name=carrier_info["tool_name"],
                        tool_use_id=tool_use_id,
                        tool_input=carrier_info["tool_input"],
                        after_client=carrier_info.get("after_client", False),
                        result_payload=serialized,
                        result_block_type="web_fetch_tool_result",
                        result_summary=f"🌐 URL fetched: {fetch_url}" if fetch_url else "🌐 URL fetched",
                        result_display_body=display_body,
                    )
                    await update_content_block(carrier_info["block"], merged)
# END GENERATED SECTION: anthropic_pipe.response.web_tool_results

# BEGIN GENERATED SECTION: anthropic_pipe.response.internal_tool_results
def _serialize_content_payload(content: Any) -> Any:
    if content is not None:
        if hasattr(content, "model_dump"):
            try:
                return content.model_dump(exclude_none=True, mode="json")
            except Exception:
                try:
                    return content.model_dump(exclude_none=True)
                except Exception:
                    return None
        if isinstance(content, dict):
            return content
    return None


def _extract_advisor_text(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, list):
        return "".join(_extract_advisor_text(part) for part in content)
    text = getattr(content, "text", None)
    if text is None and isinstance(content, dict):
        text = content.get("text")
    return (text or "").strip()



async def handle_advisor_result_block_start(content_block: Any, ctx: Any) -> None:
    pipe = ctx.pipe
    server_tool_use_carriers = ctx.state.server_tool.use_carriers
    update_content_block = ctx.update_content_block
    emit_delta = ctx.emit_delta
    logger.debug(" Processing advisor result event")
    tool_use_id = getattr(content_block, "tool_use_id", "") or ""
    content = getattr(content_block, "content", None)
    inner_type = (
        getattr(content, "type", "")
        if content is not None and hasattr(content, "type")
        else (content.get("type", "") if isinstance(content, dict) else "")
    )
    serialized_content = _serialize_content_payload(content) or {}

    if inner_type == "advisor_tool_result_error":
        error_code = (
            getattr(content, "error_code", "unknown")
            if hasattr(content, "error_code")
            else (content.get("error_code", "unknown") if isinstance(content, dict) else "unknown")
        )
        status_desc = f"🧑‍⚖️ Advisor error: {error_code}"
        display_body = f"**{status_desc}** `{html.escape(error_code)}`"
        logger.warning("advisor error: %s", error_code)
    elif inner_type == "advisor_redacted_result":
        status_desc = "🧑‍⚖️ Advisor: (redacted)"
        display_body = (
            "**🧑‍⚖️ Advisor consulted** _(encrypted output; "
            "content is decrypted server-side on the next turn)_"
        )
    else:
        advice_text = _extract_advisor_text(content)
        logger.info(
            "advisor result: inner_type=%s text_len=%d", inner_type, len(advice_text)
        )
        preview = advice_text.strip().splitlines()[0] if advice_text.strip() else ""
        status_desc = f"🧑‍⚖️ Advisor: {preview[:80]}" if preview else "🧑‍⚖️ Advisor consulted"
        display_body = advice_text.strip() if advice_text.strip() else "**🧑‍⚖️ Advisor consulted** _(empty response)_"

    if tool_use_id:
        carrier_info = server_tool_use_carriers.pop(tool_use_id, None)
        if carrier_info:
            merged = pipe._format_server_tool_use_block(
                tool_name=carrier_info["tool_name"],
                tool_use_id=tool_use_id,
                tool_input=carrier_info["tool_input"],
                after_client=carrier_info.get("after_client", False),
                result_payload=serialized_content,
                result_block_type="advisor_tool_result",
                result_summary=status_desc,
                result_display_body=display_body,
            )
            await update_content_block(carrier_info["block"], merged)
        else:
            standalone = pipe._format_server_tool_result_block(
                block_type="advisor_tool_result",
                tool_use_id=tool_use_id,
                content_payload=serialized_content,
                display_body=display_body,
                summary_text=status_desc,
            )
            await ctx.emit_block(standalone)


async def handle_tool_search_result_block_start(content_block: Any, ctx: Any) -> None:
    pipe = ctx.pipe
    server_tool_use_carriers = ctx.state.server_tool.use_carriers
    update_content_block = ctx.update_content_block
    emit_delta = ctx.emit_delta
    logger.debug(" Processing tool search result event")
    tool_use_id = getattr(content_block, "tool_use_id", "") or ""
    content_obj = getattr(content_block, "content", None)
    tool_references = []
    if content_obj:
        if hasattr(content_obj, "tool_references"):
            tool_references = getattr(content_obj, "tool_references", []) or []
        elif isinstance(content_obj, dict):
            tool_references = content_obj.get("tool_references", []) or []
    tool_names = []
    for ref in tool_references:
        if hasattr(ref, "tool_name"):
            tool_names.append(getattr(ref, "tool_name", "unknown"))
        elif isinstance(ref, dict):
            tool_names.append(ref.get("tool_name", "unknown"))

    if tool_names:
        status_desc = (
            f"🧰 Found {len(tool_names)} tool(s): "
            f"{', '.join(tool_names[:5])}"
            + (f" +{len(tool_names)-5} more" if len(tool_names) > 5 else "")
        )
    else:
        status_desc = "🧰 Tool search: no matching tools"
    display_body = status_desc

    serialized_content = _serialize_content_payload(content_obj)
    if serialized_content is None:
        serialized_content = {
            "tool_references": [
                {"type": "tool_reference", "tool_name": name}
                for name in tool_names
            ],
        }

    if tool_use_id:
        carrier_info = server_tool_use_carriers.pop(tool_use_id, None)
        if carrier_info:
            merged = pipe._format_server_tool_use_block(
                tool_name=carrier_info["tool_name"],
                tool_use_id=tool_use_id,
                tool_input=carrier_info["tool_input"],
                after_client=carrier_info.get("after_client", False),
                result_payload=serialized_content,
                result_block_type="tool_search_tool_result",
                result_summary=status_desc,
                result_display_body=display_body,
            )
            await update_content_block(carrier_info["block"], merged)
        else:
            standalone = pipe._format_server_tool_result_block(
                block_type="tool_search_tool_result",
                tool_use_id=tool_use_id,
                content_payload=serialized_content,
                display_body=display_body,
                summary_text=status_desc,
            )
            await ctx.emit_block(standalone)
# END GENERATED SECTION: anthropic_pipe.response.internal_tool_results

# BEGIN GENERATED SECTION: anthropic_pipe.response.tito_guard
TITO_GUARD_MODEL = "claude-haiku-5-5"

# Readability limits for the elderly reader. The rule text and the local
# pre-check read these same numbers, so they cannot drift apart.
MAX_SENTENCES = 3  # per paragraph, line or list item
MAX_SENTENCE_WORDS = 25  # whitespace tokens in one sentence
MAX_UNIT_WORDS = 45  # whitespace tokens in one paragraph, line or list item

_TITO_GUARD_RULES_TEMPLATE = """You fix a reply from "Tito", an old Vietnamese friend talking to "anh Đính" on a phone. Make the SMALLEST edits so all rules hold. NEVER change facts, numbers, dates, names, places, prices, links, or meaning. NEVER add new information.

1. Exactly ONE question, as the very last sentence, ending with "?". Remove or turn other questions into statements. If there is no question, add ONE short warm question that fits the reply. A "?" inside the English line anh is meant to say out loud does not count as Tito's question.
2. Tito calls himself "Tito", never "tôi"/"em"/"con". Dad = "anh" / "anh Đính". Mom = "chị Ngân". Son = "thằng Tùng". Never "Tony", never "ông" for Dad.
3. No talk about tools, data, systems, records, AI, or "bịa/nói bậy". If the reply says it cannot look something up, replace that with a light friend line ("trí nhớ Tito dạo này như cá vàng").
4. No offer of things Tito can't do: calendar entries, ringing reminders, phone calls. Replace with "để Tito ghi ra cho anh nhớ nha".
5. No telling him to sleep, rest, stop, or "để mai" unless he said he is tired.
6. No flattery opener about his question ("câu hỏi hay", "đúng ý").
7. No lecture or moralizing sentence; keep facts.
8. Paragraphs: 1 to {MAX_SENTENCES} short sentences, about {MAX_SENTENCE_WORDS} words max each, blank line between. No long dashes (— –); use commas or periods. Each line or paragraph, including each list item: 1 to {MAX_SENTENCES} short sentences, about {MAX_SENTENCE_WORDS} words max each. A very short sentence is fine for emphasis or a new topic. Lists are fine.
9. Do not quote poems.
10. Write every sentence in Vietnamese. Translate or paraphrase any English sentence or English quote into natural Vietnamese. Keep English only for: names, brands, model names, short terms anh needs to recognise (e.g. title, smog, KBB), URLs, and ONE short English line meant for anh to say out loud (e.g. a bargaining line) — keep that line in English with its Vietnamese meaning right after in parentheses.

If the text contains a marker like [[TITO-KEEP-1]], keep every marker exactly where it is, exactly once, and do not change it.
Return JSON only: {"ok": true} if nothing breaks, else {"ok": false, "edited": "<the full fixed text>"}."""

TITO_GUARD_RULES = _TITO_GUARD_RULES_TEMPLATE.replace(
    "{MAX_SENTENCES}", str(MAX_SENTENCES)
).replace("{MAX_SENTENCE_WORDS}", str(MAX_SENTENCE_WORDS))

# Invisible parts of the persisted message. Matched spans are never sent to
# Haiku and are re-inserted from the original string, so they cannot drift.
_HIDDEN_PATTERNS = (
    # Any collapsible: tool calls, reasoning, code interpreter, cache trace,
    # cache diagnostics, compaction.
    re.compile(r"\n?<details\b[^>]*>.*?</details>\n?", re.DOTALL),
    # Invisible markdown link-reference carriers (encrypted server-tool blocks).
    re.compile(r"^[ ]{0,3}\[anthropic-hidden[^\]]*\]:[^\n]*(?:\n|$)", re.MULTILINE),
    # Inline metadata markers (file anchors, container id, cache-diagnostics id).
    re.compile(r"[ ]?\[\]\(anthropic:[^)]*\)[ ]?"),
)

# Marker the model must keep in place between prose fragments. It is checked
# before the edit is accepted, so a dropped or altered marker rejects the edit.
_TITO_GUARD_SENTINEL = "\n\n[[TITO-KEEP-{n}]]\n\n"

# Local pre-check: these are the cheap signals that a rule may be broken.
_FORBIDDEN_WORDS_RE = re.compile(
    r"công cụ|dữ liệu|hệ thống|bịa|nói bậy|trí tuệ nhân tạo|đi ngủ|để mai",
    re.IGNORECASE,
)
# "AI" is only the acronym: a case-insensitive match would hit the everyday
# Vietnamese word "ai" (who) in almost every reply.
_AI_ACRONYM_RE = re.compile(r"\bAI\b")
# A sentence ends at . ! or ? followed by a space; a closing straight or curly
# double quote right after the mark still ends it ("...hôm nay." Anh ăn?).
_SENTENCE_END_RE = re.compile(r'[.!?]["”]?(?=\s)')

_NUMBER_RE = re.compile(r"\d+(?:[.,:/-]\d+)*")
_URL_RE = re.compile(r"https?://[^\s<>\"']+")
_DIGIT_TOKEN_RE = re.compile(r"\S*\d\S*")

# English trigger and quote exemptions. A quote of at most 12 words is a short
# line anh says out loud, so it is exempt; a longer one is still checked.
_SHORT_QUOTE_WORDS = 12
_ENGLISH_RUN_WORDS = 5
_QUOTE_RE = re.compile(r'"([^"\n]*)"|“([^”\n]*)”')
_NON_ASCII_LATIN_RE = re.compile(r"[À-ỹ]")  # Vietnamese and other accented letters
_CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
_MD_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\([^)\n]*\)")
_ENGLISH_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_WORD_EDGE_CHARS = "*_~#>-+.,!?;:()[]{}\"'“”‘’`"
# A list item line: "- x", "* x" or "1. x" (the marker must be followed by a space).
_LIST_ITEM_RE = re.compile(r"(?:[-*]|\d+\.)\s+")


def _hidden_spans(content: str) -> list:
    spans = []
    for pattern in _HIDDEN_PATTERNS:
        spans.extend((match.start(), match.end()) for match in pattern.finditer(content))
    spans.sort()
    merged = []
    for start, end in spans:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def split_visible(content: str) -> list:
    if not content:
        return []
    segments = []
    cursor = 0
    for start, end in _hidden_spans(content):
        if start > cursor:
            segments.append((True, content[cursor:start]))
        segments.append((False, content[start:end]))
        cursor = end
    if cursor < len(content):
        segments.append((True, content[cursor:]))
    return segments


def visible_text(segments: list) -> str:
    return "".join(text for is_visible, text in segments if is_visible)


def tito_guard_layout(segments: list) -> tuple:
    visible = [text for is_visible, text in segments if is_visible]
    if not visible:
        return "", []
    sentinels = [
        _TITO_GUARD_SENTINEL.format(n=index)
        for index in range(1, len(visible))
    ]
    parts = [visible[0]]
    for sentinel, text in zip(sentinels, visible[1:]):
        parts.append(sentinel)
        parts.append(text)
    return "".join(parts), sentinels


def tito_guard_rebuild(segments: list, edited: str) -> "str | None":
    expected = sum(1 for is_visible, _ in segments if is_visible)
    if not expected:
        return None
    sentinels = [
        _TITO_GUARD_SENTINEL.format(n=index) for index in range(1, expected)
    ]
    edited_visible = []
    rest = edited
    for sentinel in sentinels:
        if rest.count(sentinel) != 1:
            return None
        head, _, rest = rest.partition(sentinel)
        edited_visible.append(head)
    edited_visible.append(rest)
    if len(edited_visible) != expected:
        return None

    parts = []
    visible_index = 0
    for is_visible, text in segments:
        if is_visible:
            parts.append(edited_visible[visible_index])
            visible_index += 1
        else:
            parts.append(text)
    return _CARRIER_NEEDS_BLANK_RE.sub("\\1\n\n", "".join(parts))


# A link-reference carrier only stays invisible after a BLANK line (see
# formatting._format_hidden_block). The edit path can eat that blank line
# (sentinel partition, model trimming), which renders the base64 as text.
_CARRIER_NEEDS_BLANK_RE = re.compile(r"([^\n])\n?(?=[ ]{0,3}\[anthropic-hidden[^\]]*\]:)")


def _strip_short_quotes(text: str, english_only: bool = False) -> str:

    def blank(match: "re.Match") -> str:
        inner = match.group(1) if match.group(1) is not None else match.group(2)
        if len(inner.split()) > _SHORT_QUOTE_WORDS:
            return match.group(0)
        if english_only and _NON_ASCII_LATIN_RE.search(inner):
            return match.group(0)
        return " "

    return _QUOTE_RE.sub(blank, text)


# Unaccented Vietnamese words that are ASCII but are not English: they break a run.
_VI_PLAIN_TOKENS = frozenset(
    "anh chi cho nha hay ra xe xem coi tin ban ba ma la co con em ong nay tito".split()
)
# A run needs at least this many of these English function words to count.
_ENGLISH_FUNCTION_WORDS = frozenset(
    "the a an is are was be to of and for with you your if in on at this that it "
    "from by or not can will have has would take please do does what how".split()
)
_ENGLISH_FUNCTION_MIN = 2


def _has_english_run(text: str) -> bool:
    run = []
    for raw in text.split():
        word = raw.strip(_WORD_EDGE_CHARS)
        lowered = word.lower()
        if word and _ENGLISH_WORD_RE.fullmatch(word) and lowered not in _VI_PLAIN_TOKENS:
            run.append(lowered)
            if (
                len(run) >= _ENGLISH_RUN_WORDS
                and sum(w in _ENGLISH_FUNCTION_WORDS for w in run) >= _ENGLISH_FUNCTION_MIN
            ):
                return True
        else:
            run = []
    return False


def _english_scan_text(text: str) -> str:
    text = _CODE_FENCE_RE.sub(" ", text)
    text = _CODE_SPAN_RE.sub(" ", text)
    text = _MD_LINK_RE.sub(" ", text)
    text = _URL_RE.sub(" ", text)
    return _strip_short_quotes(text)


def _rule_units(paragraph: str) -> list:
    units = []
    plain = []
    for line in paragraph.split("\n"):
        item = line.strip()
        if _LIST_ITEM_RE.match(item):
            if plain:
                units.append("\n".join(plain))
                plain = []
            units.append(_LIST_ITEM_RE.sub("", item, count=1))
        else:
            plain.append(line)
    if plain:
        units.append("\n".join(plain))
    return units


# Trailing sentence punctuation that a URL token may carry ("...values.").
_URL_TAIL_RE = re.compile(r"[.,;:!?)\]}'\"]*$")


def _blank_urls(text: str) -> str:
    return _URL_RE.sub(lambda m: " " + _URL_TAIL_RE.search(m.group(0)).group(0), text)


def _long_unit(unit: str) -> bool:
    counted = _strip_short_quotes(_blank_urls(unit), english_only=True).strip()
    if not counted:
        return False
    sentences = [part for part in _SENTENCE_END_RE.split(counted) if part.strip()]
    if len(sentences) > MAX_SENTENCES:
        return True
    if any(len(sentence.split()) > MAX_SENTENCE_WORDS for sentence in sentences):
        return True
    return len(counted.split()) > MAX_UNIT_WORDS


def tito_guard_trigger(text: str) -> "str | None":
    if not text or not text.strip():
        return None
    stripped = text.rstrip(" *\t\r\n")
    if not stripped.endswith("?"):
        return "no_final_question"
    if _strip_short_quotes(text, english_only=True).count("?") > 1:
        return "multiple_questions"
    if re.search(r"\btôi\b", text, re.IGNORECASE):
        return "first_person"
    if "\u2014" in text or "\u2013" in text:
        return "long_dash"
    if _FORBIDDEN_WORDS_RE.search(text) or _AI_ACRONYM_RE.search(text):
        return "forbidden_word"
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        for unit in _rule_units(paragraph):
            if _long_unit(unit):
                return "long_paragraph"
    if _has_english_run(_english_scan_text(text)):
        return "english_sentence"
    return None


def _safety_tokens(original: str) -> set:
    tokens = set(_NUMBER_RE.findall(original))
    tokens.update(
        url.rstrip(".,;:!?)]}'\"") for url in _URL_RE.findall(original)
    )
    for token in _DIGIT_TOKEN_RE.findall(original):
        tokens.add(token.strip(".,;:!?)]}'\"("))
    return {token for token in tokens if token}


def tito_guard_safety_ok(original: str, edited: str) -> bool:
    return all(token in edited for token in _safety_tokens(original))


def _parse_guard_json(text: str):
    candidate = (text or "").strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```[A-Za-z]*\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    try:
        data = json.loads(candidate)
        return data if isinstance(data, dict) else None
    except (TypeError, ValueError):
        pass
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        data = json.loads(candidate[start : end + 1])
    except (TypeError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _guard_response_text(response) -> str:
    parts = []
    for block in getattr(response, "content", None) or []:
        if isinstance(block, dict):
            if block.get("type") == "text":
                parts.append(block.get("text", "") or "")
        elif getattr(block, "type", None) == "text":
            parts.append(getattr(block, "text", "") or "")
    return "".join(parts)


async def guard_verdict(client, visible_text: str, usage_sink: "list | None" = None) -> tuple:
    if not visible_text or not visible_text.strip():
        return ("kept_ok", None)

    response = await client.messages.create(
        model=TITO_GUARD_MODEL,
        max_tokens=min(8192, max(256, len(visible_text) * 2)),
        thinking={"type": "disabled"},
        system=TITO_GUARD_RULES,
        messages=[{"role": "user", "content": visible_text}],
    )
    if usage_sink is not None:
        usage_sink.append((TITO_GUARD_MODEL, getattr(response, "usage", None)))

    data = _parse_guard_json(_guard_response_text(response))
    if data is None:
        return ("kept_parse", None)
    if data.get("ok") is not False:
        return ("kept_ok", None)
    edited = data.get("edited")
    if not isinstance(edited, str) or not edited.strip():
        return ("kept_parse", None)
    if not tito_guard_safety_ok(visible_text, edited):
        return ("kept_safety", None)
    return ("replace", edited)


async def guard(client, visible_text: str):
    outcome, edited = await guard_verdict(client, visible_text)
    return edited if outcome == "replace" else None
# END GENERATED SECTION: anthropic_pipe.response.tito_guard

# BEGIN GENERATED SECTION: anthropic_pipe.shared.pricing
class ModelPricing:
    # Rate card in USD per million tokens, keyed by base (suffix-stripped) id.
    # Source: platform.claude.com/docs/en/about-claude/pricing (verified
    # 2026-10-08). The API does not expose pricing anywhere (/v1/models carries
    # capabilities and limits only), so this table is the only source and the
    # MODEL_PRICING_OVERRIDES valve is how admins patch it between releases.
    #
    # Only `input` and `output` are mandatory. The cache rates default to
    # Anthropic's standard multipliers on the input price and are spelled out
    # only where a model deviates. `fast_input` / `fast_output` are the
    # fast-mode rates for the models that offer it.
    #
    # Models priced by prompt length add `long_context_threshold` plus
    # `long_input` / `long_output` (cache rates again derive from
    # `long_input`). A call whose full prompt -- uncached input, cache writes
    # and cache reads -- exceeds the threshold bills ALL its tokens, output
    # included, at the long rates.
    RATES = {
        # Cache reads on Fable/Mythos 5.1 are 0.025x instead of 0.1x.
        "claude-fable-5-1": {"input": 10.0, "output": 50.0, "cache_read": 0.25},
        "claude-mythos-5-1": {"input": 10.0, "output": 50.0, "cache_read": 0.25},
        "claude-fable-5": {"input": 10.0, "output": 50.0},
        "claude-mythos-5": {"input": 10.0, "output": 50.0},
        # Cache reads on Opus/Sonnet 5.5 are 0.05x instead of 0.1x.
        "claude-opus-5-5": {
            "input": 4.0,
            "output": 20.0,
            "cache_read": 0.20,
            "fast_input": 8.0,
            "fast_output": 40.0,
        },
        "claude-sonnet-5-5": {"input": 2.0, "output": 10.0, "cache_read": 0.10},
        "claude-haiku-5-5": {
            "input": 0.10,
            "output": 0.50,
            "long_context_threshold": 100_000,
            "long_input": 0.50,
            "long_output": 2.50,
        },
        "claude-opus-5": {"input": 5.0, "output": 25.0, "fast_input": 10.0, "fast_output": 50.0},
        "claude-opus-4-8": {"input": 5.0, "output": 25.0, "fast_input": 10.0, "fast_output": 50.0},
        "claude-opus-4-7": {"input": 5.0, "output": 25.0},
        "claude-opus-4-6": {"input": 5.0, "output": 25.0},
        "claude-opus-4-5": {"input": 5.0, "output": 25.0},
        "claude-sonnet-5": {"input": 2.0, "output": 10.0},
        "claude-sonnet-4-6": {"input": 3.0, "output": 15.0},
        "claude-sonnet-4-5": {"input": 3.0, "output": 15.0},
        "claude-haiku-4-5": {"input": 1.0, "output": 5.0},
        # Retired on the Claude API but still served by Bedrock / Google Cloud
        # proxies. Haiku 3.5 is listed under both id orderings Anthropic used.
        "claude-opus-4-1": {"input": 15.0, "output": 75.0},
        "claude-opus-4": {"input": 15.0, "output": 75.0},
        "claude-sonnet-4": {"input": 3.0, "output": 15.0},
        "claude-haiku-3-5": {"input": 0.8, "output": 4.0},
        "claude-3-5-haiku": {"input": 0.8, "output": 4.0},
    }

    # Multipliers relative to the base input price.
    CACHE_WRITE_5M_MULTIPLIER = 1.25
    CACHE_WRITE_1H_MULTIPLIER = 2.0
    CACHE_READ_MULTIPLIER = 0.1
    # `inference_geo: "us"` applies to every token category.
    US_RESIDENCY_MULTIPLIER = 1.1
    # Web search is billed per request on top of tokens ($10 per 1,000).
    # Web fetch and code execution alongside web tools are free.
    WEB_SEARCH_REQUEST_USD = 0.01

    RATE_KEYS = (
        "input",
        "output",
        "cache_write_5m",
        "cache_write_1h",
        "cache_read",
        "fast_input",
        "fast_output",
        "long_context_threshold",
        "long_input",
        "long_output",
        "long_cache_write_5m",
        "long_cache_write_1h",
        "long_cache_read",
    )

    # Token categories of one API call, as recorded in `_call_log`.
    TOKEN_KEYS = ("input", "output", "cache_write_5m", "cache_write_1h", "cache_read")

    def __init__(self, overrides_json: str = ""):
        self._overrides = self._parse_overrides(overrides_json)

    @classmethod
    def _parse_overrides(cls, raw: str) -> dict:
        raw = (raw or "").strip()
        if not raw:
            return {}
        try:
            overrides = json.loads(raw)
            if not isinstance(overrides, dict):
                raise ValueError("top level must be an object keyed by model id")
            parsed: dict = {}
            for model_id, patch in overrides.items():
                if not isinstance(patch, dict):
                    raise ValueError(f"{model_id!r}: expected an object of rates")
                parsed[model_id] = {
                    k: float(v) for k, v in patch.items() if k in cls.RATE_KEYS and v is not None
                }
            return parsed
        except (ValueError, TypeError) as e:
            logger.warning(f"Ignoring MODEL_PRICING_OVERRIDES: {e}")
            return {}

    @staticmethod
    def _normalize(model_name: str) -> str:
        # Endpoints without aliases hand out dated ids ("claude-opus-5-20260301").
        # Same rule as Pipe._normalize_model_name; duplicated because this class
        # is a module-level section compiled above `class Pipe`.
        return re.sub(r"-\d{8}$", "", model_name)

    def rates_for(self, model_name: str) -> Optional[dict]:
        normalized = self._normalize(model_name)
        base = self.RATES.get(model_name) or self.RATES.get(normalized)
        rates: dict = dict(base) if base else {}
        patch = self._overrides.get(model_name) or self._overrides.get(normalized)
        if patch:
            rates.update(patch)

        if "input" not in rates or "output" not in rates:
            return None
        self._derive_cache_rates(rates, "")
        if rates.get("long_context_threshold") and "long_input" in rates and "long_output" in rates:
            self._derive_cache_rates(rates, "long_")
        else:
            for key in [k for k in rates if k.startswith("long_")]:
                del rates[key]
        return rates

    @classmethod
    def _derive_cache_rates(cls, rates: dict, prefix: str) -> None:
        base = rates[f"{prefix}input"]
        rates.setdefault(f"{prefix}cache_write_5m", base * cls.CACHE_WRITE_5M_MULTIPLIER)
        rates.setdefault(f"{prefix}cache_write_1h", base * cls.CACHE_WRITE_1H_MULTIPLIER)
        rates.setdefault(f"{prefix}cache_read", base * cls.CACHE_READ_MULTIPLIER)

    @staticmethod
    def record_call(
        total_usage: dict,
        *,
        input_tokens: int,
        output_tokens: int,
        cache_write_5m: int,
        cache_write_1h: int,
        cache_read: int,
    ) -> None:
        total_usage.setdefault("_call_log", []).append(
            {
                "prompt": input_tokens + cache_write_5m + cache_write_1h + cache_read,
                "input": input_tokens,
                "output": output_tokens,
                "cache_write_5m": cache_write_5m,
                "cache_write_1h": cache_write_1h,
                "cache_read": cache_read,
            }
        )

    @staticmethod
    def update_call_output(total_usage: dict, output_tokens: int) -> None:
        call_log = total_usage.get("_call_log")
        if call_log:
            call_log[-1]["output"] = output_tokens

    @staticmethod
    def record_billing_modifiers(usage: Any, total_usage: dict) -> None:
        if not usage:
            return
        if getattr(usage, "speed", None) == "fast":
            call_log = total_usage.get("_call_log")
            if call_log:
                call_log[-1]["fast"] = True
        if getattr(usage, "inference_geo", None) == "us":
            total_usage["_geo_us"] = 1

    def _call_rates(self, rates: dict, *, fast: bool, long: bool) -> dict:
        prefix = "long_" if long else ""
        call_rates = {key: rates[f"{prefix}{key}"] for key in self.TOKEN_KEYS}
        if fast and "fast_input" in rates and "fast_output" in rates:
            input_scale = rates["fast_input"] / rates["input"] if rates["input"] else 1.0
            output_scale = rates["fast_output"] / rates["output"] if rates["output"] else 1.0
            call_rates = {
                key: rate * (output_scale if key == "output" else input_scale)
                for key, rate in call_rates.items()
            }
        return call_rates

    @staticmethod
    def _field(obj: Any, name: str, default: Any = None) -> Any:
        if isinstance(obj, dict):
            return obj.get(name, default)
        return getattr(obj, name, default)

    @classmethod
    def record_advisor_iterations(cls, usage: Any, total_usage: dict, prior: Optional[dict]) -> dict:
        snapshot: dict = {}
        for entry in cls._field(usage, "iterations", None) or ():
            if cls._field(entry, "type") != "advisor_message":
                continue
            model = cls._field(entry, "model")
            if not isinstance(model, str) or not model:
                continue
            cache_creation = cls._field(entry, "cache_creation")
            write_5m = cls._field(cache_creation, "ephemeral_5m_input_tokens") if cache_creation else None
            write_1h = cls._field(cache_creation, "ephemeral_1h_input_tokens") if cache_creation else None
            if write_5m is None and write_1h is None:
                write_5m = cls._field(entry, "cache_creation_input_tokens")
            acc = snapshot.setdefault(model, dict.fromkeys(cls.TOKEN_KEYS, 0))
            for key, value in (
                ("input", cls._field(entry, "input_tokens")),
                ("output", cls._field(entry, "output_tokens")),
                ("cache_write_5m", write_5m),
                ("cache_write_1h", write_1h),
                ("cache_read", cls._field(entry, "cache_read_input_tokens")),
            ):
                acc[key] += value if isinstance(value, (int, float)) else 0
        prior = prior or {}
        tally = total_usage.setdefault("_advisor", {})
        for model, acc in snapshot.items():
            before = prior.get(model, {})
            dest = tally.setdefault(model, dict.fromkeys(cls.TOKEN_KEYS, 0))
            for key in cls.TOKEN_KEYS:
                dest[key] += max(acc[key] - before.get(key, 0), 0)
        return snapshot

    def price_call(self, model_name: str, usage: Any) -> Optional[float]:
        rates = self.rates_for(model_name)
        if not rates or usage is None:
            return None
        tally: dict = {}
        self.record_call(
            tally,
            input_tokens=self._field(usage, "input_tokens", 0) or 0,
            output_tokens=self._field(usage, "output_tokens", 0) or 0,
            cache_write_5m=self._field(usage, "cache_creation_input_tokens", 0) or 0,
            cache_write_1h=0,
            cache_read=self._field(usage, "cache_read_input_tokens", 0) or 0,
        )
        call = tally["_call_log"][0]
        threshold = rates.get("long_context_threshold")
        call_rates = self._call_rates(
            rates, fast=False, long=bool(threshold) and call["prompt"] > threshold
        )
        total = sum(call[key] * call_rates[key] for key in self.TOKEN_KEYS)
        return round(total / 1_000_000, 6)

    def breakdown(self, model_name: str, total_usage: dict) -> Optional[dict]:
        rates = self.rates_for(model_name)
        if not rates:
            return None

        # Cache writes split by TTL when the API reported the breakdown; the
        # undifferentiated counter is the fallback for endpoints that do not.
        write_5m = total_usage.get("_cache_write_5m", 0)
        write_1h = total_usage.get("_cache_write_1h", 0)
        if not write_5m and not write_1h:
            write_5m = total_usage.get("cache_creation_input_tokens", 0)

        tokens = {
            "input": total_usage.get("input_tokens", 0),
            "output": total_usage.get("output_tokens", 0),
            "cache_write_5m": write_5m,
            "cache_write_1h": write_1h,
            "cache_read": total_usage.get("cache_read_input_tokens", 0),
        }

        # The aggregates stay the source of truth for the totals; the call log
        # only identifies the calls billed at a non-standard rate (fast, or
        # over the prompt-length threshold). Whatever it does not claim is
        # billed at the standard rates.
        token_components = dict.fromkeys(self.TOKEN_KEYS, 0.0)
        claimed = dict.fromkeys(self.TOKEN_KEYS, 0)
        threshold = rates.get("long_context_threshold")
        for call in total_usage.get("_call_log", ()):
            fast = bool(call.get("fast"))
            long = bool(threshold) and call.get("prompt", 0) > threshold
            if not fast and not long:
                continue
            call_rates = self._call_rates(rates, fast=fast, long=long)
            for key in self.TOKEN_KEYS:
                token_components[key] += call.get(key, 0) * call_rates[key]
                claimed[key] += call.get(key, 0)
        standard = self._call_rates(rates, fast=False, long=False)
        for key in self.TOKEN_KEYS:
            token_components[key] += max(tokens[key] - claimed[key], 0) * standard[key]

        geo = self.US_RESIDENCY_MULTIPLIER if total_usage.get("_geo_us") else 1.0
        components = {
            name: amount * geo / 1_000_000 for name, amount in token_components.items()
        }
        components["web_search"] = (
            total_usage.get("_web_search_requests", 0) * self.WEB_SEARCH_REQUEST_USD
        )
        advisor_usd = 0.0
        for adv_model, adv_tokens in (total_usage.get("_advisor") or {}).items():
            adv_rates = self.rates_for(adv_model)
            if not adv_rates:
                logger.debug(f"No rate card for advisor model {adv_model}; advisor cost skipped")
                continue
            adv_call = self._call_rates(adv_rates, fast=False, long=False)
            advisor_usd += (
                sum(adv_tokens.get(k, 0) * adv_call[k] for k in self.TOKEN_KEYS) * geo / 1_000_000
            )
        components["advisor"] = advisor_usd
        rounded = {name: round(amount, 6) for name, amount in components.items()}
        return {name: amount for name, amount in rounded.items() if amount}

    def estimate(self, model_name: str, total_usage: dict) -> Optional[float]:
        components = self.breakdown(model_name, total_usage)
        if components is None:
            return None
        return round(sum(components.values()), 6)

    @staticmethod
    def format_usd(cost: float) -> str:
        if cost >= 1:
            return f"${cost:.2f}"
        if cost >= 0.01:
            return f"${cost:.3f}"
        return f"${cost:.4f}"
# END GENERATED SECTION: anthropic_pipe.shared.pricing

class Pipe:
    API_VERSION = "2026-10-21"  # also the default of anthropic SDK 2.x
    _DEFAULT_API_BASE = "https://api.anthropic.com"

    # Capability overrides for fields NOT available from the /v1/models API.
    # The API now provides: max_tokens, max_input_tokens, capabilities (thinking, effort, vision, etc.)
    # These overrides only contain flags that must be derived from model identity.
    # Static max-output-token fallbacks, used ONLY when the /v1/models API does not
    # report max_tokens (custom/Azure endpoints, ENABLED_MODELS manual ids). The
    # live API value always wins for direct Anthropic. Keyed by base (suffix-stripped) id.
    MODEL_MAX_TOKENS_FALLBACK = {
        "claude-opus-5-5": 128000,
        "claude-sonnet-5-5": 128000,
        "claude-opus-5": 128000,
        "claude-opus-4-8": 128000,
        "claude-opus-4-7": 128000,
        "claude-opus-4-6": 128000,
        "claude-opus-4-5": 64000,
        "claude-sonnet-5": 128000,
        "claude-sonnet-4-6": 128000,
        "claude-sonnet-4-5": 64000,
        "claude-fable-5": 128000,
        "claude-mythos-5": 128000,
        "claude-fable-5-1": 128000,
        "claude-mythos-5-1": 128000,
        "claude-haiku-5-5": 128000,
        "claude-haiku-4-5": 64000,
    }

    # Static context-window fallbacks for the 1M-context models, used ONLY when
    # /v1/models does not report max_input_tokens (custom/Azure endpoints,
    # ENABLED_MODELS manual ids). The live API value always wins; the generic
    # default stays 200k.
    # The 1M window is generally available on the current models and billed at
    # the 200k rate, so no beta header gates it any more. Values mirror
    # max_input_tokens as reported by /v1/models (verified 2026-08-10); Haiku 4.5
    # and Opus 4.5 are the 200k exceptions and stay on the generic default.
    MODEL_CONTEXT_LENGTH_FALLBACK = {
        "claude-opus-5-5": 1000000,
        "claude-sonnet-5-5": 1000000,
        "claude-opus-5": 1000000,
        "claude-sonnet-5": 1000000,
        "claude-fable-5": 1000000,
        "claude-mythos-5": 1000000,
        "claude-fable-5-1": 1000000,
        "claude-mythos-5-1": 1000000,
        "claude-opus-4-8": 1000000,
        "claude-opus-4-7": 1000000,
        "claude-opus-4-6": 1000000,
        "claude-sonnet-4-6": 1000000,
        "claude-sonnet-4-5": 1000000,
        "claude-haiku-5-5": 1000000,
    }

    # Identity-keyed capability fixups, applied on top of whatever /v1/models
    # reports (and on top of the static defaults when it reports nothing).
    #
    # `supports_adaptive_thinking` is listed here even though the API does
    # advertise it: get_model_info's static fallback has to default it to False,
    # and endpoints that serve no capability metadata (Azure and other proxies,
    # or ids named manually via ENABLED_MODELS) never overwrite that. The pipe
    # then sends explicit `budget_tokens` thinking to a model that wants
    # `thinking:{"type":"adaptive"}` -- which the API rejects. Pinning it per identity makes those endpoints
    # behave like the direct one.
    MODEL_CAPABILITY_OVERRIDES = {
        # Fable 5.1 / Mythos 5.1 reject tool_choice "tool" and "any" with a 400
        # (auto/none unchanged). /v1/models does not report that, so it is
        # pinned by identity; Mythos mirrors Fable (see the parity note below).
        "claude-fable-5-1": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
            "supports_forced_tool_choice": False,
        },
        "claude-mythos-5-1": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
            "supports_forced_tool_choice": False,
        },
         "claude-fable-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
         # Deliberately identical to claude-fable-5, its sibling: no account we
         # can query is entitled to Mythos, so its capabilities cannot be read
         # off /v1/models. Keep the two in lockstep rather than guessing
         # separately (locked in by a parity test).
         "claude-mythos-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
        # No capability fixups of their own, but they still need the structured
        # outputs pin: task requests fire on a freshly loaded Pipe whose API
        # capability cache is still empty, and Haiku 4.5 is a selectable
        # MEMORY_REVIEW_MODEL. All three report structured_outputs support and
        # no adaptive thinking (verified 2026-08-10).
        "claude-haiku-4-5": {
            "supports_structured_outputs": True,
        },
        "claude-opus-4-5": {
            "supports_structured_outputs": True,
        },
        "claude-sonnet-4-5": {
            "supports_structured_outputs": True,
        },
        "claude-opus-5-5": {
            "supports_dynamic_filtering": True,
            "supports_fast_mode": True,
            "supports_compaction": True,
            "supports_thinking": True,
            "supports_adaptive_thinking": True,
            "supports_effort": True,
            "supports_effort_xhigh": True,
            "supports_effort_max": True,
            "supports_structured_outputs": True,
            # Adaptive thinking is always on: thinking:{"type":"disabled"} and
            # {"type":"enabled"} both 400. Effort is the only control.
            "thinking_always_on": True,
            # tool_choice "tool" / "any" 400 on this model; only auto / none.
            "supports_forced_tool_choice": False,
        },
        "claude-opus-5": {
            "supports_dynamic_filtering": True,
            "supports_fast_mode": True,
            # Fast mode still a research preview here (GA only on Opus 5.5).
            "fast_mode_beta": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
            # Opus 5 runs with thinking ON unless thinking:{"type":"disabled"}
            # is sent explicitly. Disabling is rejected at effort xhigh/max.
            "thinking_on_by_default": True,
        },
        "claude-sonnet-5-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_thinking": True,
            "supports_adaptive_thinking": True,
            "supports_effort": True,
            "supports_effort_xhigh": True,
            "supports_effort_max": True,
            "supports_structured_outputs": True,
            "thinking_on_by_default": True,
            # thinking:{"type":"disabled"} 400s; the lowest setting is
            # between_tools (no up-front thinking, effort low..high only).
            "thinking_off_type": "between_tools",
            # tool_choice "tool" / "any" 400 on this model; only auto / none.
            "supports_forced_tool_choice": False,
        },
        "claude-sonnet-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
            "thinking_on_by_default": True,
        },
        "claude-haiku-5-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_thinking": True,
            "supports_adaptive_thinking": True,
            "supports_effort": True,
            "supports_effort_xhigh": True,
            "supports_effort_max": True,
            "supports_structured_outputs": True,
            # Thinks unless thinking:{"type":"disabled"} is sent; disabling is
            # rejected at effort xhigh/max (same rule as Opus 5).
            "thinking_on_by_default": True,
            # No server-side fallback: "default" stays declined and a pinned
            # fallback model 400s.
            "supports_refusal_fallback": False,
        },
        "claude-opus-4-8": {
            "supports_dynamic_filtering": True,
            "supports_fast_mode": True,
            "fast_mode_beta": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
        "claude-opus-4-7": {
            "supports_dynamic_filtering": True,
            # Fast mode removed for Opus 4.7 (2026-07-24): speed:"fast" now
            # returns an error instead of falling back to standard speed.
            # Use Opus 5 or Opus 4.8 for fast mode.
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
        "claude-opus-4-6": {
            "supports_dynamic_filtering": True,
            # Fast mode removed for Opus 4.6 (2026-06-29): speed:"fast" is now a
            # silent no-op billed at standard rate. Don't send it. Use Opus 4.8.
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
        "claude-sonnet-4-6": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
    }

    # Cached model capabilities from API (populated by get_anthropic_models)
    _api_capabilities_cache: Dict[str, dict] = {}
    _api_capabilities_cache_ts: float = 0.0
    # Fingerprint of the connection settings the cached model list was fetched
    # with. A changed key, base URL, workspace or allow-list must invalidate the
    # cache immediately -- otherwise pointing the pipe at a different endpoint
    # keeps serving the previous endpoint's models until the TTL expires.
    _api_capabilities_cache_sig: str = ""

    TOOL_CALL_TIMEOUT = 120  # Default; overridden by valve TOOL_CALL_TIMEOUT

    # =========================================================================
    # MODEL INFO & INITIALIZATION
    # =========================================================================



    class Valves(BaseModel):
        ANTHROPIC_API_KEY: EncryptedStr = Field(
            default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", "Your API Key Here"),
            description="Anthropic API key. Defaults to the ANTHROPIC_API_KEY environment variable when set. "
            "Stored encrypted when WEBUI_SECRET_KEY is set.",
        )
        ANTHROPIC_BASE_URL: str = Field(
            default="https://api.anthropic.com",
            description="Custom base URL for the Anthropic API (e.g. a proxy, Azure, or an "
            "aws-external-anthropic 'Claude on AWS' endpoint).",
        )
        ENABLED_MODELS: str = Field(
            default="",
            description="Comma-separated model ids to expose (e.g. 'claude-opus-4-8,claude-sonnet-5'). "
            "Bypasses /v1/models auto-discovery — required for endpoints without it (Azure, some proxies). "
            "Empty = auto-discover from the API.",
        )
        ANTHROPIC_WORKSPACE_ID: str = Field(
            default="",
            description="AWS 'Claude on AWS' workspace id. When set, sent as the 'anthropic-workspace-id' "
            "header on every request. Required when ANTHROPIC_BASE_URL points at an aws-external-anthropic endpoint.",
        )
        TITO_QUIET_UI: bool = Field(
            default=True,
            description="Hide status lines, sources and info notifications when the request model is Tito "
            "(tito.TITO_MODEL_ID). Errors still show.",
        )
        TITO_OUTPUT_GUARD: bool = Field(
            default=True,
            description="After a Tito reply finishes, one Haiku check looks for rule breaks in the visible text "
            "(one final question, no 'tôi', no long dashes, short paragraphs, no tool/AI talk) and replaces the "
            "message once with a minimal fix. Hidden blocks and metadata markers are kept byte-for-byte. "
            "Errors never affect the reply.",
        )
        TITO_IMAGE_MAX_PX: int = Field(
            default=0,
            ge=0,
            description="Tito only. When > 0, base64 images in the outgoing request whose longest side is larger "
            "are resized to this many pixels (aspect kept, LANCZOS). JPEG q85 unless the image has transparency. "
            "0 = off. A failing image is sent unchanged and logged as one WARNING without content.",
        )
        TITO_VN_REMINDER: str = Field(
            default="",
            description="Tito only. Text appended as one extra block to the last user message of the first "
            "request of each turn, after the prompt-cache breakpoints, so the cached prefix never changes. "
            "Empty = off. Not logged.",
        )
        MIMI_VN_REMINDER: str = Field(
            default="",
            description="Mimi only. Same as TITO_VN_REMINDER, for the mimi model. Empty = off. Not logged.",
        )
        MIMI_GOOSE_INJECT: str = Field(
            default="First meeting with bạn. After the answer, Mimi mentions her new friend once, warmly and briefly: a white goose, soft and squishy, whose neck flops when hugged.",
            description="Mimi only. One-turn text on the first user turn of a chat, for a user with no earlier "
            "mimi chat (goose once per person). Empty = off. Not logged.",
        )
        MIMI_BEAR_INJECT: str = Field(
            default="If the mood is light and there is room, Mimi adds one short line of news from the bear forest, her neighbors in the Đà Lạt pines. In health, money or sad moments, the answer and bạn come first and the forest stays quiet.",
            description="Mimi only. One-turn text on the first user turn of a chat picked by MIMI_BEAR_RATE, when "
            "no goose fired. Empty = off. Not logged.",
        )
        MIMI_BEAR_RATE: int = Field(
            default=10,
            ge=0,
            description="Mimi only. About 1 in N chats gets the bear injection (deterministic per chat id). "
            "0 = off.",
        )
        TITO_DECIDE: bool = Field(
            default=False,
            description="Tito only. Shadow mode: per turn, score the input flags and the pure_vn output "
            "check with OpenRouter MSD-1 and log [TITO] decide lines. No effect on the reply. Off = no call.",
        )
        TITO_DECIDE_MODEL: str = Field(
            default="~typesafe/jev-latest",
            description="Tito only. Main model id for the TITO_DECIDE calls (OpenRouter decisions endpoint).",
        )
        TITO_DECIDE_FALLBACK_MODEL: str = Field(
            default="microsoft/microsoft-decision-1.1-20261117",
            description="Tito only. Fallback model id for TITO_DECIDE, asked only when the main model call fails.",
        )
        TITO_DECIDE_KEY: EncryptedStr = Field(
            default="",
            description="Tito only. OpenRouter API key for TITO_DECIDE. Stored encrypted when "
            "WEBUI_SECRET_KEY is set. Never logged.",
        )
        TITO_DECIDE_TIMEOUT_MS: int = Field(
            default=1500,
            ge=100,
            description="Tito only. Timeout in milliseconds for the TITO_DECIDE calls, overall and per flag. "
            "A timeout falls back to the regex for that flag.",
        )
        TITO_DECIDE_INJECT: bool = Field(
            default=False,
            description="Tito only. Needs TITO_DECIDE. Awaits the input flags before the main call (up to "
            "TITO_DECIDE_TIMEOUT_MS) and adds one line per flag that passes its threshold to the per-turn "
            "block, after the cache breakpoints. Timeout or regex fallback adds nothing. Off = log only.",
        )
        TITO_INTENT_ENABLED: bool = Field(
            default=True,
            description="Mimi only. Rewrite intent gate: before the main call, ask the decision ladder whether "
            "she wants a message written or translated, and in which language. Fails open. Needs at least "
            "one TITO_INTENT key. Off = no call.",
        )
        TITO_INTENT_OPENCODE_KEY: EncryptedStr = Field(
            default="",
            description="Mimi only. OpenCode key for the intent gate rungs 1 and 2. Empty = env "
            "TITO_INTENT_OPENCODE_KEY, then env OPENCODE_API_KEY; still empty = those rungs are skipped. Stored encrypted when "
            "WEBUI_SECRET_KEY is set. Never logged.",
        )
        TITO_INTENT_OPENROUTER_KEY: EncryptedStr = Field(
            default="",
            description="Mimi only. OpenRouter key for the intent gate rungs 3 to 5. Empty = env "
            "TITO_INTENT_OPENROUTER_KEY; still empty = those rungs are skipped. Stored encrypted when "
            "WEBUI_SECRET_KEY is set. Never logged.",
        )
        TITO_INTENT_SKIP: str = Field(
            default="",
            description="Mimi only. Comma-separated rung numbers the intent gate skips, e.g. \"1,3\". "
            "Rungs: 1 OpenCode jev-1.14, 2 OpenCode gemini-decision-1, 3 OpenRouter typesafe/jev-1.14, "
            "4 OpenRouter google/gemini-decision-1, 5 OpenRouter microsoft/microsoft-decision-1.1.",
        )
        TITO_INTENT_RUNG_TIMEOUT_MS: int = Field(
            default=800,
            ge=100,
            description="Mimi only. Timeout in milliseconds per rung of the intent gate.",
        )
        TITO_INTENT_TOTAL_TIMEOUT_MS: int = Field(
            default=1500,
            ge=100,
            description="Mimi only. Total budget in milliseconds for the intent gate (all rungs of one call). "
            "When it runs out the turn proceeds as a normal Mimi turn.",
        )
        TITO_INTENT_THRESHOLDS: str = Field(
            default='{"default": {"rw": 0.5, "ex": 0.5, "vi": 0.65, "dialog": 0.25}, '
            '"jev-1.14": {"rw": 0.5, "ex": 0.5, "vi": 0.65, "dialog": 0.25}, '
            '"gemini-decision-1": {"rw": 0.5, "ex": 0.5, "vi": 0.65, "dialog": 0.25}, '
            '"microsoft-decision-1.1": {"rw": 0.5, "ex": 0.5, "vi": 0.65, "dialog": 0.25}}',
            description="Mimi only. JSON map, decision model that answered (full id such as "
            "\"typesafe/jev-1.14\", the short id after the slash, or \"default\") to thresholds: rw (rewrite "
            "at or below this = normal Mimi), ex (explicit English at or above = English), vi (Vietnamese at or "
            "above = Vietnamese), dialog (Vietnamese above this = ask her; at or below = English).",
        )
        ENABLE_FAST_MODE: bool = Field(
            default=False,
            description="Enable Fast Mode for Opus Models (Opus 5.5 / 5 / 4.8). Up to 2.5x faster output at higher costs",
        )
        REFUSAL_FALLBACK: Literal[
            "off",
            "default",
            "claude-opus-5-5",
            "claude-opus-5",
            "claude-opus-4-8",
            "claude-sonnet-5-5",
            "claude-sonnet-5",
            "claude-haiku-4-5",
        ] = Field(
            default="off",
            description=(
                "Retry server-side on another model when the safety classifier refuses a "
                "request, instead of returning the refusal. 'default' lets Anthropic pick the "
                "recommended model per refusal category; picking a model pins that one. "
                "Claude API only — ignored on Bedrock / Vertex / Foundry endpoints and "
                "for Haiku 5.5, which has no server-side fallback."
            ),
        )
        ENABLE_INTERLEAVED_THINKING: bool = Field(
            default=True,
            description="Claude can generate thinking blocks between tool calls instead of only at the end.",
        )
        WEB_SEARCH: bool = Field(
            default=True,
            description="Enable web search tool for Claude models. Use Anthropic Web Search Toggle Function for fine grained control",
        )
        WEB_FETCH: bool = Field(
            default=True,
            description="Allows Claude to fetch and analyze content from URLs.",
        )
        MAX_TOOL_CALLS: int = Field(
            default=15,
            ge=1,
            le=9999,
            description="Maximum number of tool execution loops allowed per request.",
        )
        MAX_RETRIES: int = Field(
            default=3,
            ge=0,
            le=50,
            description="Maximum number of retries for failed requests (due to rate limiting, transient errors or connection issues)",
        )
        CACHE_CONTROL: Literal[
            "cache disabled",
            "cache tools array only",
            "cache tools array and system prompt",
            "cache tools array, system prompt and messages",
        ] = Field(
            default="cache tools array, system prompt and messages",
            description="Cache control scope for prompts",
        )
        CACHE_TTL: Literal["5 minutes", "1 hour"] = Field(
            default="5 minutes",
            description="How long should a cache be kept? 1 hour has increased costs",
        )
        CACHE_TTL_FOR_TOOLS_AND_SYSTEM_PROMT: Literal["same as CACHE_TTL", "5 minutes", "1 hour"] = Field(
            default="same as CACHE_TTL",
            description=(
                "Separate cache lifetime for the tools array and system prompt. These "
                "rarely change between turns, so a 1 hour TTL usually pays off there even "
                "when messages stay at 5 minutes. Cache writes cost 1.25x at 5 minutes and "
                "2x at 1 hour, so 1 hour needs ~3 reads to break even instead of 2."
            ),
        )
        MEMORY_REVIEW_MODEL: Literal[
            "claude-haiku-4-5",
            "claude-haiku-5-5",
            "claude-sonnet-5",
            "claude-sonnet-5-5",
            "claude-opus-4-8",
            "claude-opus-5",
            "claude-opus-5-5",
            "same as chat model",
        ] = Field(
            default="claude-haiku-5-5",
            description=(
                "Model used for OpenWebUI's background memory review "
                "(ENABLE_MEMORY_BACKGROUND_REVIEW). OpenWebUI runs that review on the "
                "chat model, which means Opus prices for a bookkeeping job. The task is "
                "'read a transcript, emit a small JSON patch' — Haiku handles it. "
                "Set 'same as chat model' to keep OpenWebUI's own behaviour."
            ),
        )
        WEB_SEARCH_USER_CITY: str = Field(
            default="",
            description="User's city for web search.",
        )
        WEB_SEARCH_USER_REGION: str = Field(
            default="",
            description="User's region/state for web search",
        )
        WEB_SEARCH_USER_COUNTRY: str = Field(
            default="",
            description="User's country code for web search",
        )
        WEB_SEARCH_USER_TIMEZONE: str = Field(
            default="",
            description="User's timezone for web search.",
        )
        ENABLE_PROGRAMMATIC_TOOL_CALLING: bool = Field(
            default=False,
            description="Claude can call tools from within code execution, more latency but more efficient on long running tasks with many tool calls.",
        )
        ENABLE_BASH_TOOL: bool = Field(
            default=False,
            description="EXPERIMENTAL: Enable Claude's native bash tool (bash_20250124) in OpenTerminal",
        )
        BASH_TOOL_TIMEOUT: int = Field(
            default=120,
            ge=5,
            le=900,
            description="Max seconds to wait for an Open Terminal bash command to finish before returning the partial output. Open Terminal's run_command is async — the pipe polls get_process_status until completion or this timeout.",
        )
        ENABLE_TEXT_EDITOR_TOOL: bool = Field(
            default=False,
            description="EXPERIMENTAL: Use Claude's native text editor tool (text_editor_20250728 / str_replace_based_edit_tool) in OpenTerminal",
        )
        TEXT_EDITOR_MAX_CHARACTERS: int = Field(
            default=10000,
            ge=1000,
            le=200000,
            description="Max characters returned by text_editor `view` command before truncation (Anthropic-side truncation via `max_characters`).",
        )
        DATA_RESIDENCY: Literal["global", "us"] = Field(
            default="global",
            description='Data residency for API requests. "us" has 1.1x the Token Cost.',
        )
        REQUEST_TIMEOUT: int = Field(
            default=300,
            ge=30,
            le=9999,
            description="Request timeout in seconds for Anthropic API calls.",
        )
        TOOL_CALL_TIMEOUT: int = Field(
            default=30,
            ge=10,
            le=9999,
            description="Timeout in seconds for individual tool call execution.",
        )
        ENABLE_CACHE_DIAGNOSTICS: bool = Field(
            default=False,
            description="Enable Cache Diagnostics. For debugging and development only"
        )
        MODEL_CACHE_TTL_MINUTES: int = Field(
            default=1440,
            ge=0,
            le=43200,
            description="How long the discovered model list and its capabilities are "
            "cached, in minutes (default 1440 = 24h). Set to 0 to re-fetch on every "
            "model list render — useful right after Anthropic ships a new model. "
            "Changing the API key, base URL, workspace or ENABLED_MODELS always "
            "refreshes immediately, regardless of this setting.",
        )
        MODEL_PRICING_OVERRIDES: str = Field(
            default="",
            description="JSON patch for the built-in price table used by the SHOW_COST estimate, in USD per "
            "million tokens, keyed by model id. Keys: input, output, cache_write_5m, cache_write_1h, "
            "cache_read, fast_input, fast_output; omitted cache rates derive from `input` at Anthropic's "
            "standard multipliers (1.25x / 2x / 0.1x). Prompt-length pricing (Haiku 5.5): "
            "long_context_threshold plus long_input / long_output (long_cache_* optional), applied to every "
            "API call whose prompt exceeds the threshold. Example: "
            '{"claude-sonnet-5": {"input": 3, "output": 15}, "my-proxy-model": {"input": 1, "output": 5}}. '
            "Anthropic does not publish prices through the API, so this is how to track price changes "
            "or a negotiated rate without waiting for a pipe release.",
        )

    class UserValves(BaseModel):
        ENABLE_CODE_EXECUTION: bool = Field(
            default=False,
            description="Tito: let the model run code in Anthropic's hosted sandbox (billed).",
        )
        ANTHROPIC_API_KEY: EncryptedStr = Field(
            default="",
            description="Overrides the admin-configured API key. "
            "Stored encrypted when WEBUI_SECRET_KEY is set.",
        )
        ENABLE_THINKING: bool = Field(
            default=False,
            description="Enable Extended Thinking",
        )
        THINKING_BUDGET_TOKENS: int = Field(
            default=8192,
            ge=1024,
            le=64000,
            description="Thinking budget tokens",
        )
        THINKING_DISPLAY: Literal["summarized", "omitted", "updates"] = Field(
            default="omitted",
            description="'summarized' returns summarized thinking, 'omitted' hides thinking in favor of faster time-to-first-text, 'updates' (beta) hides reasoning but shows the short progress updates Fable 5 / 5.1, Opus 5.5 and Sonnet 5.5 write before each tool call.",
        )
        EFFORT: Literal["low", "medium", "high", "xhigh", "max"] = Field(
            default="high",
            description="How much effort should be applied to answer the next requestEffort level for this user. Also controllable via OpenWebUI's reasoning_effort parameter.",
        )
        USE_PDF_NATIVE_UPLOAD: bool = Field(
            default=True,
            description="Upload PDFs as native base64 documents instead of RAG text extraction. Only applies to 'Use Full Document' mode.",
        )
        HIDE_BLOCKS: List[str] = Field(
            default=[],
            json_schema_extra={
                "input": {
                    "type": "multiselect",
                    "options": [
                        "web_search",
                        "web_fetch",
                        "tool_search",
                        "advisor",
                        "code_execution",
                        "compaction",
                    ],
                }
            },
            description=(
                "Content block types to hide from your chat. A hidden block's "
                "collapsible is not rendered at all — its progress is reported by "
                "the status line instead. The block is still replayed to the API, "
                "so hiding it does not change the model's view of the conversation."
            ),
        )

        @field_validator("HIDE_BLOCKS", mode="before")
        @classmethod
        def _coerce_hide_blocks(cls, v):
            """Accept the pre-v0.9.25 comma-separated string form.

            HIDE_BLOCKS used to be a `str`. Existing users have one stored, and
            OpenWebUI validates the whole UserValves model on every save — so
            without this, a saved `""` makes *every* valve update fail with a
            400 until the user manually clears the field.
            """
            if isinstance(v, str):
                return [part.strip() for part in v.split(",") if part.strip()]
            return v
        SHOW_TOKEN_COUNT: Literal["Off", "On", "With Cache"] = Field(
            default="Off",
            description="Show context window progress after each response. 'With Cache' also shows cache read/write tokens.",
        )
        SHOW_COST: bool = Field(
            default=True,
            description="Report the estimated USD cost of the turn as `cost_usd` plus a per-component "
            "`cost_breakdown_usd` (input, output, cache writes/reads, web search) in the message usage "
            "(visible in the message info tooltip and persisted for analytics) and, when SHOW_TOKEN_COUNT "
            "is on, in the status line. Based on Anthropic list prices for the model, including cache "
            "writes/reads, fast mode, US data residency and web searches; negotiated or third-party-proxy "
            "rates are not known to the pipe unless the admin sets MODEL_PRICING_OVERRIDES.",
        )
        WEB_SEARCH_MAX_USES: int = Field(
            default=5,
            ge=1,
            le=20,
            description="Maximum number of web searches",
        )
        WEB_FETCH_MAX_USES: int = Field(
            default=5,
            ge=1,
            le=20,
            description="Maximum number of web fetch requests per conversation turn",
        )
        WEB_SEARCH_USER_CITY: str = Field(
            default="",
            description="User's city for web search.",
        )
        WEB_SEARCH_USER_REGION: str = Field(
            default="",
            description="User's region/state for web search",
        )
        WEB_SEARCH_USER_COUNTRY: str = Field(
            default="",
            description="User's country code for web search",
        )
        WEB_SEARCH_USER_TIMEZONE: str = Field(
            default="",
            description="User's timezone for web search.",
        )
        ENABLE_DYNAMIC_FILTERING: bool = Field(
            default=False,
            description="Use dynamic filtering for web search/fetch. Trades speed (~60s vs ~7s) for context efficiency.",
        )
        ENABLE_TOOL_SEARCH: bool = Field(
            default=True,
            description="Enables a tool to search for tools before use. Trades latency for token efficiency. Wins over OpenWebUI's own Tool Search (Admin > Interface): the tools OpenWebUI holds back go out with Claude's native deferred loading and its search_tools / call_tool are dropped. Off: OpenWebUI's Tool Search runs unchanged if it is on, otherwise no tool search at all.",
        )
        TOOL_SEARCH_TYPE: Literal["regex", "bm25"] = Field(
            default="bm25",
            description="Type of tool search: 'regex' for pattern matching or 'bm25' for natural language search.",
        )
        TOOL_SEARCH_MAX_DESCRIPTION_LENGTH: int = Field(
            default=100,
            ge=10,
            le=10000,
            description="Tools with longer JSON definitions characters will be deferred.",
        )
        TOOL_SEARCH_EXCLUDE_TOOLS: List[str] = Field(
            default=list(DEFAULT_TOOL_SEARCH_EXCLUDE_TOOLS),
            json_schema_extra={
                "input": {
                    "type": "multiselect",
                    "options": list(DEFAULT_TOOL_SEARCH_EXCLUDE_TOOLS),
                }
            },
            description="Excluded Tools are always loaded. Anthropic tools and OpenWebUI-native tools (builtin + Open Terminal) are excluded by default.",
        )
        # Advisor tool (advisor-tool-2026-03-01) — per-user
        ENABLE_ADVISOR_TOOL: bool = Field(
            default=False,
            description="Enable the Advisor tool. A faster executor model consults a stronger advisor model mid-generation for strategic guidance.",
        )
        ADVISOR_MODEL: Literal["claude-opus-4-7", "claude-opus-4-8", "claude-opus-5", "claude-opus-5-5", "claude-fable-5", "claude-mythos-5", "claude-fable-5-1", "claude-mythos-5-1", "claude-sonnet-5-5"] = Field(
            default="claude-opus-5",
            description="Advisor model ID.",
        )
        ADVISOR_MAX_USES: int = Field(
            default=0,
            ge=0,
            le=100,
            description="Max advisor calls per request (0 = unlimited).",
        )
        ADVISOR_CACHING: Literal["off", "5m", "1h"] = Field(
            default="off",
            description="Enable prompt caching for the advisor's own transcript across calls within a conversation.",
        )
        # Files API and Skills Settings
        USE_FILES_API: bool = Field(
            default=False,
            description="Upload files to Anthropic Files API for code execution access. Overrides native PDF upload. Required for Anthropic API Skills to access attached files; can also be forced by the Files API Toggle or Companion Filter metadata.",
        )
        SKILLS: List[str] = Field(
            default=[],
            description="Anthropic API Skills to use (e.g., 'pptx', 'xlsx', 'docx', 'pdf' or custom skill IDs). These are not OpenWebUI Skills. Skills require Anthropic code_execution; attached files require USE_FILES_API or the Files API Toggle / Companion Filter.",
        )
        ENABLE_COMPACTION: bool = Field(
            default=False,
            description="Enable automatic context compaction. When input tokens exceed the trigger threshold, the API summarizes older conversation context to save tokens. If OpenWebUI's own Context Compaction (Admin > Interface) is enabled, it runs first and wins: the pipe detects its summary and does not compact a second time. Turn one of the two off; both at once is wasted work.",
        )
        COMPACTION_TRIGGER_TOKENS: int = Field(
            default=50000,
            ge=50000,
            le=1000000,
            description="Token count that triggers compaction. Must be at least 50,000.",
        )
        COMPACTION_INSTRUCTIONS: str = Field(
            default="",
            description="Custom summarization instructions for compaction. Replaces the default prompt entirely when set.",
        )
        TOOL_RESULT_MAX_TOKENS: int = Field(
            default=50000,
            ge=0,
            description="Backstop against runaway non-image client tool results: text tool output "
            "estimated over this many tokens (len//4) is truncated with a note. 0 disables the guard. "
            "Image blocks (converted from data:image;base64 tool output) are exempt.",
        )

    def __init__(self):
        """Initialize pipe identity, valves, and per-instance caches."""
        self.type = "manifold"
        self.id = "anthropic"
        self.valves = self.Valves()
        self.logger = logger
        self._validated_skills_cache: Dict[str, Dict[str, Optional[Dict[str, Any]]]] = (
            {}
        )
        # Per-chat_id cache of last request's messages[] signature list,
        # used by _log_message_hash_diff to identify byte-drift between turns
        # that invalidates the Anthropic prompt cache.
        self._cache_diff_state: Dict[str, List[Tuple[str, str, str]]] = {}
        # Per-chat_id cache of the last Anthropic response id. Used by the cache
        # diagnostics beta (`cache-diagnosis-2026-04-07`) to pass
        # `diagnostics.previous_message_id` on the next turn so the API can
        # report where the prompt-cache prefix diverged.
        self._cache_diagnostics_state: Dict[str, str] = {}

    # COMPILED PIPE METHOD GROUPS INSERTION POINT
    # BEGIN GENERATED SECTION: anthropic_pipe.pipe_method_groups
    def _cache_control_marker(self, scope: str = "messages") -> dict:
        """Return the cache_control dict for one breakpoint scope.

        `tools_system` may run a longer TTL than `messages`: the tools array and
        system prompt are stable across turns, so a 1h entry pays for its doubled
        write cost, while messages change every turn and would just re-pay it.

        The API requires longer TTLs to sit *before* shorter ones in the prompt
        (render order is tools -> system -> messages), so tools/system may be
        longer than messages but never shorter. A configuration that inverts that
        is clamped to the messages TTL rather than sent and silently mis-billed.

        Tito (P6) pins tools/system markers to a 1h TTL regardless of the valve.
        Tito's message breakpoints follow ``TITO_CONFIG["cache"]["messages_ttl"]``:
        ``"5m"`` gives a plain 5-minute marker (no ``ttl`` key); when the key is
        absent they stay 1h as before. 1h tools/system markers precede the 5m
        message markers in the prompt, so the ordering rule above still holds.
        """
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        if _tito_cv is not None and _tito_cv.get():
            _cfg_fn = getattr(self, "_tito_config", None)
            _tito_cache = (_cfg_fn() if _cfg_fn else {}).get("cache") or {}
            if scope == "messages" and _tito_cache.get("messages_ttl") == "5m":
                return {"type": "ephemeral"}
            return {"type": "ephemeral", "ttl": "1h"}

        setting = self.valves.CACHE_TTL
        if scope == "tools_system":
            override = getattr(self.valves, "CACHE_TTL_FOR_TOOLS_AND_SYSTEM_PROMT", "same as CACHE_TTL")
            if override != "same as CACHE_TTL":
                if override == "5 minutes" and self.valves.CACHE_TTL == "1 hour":
                    logger.warning(
                        "CACHE_TTL_FOR_TOOLS_AND_SYSTEM_PROMT=5 minutes with CACHE_TTL=1 hour is not a "
                        "valid ordering (longer TTLs must come first); using 1 hour for "
                        "tools/system instead."
                    )
                else:
                    setting = override

        marker = {"type": "ephemeral"}
        if setting == "1 hour":
            marker["ttl"] = "1h"
        return marker

    @staticmethod
    def _dump_sdk_obj(obj: Any) -> Any:
        """Recursively convert an Anthropic SDK object (or plain dict/list) to a
        plain Python structure suitable for JSON serialisation."""
        if obj is None:
            return None
        if hasattr(obj, "model_dump"):
            try:
                return obj.model_dump(exclude_none=True)
            except TypeError:
                return obj.model_dump()
        if isinstance(obj, dict):
            return {k: Pipe._dump_sdk_obj(v) for k, v in obj.items()}
        if isinstance(obj, (list, tuple)):
            return [Pipe._dump_sdk_obj(v) for v in obj]
        if isinstance(obj, (str, int, float, bool)):
            return obj
        return str(obj)

    @staticmethod
    def _canonicalize_block(node):
        """Rewrite a content block with a deterministic key order.

        Anthropic hashes the serialized bytes of the prompt prefix, so two dicts
        with identical content but different key order are two different
        prefixes. That is exactly what happened: live blocks are dumped from SDK
        objects in the SDK's field order (``citations, text, type``), while
        replayed blocks are literal dicts written in reading order
        (``type, text, citations``). Same content, different bytes, guaranteed
        cache miss on the first turn after any tool use -- and invisible to any
        content-level comparison, which is why the pipe's own diff logger keeps
        a separate insertion-order hash to catch it.

        Normalising at one choke point beats matching orders at every
        construction site: whatever built the block, the wire format is the same.
        ``type`` leads because it is the discriminator and makes payload dumps
        readable; the rest is alphabetical. Key ORDER is all that changes, never
        keys or values, so the request itself is unaffected -- JSON objects are
        order-insensitive to the API's parser.

        Except a tool call's ``input``: the model generated that JSON, and the
        API renders it back into the prompt in the order it receives. The tool
        loop appends the live order without passing through here, so sorting it
        on replay made the next turn's prefix differ from the loop's for every
        call with two or more arguments (measured: ``messages_changed``).
        """
        def _walk(n):
            if isinstance(n, dict):
                items = sorted(n.items(), key=lambda kv: (kv[0] != "type", kv[0]))
                return {k: (v if k == "input" else _walk(v)) for k, v in items}
            if isinstance(n, list):
                return [_walk(v) for v in n]
            return n

        return _walk(node)

    # Keys whose string values describe structure, not content; everything else
    # inside messages/system/metadata is redacted before it reaches a log line.
    _LOG_STRUCTURAL_KEYS = frozenset({
        "type", "role", "id", "tool_use_id", "name", "media_type", "file_id",
        "ttl", "container_id",
    })
    # Per-process salt: digests stay comparable across turns of one process
    # but cannot be reversed by hashing guesses (names, "yes", short replies).
    _LOG_SALT = os.urandom(16)

    @classmethod
    def _log_redact(cls, value) -> str:
        """Length + salted digest of a value, for logs that must not carry content."""
        s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
        digest = hashlib.sha1(cls._LOG_SALT + s.encode("utf-8", "replace")).hexdigest()[:8]
        return f"‹{len(s)}c#{digest}›"

    def _strip_payload(self, payload: dict) -> dict:
        """Return a copy of the outgoing Anthropic payload that is safe for
        debug logging: no conversation content, no personal data.

          1. ``tools`` is replaced with a small summary (count + names +
             indices carrying cache_control).
          2. Inside ``messages``, ``system`` and ``metadata`` every string is
             replaced by ``‹Nc#hash›`` (length + salted digest), except the
             structural keys in ``_LOG_STRUCTURAL_KEYS`` (type, role, ids, …).

        Key order, block layout, ``cache_control``, numbers and the remaining
        top-level fields stay untouched, and equal strings give equal digests
        within one process, so two consecutive dumps still locate
        cache-invalidating drift without revealing what changed.
        """
        def _walk(node, key=None):
            """Recursively redact content strings, keeping structural ones."""
            if isinstance(node, dict):
                return {k: _walk(v, k) for k, v in node.items()}
            if isinstance(node, list):
                return [_walk(v, key) for v in node]
            if isinstance(node, str) and key not in self._LOG_STRUCTURAL_KEYS:
                return self._log_redact(node)
            return node

        stripped: dict = {}
        for k, v in payload.items():
            if k == "tools":
                import hashlib as _hl
                import json as _json
                tools = v or []
                # Serialize each tool the way it goes over the wire so two dumps
                # reveal both size (which segment owns the cache_creation tokens)
                # and byte drift (a schema that re-orders or re-renders per turn).
                _blobs = [
                    _json.dumps(t, sort_keys=False, separators=(",", ":"), default=str)
                    for t in tools if isinstance(t, dict)
                ]
                stripped["tools"] = {
                    "__tools_count__": len(tools),
                    "__tools_bytes__": sum(len(b) for b in _blobs),
                    "__tools_sha__": _hl.sha1("".join(_blobs).encode("utf-8", "replace")).hexdigest()[:10],
                    "names": [
                        (t.get("name") or t.get("type") or "?")
                        for t in tools if isinstance(t, dict)
                    ],
                    "per_tool": [
                        f"{len(b)}c#{_hl.sha1(b.encode('utf-8', 'replace')).hexdigest()[:8]}"
                        for b in _blobs
                    ],
                    "cache_control_idx": [
                        i for i, t in enumerate(tools)
                        if isinstance(t, dict) and "cache_control" in t
                    ],
                    "deferred": [
                        t.get("name") for t in tools
                        if isinstance(t, dict) and t.get("defer_loading")
                    ],
                }
            elif k in ("messages", "system", "metadata"):
                stripped[k] = _walk(v)
            else:
                stripped[k] = v
        return stripped

    def _log_message_hash_diff(self, chat_id: Optional[str], payload: dict) -> None:
        """Compare the current outgoing payload.messages[] against the previous
        request for the same chat_id. Log first divergence index + per-message
        hash table so we can pinpoint which assistant/user message mutated
        between turns and broke the Anthropic prompt cache prefix.

        Uses hashlib.sha1 on ``json.dumps(sort_keys=True, separators=(",", ":"))``
        of each message (minus cache_control markers, which legitimately move).
        """
        if not chat_id:
            return
        try:
            msgs = payload.get("messages", []) or []

            def _strip_cache_control(obj):
                """Recursively remove all ``cache_control`` keys from a dict/list structure."""
                if isinstance(obj, dict):
                    return {
                        k: _strip_cache_control(v)
                        for k, v in obj.items()
                        if k != "cache_control"
                    }
                if isinstance(obj, list):
                    return [_strip_cache_control(v) for v in obj]
                return obj

            def _preview(m: dict, limit: int = 6000) -> str:
                """Block layout of a message with every content string redacted,
                so PREV/NOW lines show which block drifted, never what it says."""
                redacted = json.dumps(self._strip_payload({"messages": [m]})["messages"][0],
                                      ensure_ascii=False, separators=(",", ":"), default=str)
                return redacted if len(redacted) <= limit else f"{redacted[:limit]}...(truncated {len(redacted)}c)"

            def _hash_msg(m: dict) -> tuple[str, str, str]:
                """Return (insertion_order_hash, sorted_hash, preview). The SDK sends
                dicts in Python insertion order, so insertion_order_hash is
                what the API actually sees for cache purposes. sorted_hash
                tells us whether the *content* matches regardless of order.

                ``cache_control`` markers are stripped from both hashes because
                they are placement hints that legitimately move between turns;
                treating them as message drift creates false positives.
                """
                import hashlib
                stripped = _strip_cache_control(m)
                try:
                    # Through the same canonicaliser as the wire payload: the API
                    # ignores block key order (measured), only tool `input` order counts.
                    canon_ins = json.dumps(self._canonicalize_block(stripped), sort_keys=False, separators=(",", ":"), ensure_ascii=False,
                                           default=lambda o: repr(o))
                except Exception:
                    canon_ins = repr(stripped)
                try:
                    canon_sorted = json.dumps(stripped, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                                              default=lambda o: repr(o))
                except Exception:
                    canon_sorted = repr(stripped)
                ins_h = hashlib.sha1(canon_ins.encode("utf-8")).hexdigest()[:10]
                sort_h = hashlib.sha1(canon_sorted.encode("utf-8")).hexdigest()[:10]
                return (ins_h, sort_h, _preview(stripped))

            def _summarize(m: dict) -> str:
                """Build a short human-readable summary of a message's role and content blocks."""
                role = m.get("role", "?")
                content = m.get("content", "")
                if isinstance(content, str):
                    return f"{role}:text({len(content)}c)"
                if isinstance(content, list):
                    parts = []
                    for b in content:
                        if not isinstance(b, dict):
                            parts.append(type(b).__name__)
                            continue
                        bt = b.get("type", "?")
                        if bt == "text":
                            parts.append(f"text({len(b.get('text', ''))}c)")
                        elif bt == "tool_use":
                            parts.append(f"tool_use({b.get('name', '?')})")
                        elif bt == "tool_result":
                            c = b.get("content", "")
                            clen = len(c) if isinstance(c, str) else len(c) if isinstance(c, list) else 0
                            parts.append(f"tool_result({clen})")
                        else:
                            parts.append(bt)
                    return f"{role}:[{','.join(parts)}]"
                return f"{role}:?"

            hash_pairs = [_hash_msg(m) for m in msgs]
            ins_hashes = [h[0] for h in hash_pairs]
            sort_hashes = [h[1] for h in hash_pairs]
            previews = [h[2] for h in hash_pairs]
            summaries = [_summarize(m) for m in msgs]

            def _breakpoint_index(messages: list):
                """Where the messages cache_control marker sits: (msg, block).

                Everything up to and including that BLOCK forms the prefix the
                next turn tries to read back. The block half matters: volatile
                context is normalised into trailing blocks, so the breakpoint now
                usually sits inside the very message whose tail is expected to
                differ. Judging at message granularity would report every single
                healthy turn as a break.
                """
                for idx in range(len(messages) - 1, -1, -1):
                    content = messages[idx].get("content", [])
                    if not isinstance(content, list):
                        continue
                    for bidx in range(len(content) - 1, -1, -1):
                        block = content[bidx]
                        if isinstance(block, dict) and "cache_control" in block:
                            return (idx, bidx)
                return None

            def _prefix_hash(messages: list, bp) -> Optional[str]:
                """Hash of the breakpoint message truncated at the breakpoint block.

                Lets the next turn tell "the tail of this message changed"
                (harmless, expected) from "the cached part changed" (a real break)
                without needing a per-block hash table.
                """
                if bp is None:
                    return None
                midx, bidx = bp
                if midx >= len(messages):
                    return None
                content = messages[midx].get("content", [])
                if not isinstance(content, list):
                    return None
                return _hash_msg({"role": messages[midx].get("role"),
                                  "content": content[: bidx + 1]})[0]

            bp = _breakpoint_index(msgs)
            bp_idx = bp[0] if bp else None
            prev_state = self._cache_diff_state.get(chat_id) or {}
            prev_pairs = prev_state.get("msgs", [])
            prev_bp_pair = prev_state.get("bp_pair")
            prev_bp = prev_state.get("bp")
            prev_bp_prefix = prev_state.get("bp_prefix")
            prev_ins = [p[0] for p in prev_pairs]
            prev_sort = [p[1] for p in prev_pairs]
            prev_previews = [p[2] if len(p) > 2 else "(previous preview unavailable)" for p in prev_pairs]

            if prev_pairs:
                overlap = min(len(prev_pairs), len(hash_pairs))
                # Check insertion-order (what the API actually sees)
                ins_first_diff = None
                for i in range(overlap):
                    if prev_ins[i] != ins_hashes[i]:
                        ins_first_diff = i
                        break
                # Check sorted/content (what we'd naively consider "the same")
                sort_first_diff = None
                for i in range(overlap):
                    if prev_sort[i] != sort_hashes[i]:
                        sort_first_diff = i
                        break

                # Only divergence at or before the *previous* breakpoint can cost
                # a cache read -- that is the prefix this turn tries to reuse.
                # Anything after it is replay noise (the memory/RAG appendix on
                # the last message is expected to differ) and must not be logged
                # as a break, or the real breaks drown in false positives.
                first_diff = ins_first_diff if ins_first_diff is not None else sort_first_diff
                if first_diff is None or prev_bp is None:
                    harmful = False
                elif first_diff < prev_bp:
                    # Divergence strictly before the breakpoint message: the
                    # cached prefix definitely changed.
                    harmful = True
                elif first_diff > prev_bp:
                    harmful = False
                else:
                    # Same message as the breakpoint. Only the part up to the
                    # breakpoint BLOCK was cached, and its tail is expected to
                    # differ -- that is where the memory/RAG appendix lives.
                    now_prefix = _prefix_hash(msgs, prev_bp_pair)
                    harmful = (
                        prev_bp_prefix is not None
                        and now_prefix is not None
                        and now_prefix != prev_bp_prefix
                    )
                _log = logger.warning if harmful else logger.info
                scope = f"prev_bp=msg[{prev_bp}]" if prev_bp is not None else "prev_bp=none"

                if ins_first_diff is None and sort_first_diff is None:
                    logger.info(
                        f"🧊 CACHE-DIFF chat={chat_id}: prefix FULLY STABLE (ins+sort) over {overlap} msgs "
                        f"(prev={len(prev_pairs)}, now={len(hash_pairs)}, appended={len(hash_pairs) - overlap}) ✓"
                    )
                elif not harmful:
                    logger.info(
                        f"🧊 CACHE-DIFF chat={chat_id}: divergence at msg[{first_diff}] is BEHIND the cached "
                        f"prefix ({scope}) — harmless, expected for per-request context on the last message ✓"
                    )
                elif ins_first_diff is not None and sort_first_diff is None:
                    # CRITICAL: content equal but KEY ORDER diverged → API cache miss!
                    logger.warning(
                        f"🔥🔑 CACHE-DIFF chat={chat_id}: KEY-ORDER drift at msg[{ins_first_diff}] "
                        f"(content identical, but dict insertion order differs → API sees different bytes)"
                    )
                elif ins_first_diff == sort_first_diff:
                    logger.warning(
                        f"🔥 CACHE-DIFF chat={chat_id}: prefix DIVERGES at msg[{ins_first_diff}] "
                        f"(content+order both differ, overlap={overlap}, prev={len(prev_pairs)}, now={len(hash_pairs)})"
                    )
                else:
                    logger.warning(
                        f"🔥 CACHE-DIFF chat={chat_id}: ins_diff@{ins_first_diff}, sort_diff@{sort_first_diff} "
                        f"(overlap={overlap})"
                    )

                if ins_first_diff is not None and harmful:
                    lo = max(0, ins_first_diff - 1)
                    hi = min(max(len(prev_pairs), len(hash_pairs)), ins_first_diff + 3)
                    for i in range(lo, hi):
                        pi = prev_ins[i] if i < len(prev_ins) else "----------"
                        ps = prev_sort[i] if i < len(prev_sort) else "----------"
                        ni = ins_hashes[i] if i < len(ins_hashes) else "----------"
                        ns = sort_hashes[i] if i < len(sort_hashes) else "----------"
                        sm = summaries[i] if i < len(summaries) else "(absent)"
                        marker = "  " if pi == ni and ps == ns else "**"
                        logger.warning(
                            f"  {marker} msg[{i}]: ins prev={pi} now={ni} | sort prev={ps} now={ns} {sm}"
                        )
                    # Block layout with redacted strings: shows which block drifted
                    if ins_first_diff < len(prev_previews):
                        logger.warning(
                            f"  ** msg[{ins_first_diff}] PREV-INS-ORDER: "
                            f"{prev_previews[ins_first_diff]}"
                        )
                    if ins_first_diff < len(previews):
                        logger.warning(
                            f"  ** msg[{ins_first_diff}] NOW-INS-ORDER: "
                            f"{previews[ins_first_diff]}"
                        )

            self._cache_diff_state[chat_id] = {
                "msgs": hash_pairs,
                "bp": bp_idx,
                "bp_pair": bp,
                "bp_prefix": _prefix_hash(msgs, bp),
            }
            # Bound memory: keep only last ~20 chats
            if len(self._cache_diff_state) > 20:
                # drop oldest inserted (FIFO)
                oldest = next(iter(self._cache_diff_state))
                if oldest != chat_id:
                    self._cache_diff_state.pop(oldest, None)
        except Exception as e:
            logger.debug(f"_log_message_hash_diff failed: {e}")

    # From which tool-loop iteration on the in-turn breakpoint is worth its write.
    #
    # That breakpoint sits on the newest message, i.e. BEHIND the volatile
    # blocks, so its entry covers them. Within a turn that is fine and useful --
    # the payload is built once and only extended, so the appendix does not move
    # and the next iteration reads it. Across turns the entry is dead, because
    # the appendix vanishes from that message.
    #
    # So it pays off only while more iterations follow, and the write of the
    # LAST iteration is always wasted. Measured on a real conversation, the
    # wasted writes were 551, 571 and 8721 tokens -- the last one being a turn
    # with thinking plus three tool calls. Since most loops stop after one tool
    # round, waiting until the loop has proven itself deep avoids the common
    # waste and keeps the benefit where loops actually get long.
    TOOL_LOOP_VOLATILE_CACHE_MIN_ITERATION = 4

    def _apply_cache_control(
        self, payload: dict, is_tool_loop: bool = False, iteration: int = 1
    ) -> None:
        """Apply cache_control breakpoints to the payload right before sending to the API.

        Called once before the initial request and once before each tool loop iteration.
        Strips all existing cache_control markers first, then applies fresh ones
        based on the current payload state and valve configuration.

        ``iteration`` is the 1-based tool-loop iteration. It gates the in-turn
        breakpoint (see TOOL_LOOP_VOLATILE_CACHE_MIN_ITERATION); a caller that
        omits it gets the conservative behaviour of never placing one.

        Anthropic rules:
        - Max 4 breakpoints, hierarchy: tools → system → messages
        - Cache prefixes are cumulative (hash depends on all prior blocks)
        - Never add cache_control to thinking/redacted_thinking blocks (API rejects extra fields)
        - 20-block lookback window from each explicit breakpoint
        - Minimum cacheable: 1024-4096 tokens depending on model
        - Tool_result blocks CAN have cache_control (unless programmatic calling)
        """
        cache_level = self.valves.CACHE_CONTROL
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        tito_active = bool(_tito_cv is not None and _tito_cv.get())
        if tito_active:
            # P6: Tito's cache scope is pinned to the fullest level — a valve
            # must never downgrade it to tools-only or disabled.
            cache_level = "cache tools array, system prompt and messages"
        if cache_level == "cache disabled":
            return

        # --- Step 1: Strip all existing cache_control from entire payload ---
        for tool in payload.get("tools", []):
            tool.pop("cache_control", None)
        for block in payload.get("system", []):
            block.pop("cache_control", None)
        for msg in payload.get("messages", []):
            content = msg.get("content", [])
            if isinstance(content, list):
                for block in content:
                    if isinstance(block, dict):
                        block.pop("cache_control", None)

        # --- Step 2: Cache tools (breakpoint 1) ---
        # Always cache tools at every non-disabled level — tools rarely change
        # and having a separate breakpoint ensures cache hits even when system/messages change.
        # Tools and system share one marker; messages get their own further down,
        # so the two can run different TTLs.
        cache_marker = self._cache_control_marker("tools_system")

        tools = payload.get("tools", [])
        if tools and not tito_active:
            # Find last non-deferred tool for the breakpoint
            placed = False
            for i in range(len(tools) - 1, -1, -1):
                if not tools[i].get("defer_loading", False):
                    tools[i]["cache_control"] = cache_marker
                    placed = True
                    break
            if not placed:
                # All deferred — cache the last one anyway
                tools[-1]["cache_control"] = cache_marker

        if cache_level == "cache tools array only":
            return

        # --- Step 3: Cache system prompt (breakpoint 2) ---
        system = payload.get("system", [])
        if system:
            if tito_active:
                # P6: two system breakpoints (raw prompt + memory snapshot) —
                # cache_control goes after block1 AND block2.
                for block in system:
                    if isinstance(block, dict):
                        block["cache_control"] = self._cache_control_marker("tools_system")
            else:
                # Find last text block with content
                for i in range(len(system) - 1, -1, -1):
                    block = system[i]
                    if block.get("type") == "text" and block.get("text", "").strip():
                        block["cache_control"] = cache_marker
                        break

        if cache_level == "cache tools array and system prompt":
            return

        # --- Step 4: Cache messages (breakpoint 3) ---
        # "cache tools array, system prompt and messages"
        messages = payload.get("messages", [])
        if not messages:
            return

        if is_tool_loop:
            # Two different jobs during a tool loop, and conflating them is what
            # made a whole history get rewritten every turn.
            volatile_msg, volatile_at = None, None
            for msg in reversed(messages):
                idx = self._first_volatile_block_index(msg)
                if idx is not None:
                    volatile_msg, volatile_at = msg, idx
                    break

            if volatile_msg is None:
                # Nothing volatile in this conversation (no memories, no RAG), so
                # the newest message replays byte-identically next turn. One
                # breakpoint serves both jobs.
                place_in_turn = True
            else:
                # Job 1, always: anchor a breakpoint that ends right BEFORE the
                # volatile blocks. That is the furthest point still reproducible
                # once the appendix is gone, so it is the only entry the next
                # turn can read.
                if volatile_at > 0:
                    self._place_cache_on_last_cacheable_block(
                        volatile_msg.get("content", [])[:volatile_at]
                    )
                # Job 2, conditionally: the in-turn breakpoint below sits on the
                # newest message, so its entry also covers the volatile blocks
                # and the tool results. Inside the turn that is correct and
                # useful -- the payload is only extended, so the appendix does
                # not move and the next iteration reads it. It is worthless
                # across turns though, so it is only worth its 1.25x write while
                # further iterations are still coming.
                #
                # Budget note: tools and system claim one breakpoint each of
                # Anthropic's four, so messages may spend two. Overshooting is a
                # 400, not a degraded cache.
                place_in_turn = (
                    iteration >= self.TOOL_LOOP_VOLATILE_CACHE_MIN_ITERATION
                    and self._count_message_breakpoints(messages) < 2
                )

            # EXCEPTION: Programmatic tool calling — API rejects cache_control on
            # tool_result blocks routed through code_execution.
            if not place_in_turn:
                pass
            elif self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
                # With programmatic calling, cache the last assistant message block instead
                # (thinking blocks excluded — find last text or tool_use block)
                for msg in reversed(messages):
                    if msg.get("role") == "assistant":
                        self._place_cache_on_last_cacheable_block(msg.get("content", []))
                        break
            else:
                # Standard tool loop: cache the last user message block (tool_result)
                for msg in reversed(messages):
                    if msg.get("role") == "user":
                        content = msg.get("content", [])
                        if content:
                            # tool_result blocks are cacheable
                            content[-1]["cache_control"] = self._cache_control_marker()
                        break
        else:
            # Initial request: cache the last stable user message
            self._cache_last_stable_message(messages)

    def _place_cache_on_last_cacheable_block(self, content_blocks: list) -> None:
        """Add cache_control to the last block that isn't thinking/redacted_thinking
        or a tool_use called by code execution (API rejects cache_control on those)."""
        if not content_blocks:
            return
        for i in range(len(content_blocks) - 1, -1, -1):
            block = content_blocks[i]
            if isinstance(block, dict):
                btype = block.get("type")
                if btype in ("thinking", "redacted_thinking"):
                    continue
                # tool_use blocks called by code_execution cannot have cache_control
                if btype == "tool_use" and block.get("caller"):
                    continue
                block["cache_control"] = self._cache_control_marker()
                return

    @staticmethod
    def _message_carries_volatile_context(msg: dict) -> bool:
        """True when a message carries per-request context that never repeats.

        Two sources, same problem. OpenWebUI re-retrieves both on every request
        against the current question:
          * RAG chunks, injected into the last user message as <context> or as a
            "### Task:" template wrapping <source> elements.
          * Memories, which this pipe relocates out of the system prompt onto the
            last user message (see MEMORY_CONTEXT_APPENDIX_HEADER).

        Only the *last* message ever receives them, so on the next turn the very
        same message is replayed without them and the prefix diverges right there.
        Caching such a message poisons the whole history: the API then reports
        messages_changed and re-writes everything from that index onward, turn
        after turn. Cache the message before it instead.
        """
        return Pipe._first_volatile_block_index(msg) is not None

    @staticmethod
    def _count_message_breakpoints(messages: list) -> int:
        """How many cache_control markers the messages array already carries."""
        total = 0
        for msg in messages:
            content = msg.get("content", [])
            if not isinstance(content, list):
                continue
            total += sum(
                1 for b in content if isinstance(b, dict) and "cache_control" in b
            )
        return total

    @staticmethod
    def _first_volatile_block_index(msg: dict) -> Optional[int]:
        """Index of the first block carrying per-request context, or None.

        Both sources are normalised into trailing blocks of their own before this
        runs (see _split_rag_into_trailing_block and the memory appendix), so the
        returned index marks where the stable part of the message ends.
        """
        content = msg.get("content", [])
        if not isinstance(content, list):
            return None
        for i, block in enumerate(content):
            if not isinstance(block, dict) or block.get("type") != "text":
                continue
            text = block.get("text", "")
            if (
                "<context>" in text
                or ("### Task:" in text and "<source" in text)
                or MEMORY_CONTEXT_APPENDIX_HEADER in text
            ):
                return i
        return None

    def _cache_last_stable_message(self, messages: list) -> None:
        """Place the messages breakpoint on the newest message that will replay
        byte-identically next turn, skipping volatile per-request context and
        thinking/redacted_thinking blocks.

        Also skips ``role:"system"`` messages: a mid-conversation system message
        (PATCH D) must never carry the breakpoint — if the newest message is one,
        the breakpoint moves to the preceding cacheable message. Non-tito
        ``messages[]`` never contain system messages, so this is a no-op there.
        """
        if not messages:
            return

        last = messages[-1]
        if isinstance(last, dict) and last.get("role") == "system":
            for msg in reversed(messages[:-1]):
                if not isinstance(msg, dict) or msg.get("role") == "system":
                    continue
                volatile_at = self._first_volatile_block_index(msg)
                if volatile_at is not None:
                    if volatile_at > 0:
                        self._place_cache_on_last_cacheable_block(
                            msg.get("content", [])[:volatile_at]
                        )
                    return
                self._place_cache_on_last_cacheable_block(msg.get("content", []))
                return
            return

        volatile_at = self._first_volatile_block_index(last)

        if volatile_at is None:
            self._place_cache_on_last_cacheable_block(last.get("content", []))
            return

        if volatile_at > 0:
            # The stable head of this very message can still be cached: volatile
            # context is normalised into trailing blocks, so a breakpoint on the
            # last block before them ends the prefix exactly where the message
            # stops being reproducible. This is what lets the FIRST request of a
            # conversation cache at all -- it used to fall through to the
            # len < 2 guard below and cache nothing but the tools.
            content = last.get("content", [])
            self._place_cache_on_last_cacheable_block(content[:volatile_at])
            return

        if len(messages) < 2:
            # The whole message is volatile and there is nothing before it.
            # Placing the breakpoint anyway would write an entry that cannot be
            # read back next turn; tools and system keep their own breakpoints.
            return

        self._place_cache_on_last_cacheable_block(messages[-2].get("content", []))

    def _convert_messages_to_claude_format(
        self, raw_messages
    ) -> tuple[list[dict], list[dict], list[str]]:
        """Convert a raw OpenWebUI message list into Claude system/processed messages plus extracted marker metadata."""
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        tito_active = bool(_tito_cv is not None and _tito_cv.get())
        processed_messages: list[Dict[str, Any]] = []
        extracted_memories = None
        previous_marker_metadata: list[str] = []
        system_messages = []
        if raw_messages is None or len(raw_messages) == 0:
            return system_messages, processed_messages, previous_marker_metadata

        for i, msg in enumerate(raw_messages):
            role = msg.get("role")
            raw_content = msg.get("content")

            # OpenAI-style tool result messages (role: "tool") are not valid for
            # Anthropic's API.  Convert them to role: "user" + type: "tool_result"
            # blocks.  Batch consecutive tool messages into a single user message
            # so the API always sees alternating user/assistant turns.
            if role == "tool":
                tool_use_id = msg.get("tool_call_id", "")
                content_str = (
                    raw_content
                    if isinstance(raw_content, str)
                    else (raw_content[0].get("text", "") if isinstance(raw_content, list) and raw_content else "")
                )
                tool_result_block: dict = {
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": content_str,
                }
                # Merge into the preceding user message if it already holds
                # tool_result blocks (i.e. a previous role: "tool" message was
                # already converted), otherwise open a new user message.
                if (
                    processed_messages
                    and processed_messages[-1].get("role") == "user"
                    and isinstance(processed_messages[-1].get("content"), list)
                    and processed_messages[-1]["content"]
                    and isinstance(processed_messages[-1]["content"][0], dict)
                    and processed_messages[-1]["content"][0].get("type") == "tool_result"
                ):
                    processed_messages[-1]["content"].append(tool_result_block)
                else:
                    processed_messages.append({"role": "user", "content": [tool_result_block]})
                logger.debug(f"Converted role=tool → tool_result block (id={tool_use_id!r})")
                continue

            # Historical assistant turns may carry tool calls serialized as
            # <details type="tool_calls"> HTML (OpenWebUI stores flat strings
            # only). Parse them back into structured tool_use/tool_result
            # blocks so Claude sees its own prior tool usage and doesn't
            # re-execute tools on follow-up turns.
            if (
                role == "assistant"
                and isinstance(raw_content, str)
                and '<details type="tool_calls"' in raw_content
            ):
                parsed_msgs = self._parse_assistant_tool_calls_string(raw_content)
                if parsed_msgs:
                    for pmsg in parsed_msgs:
                        if pmsg["role"] == "assistant":
                            extracted_metadata = self._extract_metadata_marker_from_message(pmsg)
                            if extracted_metadata:
                                previous_marker_metadata.extend(extracted_metadata)
                        processed_messages.append(pmsg)
                    continue

            claude_message = self._convert_content_to_claude_format(raw_content, role=role)
            if not claude_message:
                continue
            if role == "system":
                # PATCH D: a mid-conversation system message is replayed in
                # messages[] (never folded into `system`) with clear_at.
                if tito_active and msg.get("mid_conversation") is True:
                    blocks = [
                        b
                        for b in claude_message
                        if isinstance(b, dict)
                        and b.get("type") == "text"
                        and b.get("text", "").strip()
                    ]
                    if blocks:
                        processed_messages.append(
                            {
                                "role": "system",
                                "content": blocks,
                                "clear_at": "next_user_message",
                            }
                        )
                    continue
                for block in claude_message:
                    text = block["text"]

                    # Driven by what actually arrived, not by the user's memory
                    # toggle: OpenWebUI injects based on the request's
                    # `features.memory` and an admin ConfigVar, so the toggle can
                    # read "off" while memories are in the prompt. Missing that
                    # case costs a full prefix rewrite every turn. The helper
                    # short-circuits on a substring scan when nothing is there.
                    cleaned_text, extracted_memories = (
                        self._extract_and_remove_memories(text)
                    )

                    if extracted_memories:
                        logger.debug(
                            f"✓ Extracted User Context: {len(extracted_memories)}c, "
                            f"system prompt now {len(cleaned_text)}c"
                        )

                    # Update block with cleaned text
                    block["text"] = cleaned_text

                    # Only add non-empty blocks to system (cache_control will be added later to last block only)
                    if block["text"].strip():
                        system_messages.append(block)
            else:
                # Wrap as dict so _extract_metadata_marker_from_message can check role
                # and modify content blocks in-place to strip markers
                wrapped_msg = {"role": role, "content": claude_message}
                extracted_metadata = self._extract_metadata_marker_from_message(
                    wrapped_msg
                )
                if extracted_metadata:
                    previous_marker_metadata.extend(extracted_metadata)

                processed_messages.append(wrapped_msg)

                if i == len(raw_messages) - 1 and role == "user":
                    # Volatile context has to end up in trailing blocks of its
                    # own, so the cache breakpoint can sit right before it. RAG
                    # first, then memories -- RAG arrives merged into the prose
                    # by OpenWebUI, memories are appended by us.
                    self._split_rag_into_trailing_block(processed_messages[-1])

                    if extracted_memories:
                        processed_messages[-1]["content"].append(
                            {
                                "type": "text",
                                "text": f"{MEMORY_CONTEXT_APPENDIX_HEADER}{extracted_memories}",
                            }
                        )

        # PATCH D orphan drop: a mid-conversation system message whose next
        # replayed message is not an assistant turn (and which is not the last
        # message) is dropped — replaying user, system, user is a permanent 400.
        if tito_active:
            _filtered: list[dict] = []
            _n = len(processed_messages)
            for _idx, _m in enumerate(processed_messages):
                _is_mid = (
                    isinstance(_m, dict)
                    and _m.get("role") == "system"
                    and (
                        _m.get("mid_conversation") is True
                        or _m.get("clear_at") == "next_user_message"
                    )
                )
                if _is_mid and _idx < _n - 1:
                    _next = processed_messages[_idx + 1]
                    if not (_next.get("role") == "assistant"):
                        continue
                _filtered.append(_m)
            processed_messages = _filtered

        # Client-side compaction trim: drop messages before the last compaction
        # block. The API would ignore them anyway but this saves bandwidth and
        # avoids sending stale context over the wire.
        last_compaction_idx = -1
        for idx, msg in enumerate(processed_messages):
            if msg.get("role") == "assistant":
                for block in msg.get("content", []):
                    if isinstance(block, dict) and block.get("type") == "compaction":
                        last_compaction_idx = idx
                        break
        if last_compaction_idx > 0:
            dropped = len(processed_messages[:last_compaction_idx])
            processed_messages = processed_messages[last_compaction_idx:]
            logger.info(
                f"Compaction trim: dropped {dropped} messages before compaction boundary"
            )

        return system_messages, processed_messages, previous_marker_metadata

    def _convert_content_to_claude_format(
        self, content: Union[str, List[dict], None], role: str = "user"
    ) -> List[dict]:
        """
        Process content from OpenWebUI format to Claude API format.
        Handles text, images, PDFs, tool_calls, and tool_results according to
        Anthropic API documentation.
        Filters out empty text blocks to prevent API errors.
        """
        if content is None:
            return []

        if isinstance(content, str):
            # NOTE: Do NOT remove thinking blocks from assistant messages!
            # Per Anthropic docs: thinking blocks MUST be preserved unmodified during tool use loops.
            # The entire sequence of consecutive thinking blocks must match the original model output.
            # For multi-turn: prior turn thinking CAN be omitted (API auto-filters), but preserving is preferred.
            # With interleaved thinking (Claude 4), thinking blocks can appear BETWEEN tool calls too.
            # Thinking blocks come back as serialized text (with <details type="reasoning">...) from OpenWebUI,
            # and the API requires them to remain unchanged.

            # Strip OpenWebUI UI-rendering artifacts from conversation history.
            # <details type="tool_calls"> and <details type="code_interpreter"> are display-only
            # HTML that OpenWebUI stores in message content. If sent to Claude 4.6 models,
            # they pattern-match these and generate fake tool call HTML as text output
            # instead of making actual API tool_use calls.
            if role == "assistant":
                content = PATTERN_TOOL_CALLS_DETAILS.sub("", content)
                content = PATTERN_CODE_INTERPRETER_DETAILS.sub("", content)
                content = PATTERN_CACHE_TRACE_DETAILS.sub("", content)

                # Reconstruct ALL replayable <details> blocks (reasoning,
                # server_tool_use, *_tool_result, compaction) into their
                # API-native forms, in original document order. Positional
                # fidelity is critical: the Anthropic API requires the exact
                # sequence of thinking + server_tool_use + tool_result blocks
                # to match the original assistant turn byte-exact, otherwise
                # subsequent requests 400 with "thinking blocks cannot be
                # modified" and the prompt cache prefix is invalidated.
                all_matches: list[tuple[int, str, re.Match]] = []
                for m in PATTERN_REASONING_BLOCK.finditer(content):
                    all_matches.append((m.start(), "reasoning", m))
                for m in PATTERN_SERVER_TOOL_USE_BLOCK.finditer(content):
                    all_matches.append((m.start(), "server_tool_use", m))
                for m in PATTERN_SERVER_TOOL_RESULT_BLOCK.finditer(content):
                    all_matches.append((m.start(), "server_tool_result", m))
                for m in PATTERN_COMPACTION_DETAILS.finditer(content):
                    all_matches.append((m.start(), "compaction", m))
                for m in PATTERN_HIDDEN_BLOCK.finditer(content):
                    all_matches.append((m.start(), "hidden", m))

                if all_matches:
                    # Pre-scan the standalone *_tool_result carriers, keyed by
                    # tool_use_id. The API requires a server_tool_use to be
                    # followed directly by its result; the stored HTML does not
                    # guarantee that order once several server tools run in
                    # quick succession (their carriers interleave with text and
                    # with each other), and replaying document order then 400s
                    # the next request with "tool use found without a
                    # corresponding tool_result block".
                    standalone_results: dict[str, dict] = {}
                    for _, kind, match in all_matches:
                        if kind != "server_tool_result":
                            continue
                        attrs = dict(PATTERN_DATA_ATTR.findall(match.group(1)))
                        payload_b64 = attrs.get("payload-b64", "")
                        decoded = (
                            self._decode_block_payload(payload_b64) if payload_b64 else None
                        )
                        if (
                            isinstance(decoded, dict)
                            and decoded.get("type", "").endswith("_tool_result")
                            and decoded.get("tool_use_id")
                        ):
                            standalone_results[decoded["tool_use_id"]] = decoded
                    consumed_results: set[str] = set()
                    all_matches.sort(key=lambda t: t[0])
                    blocks: list[dict] = []
                    last_end = 0
                    for _, kind, match in all_matches:
                        text_before = content[last_end:match.start()]
                        if text_before.strip():
                            blocks.append({"type": "text", "text": text_before})
                        if kind == "reasoning":
                            attrs_str = match.group(1)
                            sig_match = re.search(
                                r'data-signature="([^"]*)"', attrs_str
                            )
                            if sig_match:
                                signature = html.unescape(sig_match.group(1))
                                body = match.group(2)
                                thinking_text = html.unescape(
                                    PATTERN_REASONING_QUOTED_LINE.sub("", body)
                                ).strip()
                                blocks.append({
                                    "type": "thinking",
                                    "thinking": thinking_text,
                                    "signature": signature,
                                })
                            # else: unsignatured reasoning → drop
                        elif kind == "server_tool_use":
                            attrs_str = match.group(1)
                            attrs = dict(PATTERN_DATA_ATTR.findall(attrs_str))
                            payload_b64 = attrs.get("payload-b64", "")
                            decoded = self._decode_block_payload(payload_b64) if payload_b64 else None
                            if isinstance(decoded, dict) and decoded.get("type") == "server_tool_use":
                                blocks.append(decoded)
                                # If this carrier also embeds the matching
                                # *_tool_result payload (merged display mode),
                                # emit it right after so the API sees the
                                # full tool_use + tool_result pair at the
                                # original position.
                                # data-result-kind carries the block type (e.g. "web_search_tool_result")
                                # and data-result-payload-b64 carries the encoded payload. The decoded
                                # payload already has "type": "...", so result_kind is just sanity-check.
                                result_b64 = attrs.get("result-payload-b64", "")
                                result_decoded = (
                                    self._decode_block_payload(result_b64) if result_b64 else None
                                )
                                if (
                                    isinstance(result_decoded, dict)
                                    and result_decoded.get("type", "").endswith("_tool_result")
                                ):
                                    blocks.append(result_decoded)
                                    if result_decoded.get("tool_use_id"):
                                        consumed_results.add(result_decoded["tool_use_id"])
                                else:
                                    # No embedded result — pull the standalone
                                    # carrier forward so the pair stays adjacent.
                                    tool_use_id = decoded.get("id", "")
                                    if tool_use_id in standalone_results:
                                        blocks.append(standalone_results[tool_use_id])
                                        consumed_results.add(tool_use_id)
                                    else:
                                        logger.warning(
                                            "server_tool_use id=%r has no result carrier; "
                                            "replaying it unpaired will 400 the request",
                                            tool_use_id,
                                        )
                            # else: legacy/missing payload → drop
                        elif kind == "server_tool_result":
                            attrs_str = match.group(1)
                            attrs = dict(PATTERN_DATA_ATTR.findall(attrs_str))
                            payload_b64 = attrs.get("payload-b64", "")
                            decoded = self._decode_block_payload(payload_b64) if payload_b64 else None
                            if isinstance(decoded, dict) and decoded.get("type", "").endswith("_tool_result"):
                                # Skip what was already pulled forward next to
                                # its server_tool_use above.
                                if decoded.get("tool_use_id") not in consumed_results:
                                    blocks.append(decoded)
                            # else: legacy/missing payload → drop
                        elif kind == "hidden":
                            # One carrier may hold several blocks (a merged
                            # server_tool_use + its *_tool_result), replayed in
                            # the order they were emitted.
                            decoded = self._decode_block_payload(match.group(1))
                            if isinstance(decoded, list):
                                blocks.extend(
                                    b for b in decoded if isinstance(b, dict) and b.get("type")
                                )
                            # else: corrupt payload → drop
                        elif kind == "compaction":
                            blocks.append({
                                "type": "compaction",
                                "content": match.group(1).strip(),
                            })
                        last_end = match.end()
                    after = content[last_end:]
                    if after.strip():
                        blocks.append({"type": "text", "text": after})
                    return blocks

            # Only return non-empty text blocks
            if content.strip():
                return [{"type": "text", "text": content}]
            else:
                return []

        processed_content = []
        for item in content:
            if item.get("type") == "text":
                text_content = item.get("text", "")
                # Only add non-empty text blocks (Anthropic API requirement)
                if text_content.strip():
                    processed_content.append({"type": "text", "text": text_content})

            elif item.get("type") == "image_url":
                image_url = item.get("image_url", {}).get("url", "")

                if image_url.startswith("data:image"):
                    # Handle base64 encoded image data
                    try:
                        header, encoded = image_url.split(",", 1)
                        mime_type = header.split(":")[1].split(";")[0]

                        # Resolve the real format from the bytes and transcode if
                        # needed. OpenWebUI's mime label is not trustworthy --
                        # see _resolve_image_for_anthropic.
                        try:
                            raw_bytes = base64.b64decode(encoded)
                        except Exception as decode_ex:
                            logger.debug(f" Image base64 decode failed: {decode_ex}")
                            processed_content.append(
                                {
                                    "type": "text",
                                    "text": "[Image data could not be decoded - invalid base64 format]",
                                }
                            )
                            continue

                        mime_type, encoded, image_error = self._resolve_image_for_anthropic(
                            mime_type, encoded, raw_bytes
                        )
                        if image_error:
                            processed_content.append({"type": "text", "text": image_error})
                            continue

                        # Check image size - API has 32MB request limit, but be conservative
                        MAX_IMAGE_SIZE = 25 * 1024 * 1024  # 25 MB (conservative)
                        try:
                            decoded_bytes = base64.b64decode(encoded)
                            if len(decoded_bytes) > MAX_IMAGE_SIZE:
                                logger.debug(
                                    f" Image too large: {len(decoded_bytes)} bytes"
                                )
                                processed_content.append(
                                    {
                                        "type": "text",
                                        "text": f"[Image too large for Anthropic API. Max size: 25MB, received: {len(decoded_bytes)//1024//1024}MB]",
                                    }
                                )
                                continue
                        except Exception as decode_ex:
                            logger.debug(f" Image base64 decode failed: {decode_ex}")
                            processed_content.append(
                                {
                                    "type": "text",
                                    "text": "[Image data could not be decoded - invalid base64 format]",
                                }
                            )
                            continue

                        processed_content.append(
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": mime_type,
                                    "data": encoded,
                                },
                            }
                        )

                    except ValueError as e:
                        logger.debug(f"Error parsing image data URL: {e}")
                        processed_content.append(
                            {
                                "type": "text",
                                "text": "[Error processing image - invalid data URL format]",
                            }
                        )
                    except Exception as e:
                        logger.debug(f"Unexpected error processing image: {e}")
                        processed_content.append(
                            {
                                "type": "text",
                                "text": "[Unexpected error processing image]",
                            }
                        )
                else:
                    # For image URLs (not base64), Claude API supports URL references
                    if image_url.startswith(("http://", "https://")):
                        processed_content.append(
                            {
                                "type": "image",
                                "source": {"type": "url", "url": image_url},
                            }
                        )
                    else:
                        processed_content.append(
                            {
                                "type": "text",
                                "text": f"[Invalid image URL format: {image_url}. Only HTTP/HTTPS URLs are supported]",
                            }
                        )

            elif item.get("type") == "tool_calls":
                converted_calls = self._process_tool_calls(item)
                processed_content.extend(converted_calls)

            elif item.get("type") == "tool_results":
                converted_results = self._process_tool_results(item)
                processed_content.extend(converted_results)

            else:
                logger.debug(
                    f" Unknown content type: {item.get('type')}, converting to text"
                )
                processed_content.append(
                    {
                        "type": "text",
                        "text": f"[Unsupported content type: {item.get('type')}]",
                    }
                )

        return processed_content

    def _process_tool_calls(self, tool_calls_item):
        """Convert OpenWebUI tool_calls format to Claude tool_use format."""
        claude_tool_uses = []
        if "tool_calls" in tool_calls_item:
            for tool_call in tool_calls_item["tool_calls"]:
                if tool_call.get("type") == "function" and "function" in tool_call:
                    function_def = tool_call["function"]
                    claude_tool_uses.append({
                        "type": "tool_use",
                        "id": tool_call.get("id", ""),
                        "name": function_def.get("name", ""),
                        "input": function_def.get("arguments", {}),
                    })
        return claude_tool_uses

    def _process_tool_results(self, tool_results_item):
        """Convert OpenWebUI tool_results format to Claude tool_result format."""
        claude_tool_results = []
        if "results" in tool_results_item:
            for result_item in tool_results_item["results"]:
                if "call" in result_item and "result" in result_item:
                    tool_call = result_item["call"]
                    tool_use_id = tool_call.get("id", "")
                    if tool_use_id:
                        claude_tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use_id,
                            "content": self._convert_tool_result_content(str(result_item["result"])),
                        })
        return claude_tool_results

    # What the Anthropic API accepts as an image block.
    ANTHROPIC_IMAGE_TYPES = ("image/jpeg", "image/png", "image/gif", "image/webp")

    # ISO-BMFF brands identifying a HEIF-family still image. iPhone photos use
    # heic/heix; mif1/msf1 appear on images written by other encoders.
    _HEIF_BRANDS = frozenset({
        b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"hevm", b"hevs",
        b"mif1", b"msf1",
    })
    _AVIF_BRANDS = frozenset({b"avif", b"avis"})

    @classmethod
    def _sniff_image_media_type(cls, raw: bytes) -> Optional[str]:
        """Identify an image from its leading bytes, ignoring any declared type.

        Necessary because OpenWebUI's label is wrong in two different ways
        (both in MessageInput.svelte):

          * Its HEIC branch tests `file.type === 'image/heic'` exactly, so
            `image/heif`, the `*-sequence` variants, and the very common case of
            an empty `file.type` skip conversion entirely.
          * When conversion DOES run, the resulting JPEG is re-wrapped with
            `new File([blob], name, { type: file.type })` -- the ORIGINAL type.
            So a successfully converted image still arrives labelled HEIC.

        The bytes are the only reliable source.
        """
        if raw.startswith(b"\xff\xd8\xff"):
            return "image/jpeg"
        if raw.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image/png"
        if raw[:6] in (b"GIF87a", b"GIF89a"):
            return "image/gif"
        if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
            return "image/webp"
        # ISO-BMFF: size, then "ftyp", then the brand.
        if raw[4:8] == b"ftyp":
            brand = raw[8:12]
            if brand in cls._AVIF_BRANDS:
                return "image/avif"
            if brand in cls._HEIF_BRANDS:
                return "image/heic"
        return None

    @staticmethod
    def _transcode_image_to_jpeg(raw: bytes, media_type: str) -> Optional[bytes]:
        """Re-encode an image the API rejects into JPEG, or None if impossible.

        AVIF needs nothing extra (Pillow 11.3+ decodes it). HEIF does: Pillow
        ships no HEIF decoder for licensing reasons, so it needs pillow-heif,
        declared in the pipe's requirements header.
        """
        try:
            import io

            from PIL import Image

            if media_type == "image/heic":
                try:
                    import pillow_heif

                    pillow_heif.register_heif_opener()
                except ImportError:
                    logger.warning(
                        "HEIC image received but pillow-heif is not installed; "
                        "re-import the pipe so OpenWebUI installs its requirements"
                    )
                    return None

            img = Image.open(io.BytesIO(raw))
            # JPEG has no alpha channel, and a palette or 16-bit source has to be
            # reduced before saving.
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=90, optimize=True)
            return buf.getvalue()
        except Exception as e:
            logger.warning(f"Image transcode to JPEG failed ({media_type}): {e}")
            return None

    @classmethod
    def _resolve_image_for_anthropic(
        cls, declared_type: str, encoded: str, raw: bytes
    ) -> tuple[str, str, Optional[str]]:
        """Return (media_type, base64_data, error_text).

        ``error_text`` is None on success; otherwise it is the placeholder to
        show in place of the image.
        """
        sniffed = cls._sniff_image_media_type(raw)

        # Trust the bytes. This alone repairs the mislabelled-JPEG case, which
        # needs no transcoding at all.
        effective = sniffed or declared_type
        if effective in cls.ANTHROPIC_IMAGE_TYPES:
            if sniffed and sniffed != declared_type:
                logger.debug(
                    f"Image declared as {declared_type} is actually {sniffed}; "
                    f"correcting media_type"
                )
            return effective, encoded, None

        if effective in ("image/heic", "image/avif"):
            jpeg = cls._transcode_image_to_jpeg(raw, effective)
            if jpeg is not None:
                logger.debug(
                    f"Transcoded {effective} -> image/jpeg "
                    f"({len(raw)} -> {len(jpeg)} bytes)"
                )
                return "image/jpeg", base64.b64encode(jpeg).decode("ascii"), None
            label = "HEIC/HEIF" if effective == "image/heic" else "AVIF"
            return effective, encoded, (
                f"[{label} image could not be converted on the server. "
                f"Anthropic accepts JPEG, PNG, GIF and WebP.]"
            )

        logger.debug(f" Unsupported image mime type: {effective}")
        return effective, encoded, (
            f"[Image type {effective} not supported. "
            f"Supported formats: JPEG, PNG, GIF, WebP]"
        )

    @staticmethod
    def _split_rag_into_trailing_block(msg: dict) -> bool:
        """Move OpenWebUI's RAG template out of the prose into its own trailing
        text block. Returns True when something was moved.

        OpenWebUI merges the retrieved context straight INTO the existing text
        block and PREPENDS it (`utils/misc.py::update_message_content` with
        append=False), so prose and volatile context share one block. That makes
        the volatile part unexcludable: a cache breakpoint marks the end of a
        prefix, so there is no way to cache the question without also caching
        chunks that will be different -- or gone -- next turn. The pipe could
        only retreat a whole message, giving up the current question and the
        preceding assistant answer as well.

        Splitting it out makes the rule uniform with relocated memories: every
        volatile block trails the stable content, and the breakpoint goes on the
        last stable block.

        The text is moved VERBATIM, so what the model reads is unchanged except
        for its position: the context now follows the question instead of
        preceding it. That is the deliberate trade -- Anthropic's "documents
        early" advice is a soft quality heuristic aimed at stable documents,
        while a re-retrieved chunk set inside the cached prefix costs a full
        prefix rewrite on every single turn. Stable documents (native PDF
        upload) are untouched by this and keep their leading position.
        """
        content = msg.get("content")
        if not isinstance(content, list):
            return False

        extracted: list[str] = []
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "text":
                continue
            text = block.get("text", "")
            match = PATTERN_RAG_MESSAGE.search(text)
            if not match:
                continue
            extracted.append(match.group(0))
            # Strip, so a leftover newline cannot itself become cache drift.
            block["text"] = (text[: match.start()] + text[match.end():]).strip()

        if not extracted:
            return False

        # A message that was nothing but RAG would leave an empty text block,
        # which the API rejects.
        msg["content"] = [
            b for b in content
            if not (isinstance(b, dict) and b.get("type") == "text" and not b.get("text", "").strip())
        ]
        msg["content"].append({"type": "text", "text": "\n\n".join(extracted)})
        logger.debug(
            f"📋 RAG: moved {len(extracted)} block(s) into a trailing content block"
        )
        return True

    def _parse_assistant_tool_calls_string(self, content: str) -> list[dict]:
        """Reconstruct structured Claude messages from an OpenWebUI assistant
        string that contains ``<details type="tool_calls">`` HTML blocks.

        OpenWebUI stores the entire assistant turn (including tool calls and
        results) as a single flat text string. To replay the conversation via
        the Claude API we must parse that HTML back into structured
        ``tool_use`` / ``tool_result`` blocks and emit the correct
        assistant→user→assistant sequence.

        Returns a list of ``{"role": ..., "content": [...]}`` dicts. Each
        consecutive run of ``tool_calls`` becomes one assistant message with
        multiple ``tool_use`` blocks followed by a single user message carrying
        all matching ``tool_result`` blocks. Text between tool-call runs
        terminates the current turn and starts a new assistant message.
        """
        segments: list[tuple[str, str]] = []
        last_end = 0
        for m in PATTERN_TOOL_CALLS_BLOCK.finditer(content):
            segments.append(("text", content[last_end:m.start()]))
            segments.append(("tool_call", m.group(1)))
            last_end = m.end()
        segments.append(("text", content[last_end:]))

        messages: list[dict] = []
        current_assistant: list[dict] = []
        pending_results: list[dict] = []

        def flush() -> None:
            """Emit the accumulated assistant/tool_result messages and reset the buffers."""
            if current_assistant:
                messages.append({"role": "assistant", "content": list(current_assistant)})
                current_assistant.clear()
            if pending_results:
                messages.append({"role": "user", "content": list(pending_results)})
                pending_results.clear()

        for kind, data in segments:
            if kind == "text":
                # Emptiness is checked BEFORE the flush, not after. Consecutive
                # tool-call blocks are separated by an empty segment (the pattern
                # eats the newline on both sides), and flushing on that split a
                # single multi-tool assistant turn into one message per tool --
                # a valid but different structure than the live turn, so the
                # prefix diverged there.
                if not data.strip():
                    continue
                # Reuse the existing converter for text (handles compaction
                # extraction and code_interpreter stripping). It will also no-op
                # on the already-extracted tool_calls HTML.
                blocks = self._convert_content_to_claude_format(data, role="assistant")
                if not blocks:
                    continue
                # Only real prose terminates the prior turn. A segment holding
                # nothing but server-tool carriers (web_search and friends are
                # rendered as <details type="tool_calls"> too, but carry
                # data-payload-b64 and are therefore skipped by
                # PATTERN_TOOL_CALLS_BLOCK) belongs to the SAME assistant
                # message it was emitted in. Flushing there produced
                # assistant[text, tool_use] / user[tool_result] /
                # assistant[server_tool_use] -- three messages where the live
                # turn had two.
                if pending_results and any(
                    isinstance(b, dict) and b.get("type") == "text" for b in blocks
                ):
                    # A server tool the model called right after the client
                    # tool_use belongs to that same assistant message; only its
                    # result opens the next one (see server_tool.py, after_client).
                    after_client_ids = {
                        html.unescape(a.get("tool-use-id", ""))
                        for a in (
                            dict(PATTERN_DATA_ATTR.findall(m.group(1)))
                            for m in PATTERN_SERVER_TOOL_USE_BLOCK.finditer(data)
                        )
                        if a.get("after-client") == "true"
                    }
                    while (
                        blocks
                        and blocks[0].get("type") == "server_tool_use"
                        and blocks[0].get("id") in after_client_ids
                    ):
                        current_assistant.append(blocks.pop(0))
                    flush()
                current_assistant.extend(blocks)
            else:  # tool_call
                attrs = dict(PATTERN_TOOL_CALLS_ATTRS.findall(data))
                tc_id = html.unescape(attrs.get("id", "") or "")
                tc_name = html.unescape(attrs.get("name", "") or "")
                if not tc_id or not tc_name:
                    logger.warning(
                        "Skipping malformed <details type='tool_calls'> "
                        "block (missing id/name) during history reconstruction"
                    )
                    continue
                tc_args_raw = html.unescape(attrs.get("arguments", "") or "")
                tc_result_raw = self._canonical_tool_result_text(html.unescape(attrs.get("result", "") or ""))
                tc_done = (attrs.get("done", "true") or "true") == "true"
                tc_error = (attrs.get("error", "false") or "false") == "true"
                try:
                    tc_input = json.loads(tc_args_raw) if tc_args_raw else {}
                    if not isinstance(tc_input, dict):
                        tc_input = {}
                except (json.JSONDecodeError, ValueError):
                    logger.warning(
                        f"Failed to parse tool_use arguments for "
                        f"{tc_name!r} ({len(tc_args_raw)}c)"
                    )
                    tc_input = {}
                current_assistant.append({
                    "type": "tool_use",
                    "id": tc_id,
                    "name": tc_name,
                    "input": tc_input,
                })
                if tc_done:
                    # Route through the same converter as live tool results:
                    # embedded data:image URIs become real image blocks instead
                    # of raw base64 text (~1.5k vs ~170k tokens per image), and
                    # the TOOL_RESULT_MAX_TOKENS backstop applies on replay too.
                    result_content = (
                        self._convert_tool_result_content(tc_result_raw)
                        if tc_result_raw
                        else "(no result)"
                    )
                    result_block: dict = {
                        "type": "tool_result",
                        "tool_use_id": tc_id,
                        "content": result_content,
                    }
                    if tc_error:
                        result_block["is_error"] = True
                else:
                    # Interrupted / aborted tool call — synthesize an error
                    # result so the assistant/user chain stays valid.
                    result_block = {
                        "type": "tool_result",
                        "tool_use_id": tc_id,
                        "content": "tool execution was interrupted",
                        "is_error": True,
                    }
                pending_results.append(result_block)

        flush()
        return messages

    @staticmethod
    def _canonical_tool_result_text(text: str) -> str:
        """The one text form a tool result has, live in the tool loop and on replay.

        The `<details result="...">` attribute stores JSON compacted and plain
        text JSON-quoted (see `_format_tool_result_block`). If the live loop sent
        the tool's raw string instead, every later turn would replay different
        bytes and lose the prompt cache from the first tool result on. Valid JSON
        is compacted, a JSON string literal is unwrapped, anything else is kept.
        """
        try:
            parsed = json.loads(text)
        except (ValueError, TypeError):
            return text
        if isinstance(parsed, str):
            return parsed
        return json.dumps(parsed, ensure_ascii=False)

    def _convert_tool_result_content(self, result_str, user=None):
        """
        Convert a raw client-tool result string into Anthropic tool_result content.

        Detects `data:image/<fmt>;base64,...` data URIs (as produced by e.g. a
        file-reading tool returning a PNG/JPEG) and converts them into real
        Anthropic image blocks instead of sending the raw base64 as TEXT - the
        same image costs ~1.5k tokens as an image block vs. ~170k tokens as
        text, and Claude can actually see it. Mixed text+image output is split
        into ordered text/image blocks; non-image output is returned unchanged
        (as a plain string) except for a token-count backstop
        (UserValves.TOOL_RESULT_MAX_TOKENS) that truncates runaway tool text.

        Returns either a plain string (old behavior: no image, no truncation)
        or a list of Anthropic content blocks (text/image).
        """
        if not isinstance(result_str, str) or not result_str:
            return result_str

        matches = list(PATTERN_TOOL_RESULT_DATA_IMAGE.finditer(result_str))
        if not matches:
            return self._truncate_tool_result_text(result_str, user)

        blocks = []
        last_end = 0
        for match in matches:
            prefix = result_str[last_end:match.start()]
            if prefix.strip():
                blocks.append({"type": "text", "text": self._truncate_tool_result_text(prefix, user)})
            blocks.append(
                self._build_tool_result_image_block(match.group("mime"), match.group("data"), user)
            )
            last_end = match.end()

        suffix = result_str[last_end:]
        if suffix.strip():
            blocks.append({"type": "text", "text": self._truncate_tool_result_text(suffix, user)})

        return blocks if blocks else result_str

    def _truncate_tool_result_text(self, text: str, user=None) -> str:
        """
        Backstop against a runaway non-image tool result blowing the context
        window. Truncates to UserValves.TOOL_RESULT_MAX_TOKENS (estimated as
        len//4 chars). 0 disables the guard. Image blocks are exempt - they
        are already cheap after conversion.
        """
        if not text:
            return text
        max_tokens = 50000
        try:
            user_valves = user.get("valves") if isinstance(user, dict) else None
            if user_valves is not None:
                max_tokens = getattr(user_valves, "TOOL_RESULT_MAX_TOKENS", 50000)
        except Exception:
            pass
        if not max_tokens or max_tokens <= 0:
            return text
        max_chars = max_tokens * 4
        if len(text) <= max_chars:
            return text
        logger.debug(f" Tool result text truncated: {len(text)}c > {max_chars}c limit")
        return text[:max_chars] + "\n[tool result truncated: exceeded TOOL_RESULT_MAX_TOKENS]"

    def _get_tool_result_image_max_dims(self, user=None) -> tuple[int, int]:
        """
        Read the user's OpenWebUI image-compression max dimensions from
        __user__["settings"]["ui"] (keys "imageCompression" bool and
        "imageCompressionSize" {"width":.., "height":..}). Falls back to a
        1568px long-edge cap (Anthropic's own recommended max before it
        downscales anyway) when compression is off or dims aren't set.
        """
        default_dim = 1568
        try:
            ui_settings = (user or {}).get("settings", {}).get("ui", {}) or {}
            if ui_settings.get("imageCompression"):
                size = ui_settings.get("imageCompressionSize") or {}
                width = size.get("width")
                height = size.get("height")
                width = int(width) if width not in (None, "") else None
                height = int(height) if height not in (None, "") else None
                if width and height:
                    return width, height
        except Exception as e:
            logger.debug(f" Failed to read imageCompressionSize, using default: {e}")
        return default_dim, default_dim

    def _build_tool_result_image_block(self, mime_type: str, encoded: str, user=None) -> dict:
        """
        Decode a base64 image payload extracted from a tool result into an
        Anthropic image content block, downscaling it per
        _get_tool_result_image_max_dims() to keep token cost low. Falls back
        to the original image (if under the 25MB cap) or a text placeholder
        on any decode/resize failure - mirrors the size-cap approach used for
        image_url content blocks above.
        """
        media_type = f"image/{mime_type}"
        MAX_IMAGE_SIZE = 25 * 1024 * 1024  # 25 MB (conservative, matches the image_url path)

        try:
            decoded_bytes = base64.b64decode(encoded)
        except Exception as decode_ex:
            logger.debug(f" Tool result image base64 decode failed: {decode_ex}")
            return {"type": "text", "text": "[Image data could not be decoded - invalid base64 format]"}

        final_bytes = decoded_bytes
        final_media_type = media_type

        if PIL_AVAILABLE:
            try:
                import io

                max_w, max_h = self._get_tool_result_image_max_dims(user)
                with PILImage.open(io.BytesIO(decoded_bytes)) as img:
                    img.load()
                    width, height = img.size
                    if width > max_w or height > max_h:
                        scale = min(max_w / width, max_h / height)
                        new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
                        if img.mode == "P":
                            img = img.convert("RGBA")
                        resized = img.resize(new_size, PILImage.LANCZOS)
                        buf = io.BytesIO()
                        resized.save(buf, format="PNG")
                        final_bytes = buf.getvalue()
                        final_media_type = "image/png"
            except Exception as resize_ex:
                logger.debug(f" Tool result image resize failed, sending original: {resize_ex}")
                final_bytes = decoded_bytes
                final_media_type = media_type

        if len(final_bytes) > MAX_IMAGE_SIZE:
            logger.debug(f" Tool result image too large: {len(final_bytes)} bytes")
            return {
                "type": "text",
                "text": f"[Image too large for Anthropic API. Max size: 25MB, received: {len(final_bytes)//1024//1024}MB]",
            }

        return {
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": final_media_type,
                "data": base64.b64encode(final_bytes).decode("ascii"),
            },
        }

    def _convert_tools_to_claude_format(
        self,
        __tools__,
        body: Dict[str, Any],
        actual_model_name: str,
        __user__: Dict[str, Any],
        __metadata__: dict[str, Any],
    ) -> tuple[List[dict], set]:
        """
        Convert OpenWebUI tools format to Claude API format.

        Extracts tool specs from TWO sources:
        1. body.tools - Built-in tools (OpenAI format specs only, no callables)
        2. __tools__ - User tools (specs + callables for execution)

        Args:
            __tools__: Dict of user tools with callables from OpenWebUI
            body: Request body containing body.tools (built-in tool specs)
            actual_model_name: Model name for capability checking
            __user__: User dict for valve overrides
            __metadata__: Metadata dict for checking enforcement flags
        Returns:
            tuple: (Tools in Claude API format, set of API-provided tool names without callables)
        """
        # Tito (B4/C3): a byte-stable frozen tools array replaces the live set.
        _is_tito = getattr(self, "_is_tito", None)
        if _is_tito is not None and _is_tito(__metadata__):
            return self._convert_tito_tools(actual_model_name, __user__, __metadata__)

        claude_tools = []
        tool_names_seen = set()  # Track unique tool names
        api_tool_names = set()  # Track tools from body.tools (no callable, API passthrough)
        forced_tool_name = None
        requested_tool_choice = body.get("tool_choice")
        if isinstance(requested_tool_choice, dict):
            if requested_tool_choice.get("type") == "function":
                forced_tool_name = (requested_tool_choice.get("function") or {}).get("name")
            elif requested_tool_choice.get("type") == "tool":
                forced_tool_name = requested_tool_choice.get("name")

        # Names reserved for Anthropic server-side tools (skip if found in body.tools)
        anthropic_server_tool_names = {"web_search", "web_fetch"}

        # OpenWebUI >= 0.12 Tool Search: OWUI holds large tools back from
        # body.tools, adds its own `search_tools` + `call_tool` and lists the
        # held-back names in a system-prompt manifest. With Claude's native tool
        # search on, the held-back tools are sent with `defer_loading` instead and
        # OWUI's two tools are dropped (the manifest is stripped in pipe()). With
        # it off, OWUI's mechanism runs as is: the held-back tools stay out and
        # `call_tool` is resolved in response/client_tool.py.
        native_tool_search = self._native_tool_search_active(actual_model_name, __user__)
        owui_deferred = set((__metadata__ or {}).get("deferred_tools") or [])
        owui_held_back: set[str] = set()
        if owui_deferred and native_tool_search:
            anthropic_server_tool_names = anthropic_server_tool_names | {
                OWUI_SEARCH_TOOL_NAME,
                OWUI_CALL_TOOL_NAME,
            }
        elif owui_deferred:
            owui_held_back = owui_deferred

        # Open Terminal bridge activation: if native bash / text_editor tools
        # are enabled AND the required Open Terminal callables are present,
        # route Claude's native tool calls through them and hide the raw
        # callables from the regular tool list (Claude only sees the native
        # bash / str_replace_based_edit_tool definitions).
        has_run_command = bool(__tools__ and "run_command" in __tools__ and __tools__["run_command"].get("callable"))
        has_write_file = bool(__tools__ and "write_file" in __tools__ and __tools__["write_file"].get("callable"))
        has_replace_file = bool(__tools__ and "replace_file_content" in __tools__ and __tools__["replace_file_content"].get("callable"))
        # Only bridge when Open Terminal is actually active for this request.
        # `terminal_id` is OpenWebUI's canonical signal (set from the request
        # body when a terminal session is attached); the callables can linger
        # in __tools__ without an active terminal, so gating on presence alone
        # is unreliable. No terminal_id → native tools are not injected and the
        # request falls back to code_execution (see request_payload.py).
        terminal_active = bool(__metadata__ and __metadata__.get("terminal_id"))
        bash_active = self.valves.ENABLE_BASH_TOOL and has_run_command and terminal_active
        text_editor_active = (
            self.valves.ENABLE_TEXT_EDITOR_TOOL
            and has_write_file
            and has_replace_file
            and terminal_active
        )
        terminal_hidden_names: set[str] = set()
        if bash_active:
            terminal_hidden_names.add("run_command")
        if text_editor_active:
            terminal_hidden_names.update({"write_file", "replace_file_content"})
        if terminal_hidden_names:
            logger.debug(
                f"Open Terminal bridge active: hiding {sorted(terminal_hidden_names)} "
                f"(bash={bash_active}, text_editor={text_editor_active})"
            )

        # Extract built-in tools from body.tools (OpenAI format)
        # User tools are collected separately and appended name-sorted. OpenWebUI
        # builds both `body["tools"]` and `__tools__` from a dict whose insertion
        # order follows `tool_ids` — and that order shifts on its own (toggling a
        # tool appends it to the end of `selectedToolIds`, a page reload resets it
        # to the model's own order, MCP servers return whatever order they like).
        # Same tool set, different order, whole prompt cache gone. Sorting makes
        # the tools array depend on the set, not on how the user got there.
        body_user_tools: List[dict] = []
        user_tools: List[dict] = []

        body_tools = body.get("tools", [])
        if body_tools:
            logger.debug(f"Found {len(body_tools)} built-in tools in body.tools")
            for tool_entry in body_tools:
                if tool_entry.get("type") == "function":
                    func = tool_entry.get("function", {})
                    name = func.get("name")
                    # Private helpers (`_get_client`, ...) can sit in a tool's
                    # stored specs; they are not callable tools.
                    if not name or name in tool_names_seen or name.startswith("_"):
                        continue

                    # Skip tools that will be handled by Anthropic server-side tools
                    if name in anthropic_server_tool_names:
                        logger.info(f"Skipping body tool '{name}' — handled by Anthropic server tool")
                        continue

                    # Skip Open Terminal callables that are being bridged to
                    # native bash / text_editor tools.
                    if name in terminal_hidden_names:
                        logger.info(f"Skipping body tool '{name}' — bridged to native Claude tool")
                        continue

                    # Convert OpenAI format to Claude format
                    claude_tool = {
                        "name": name,
                        "description": func.get("description", f"Tool: {name}"),
                        "input_schema": func.get(
                            "parameters", {"type": "object", "properties": {}}
                        ),
                    }
                    body_user_tools.append(claude_tool)
                    tool_names_seen.add(name)
                    # Track as API-provided tool (no callable — for passthrough).
                    # OWUI's `call_tool` has no callable either but is resolved here.
                    if name != OWUI_CALL_TOOL_NAME and not (
                        __tools__ and name in __tools__ and __tools__[name].get("callable")
                    ):
                        api_tool_names.add(name)

            claude_tools.extend(sorted(body_user_tools, key=lambda t: t["name"]))

        # Log user tools from __tools__
        if __tools__ and logger.isEnabledFor(logging.DEBUG):
            # Only attempt serialization if DEBUG is enabled
            try:
                logger.debug(
                    f"Converting {len(__tools__)} user tools: {json.dumps(__tools__, indent=2)}"
                )
            except (TypeError, ValueError):
                # Log tool names only if full serialization fails
                tool_names = list(__tools__.keys())[:10]
                logger.debug(
                    f"Converting {len(__tools__)} user tools (names): {tool_names}{'...' if len(__tools__) > 10 else ''}"
                )
        elif not __tools__:
            logger.debug("No user tools to convert")

        # Add web search tool if enabled OR if metadata enforces it (even if valve is disabled)
        web_search_enabled = self.valves.WEB_SEARCH or __metadata__.get(
            "web_search_enforced", False
        )
        if web_search_enabled and not self.get_model_info(actual_model_name).get(
            "supports_web_search_tool", True
        ):
            logger.warning(f"Web search skipped: /v1/models reports no web search tool for {actual_model_name}")
            web_search_enabled = False
        if web_search_enabled:
            # Get user location values with fallback to global valves
            city = (
                __user__["valves"].WEB_SEARCH_USER_CITY
                or self.valves.WEB_SEARCH_USER_CITY
            )
            region = (
                __user__["valves"].WEB_SEARCH_USER_REGION
                or self.valves.WEB_SEARCH_USER_REGION
            )
            country = (
                __user__["valves"].WEB_SEARCH_USER_COUNTRY
                or self.valves.WEB_SEARCH_USER_COUNTRY
            )
            timezone = (
                __user__["valves"].WEB_SEARCH_USER_TIMEZONE
                or self.valves.WEB_SEARCH_USER_TIMEZONE
            )

            # Build web search tool config
            # web_search_20260209 has dynamic filtering (code execution post-processes results)
            # web_search_20250305 works on all models without dynamic filtering
            model_info_ws = self.get_model_info(actual_model_name)
            use_dynamic = __user__["valves"].ENABLE_DYNAMIC_FILTERING
            if use_dynamic and model_info_ws.get("supports_dynamic_filtering", False):
                web_search_type = "web_search_20260209"
            else:
                web_search_type = "web_search_20250305"
            web_search_tool = {
                "type": web_search_type,
                "name": "web_search",
            }
            # max_uses is only supported on web_search_20250305 (non-dynamic filtering)
            # Dynamic filtering versions (20260209) don't document max_uses support
            if web_search_type == "web_search_20250305":
                web_search_tool["max_uses"] = __user__["valves"].WEB_SEARCH_MAX_USES

            # Only add user_location if at least one field has a value.
            # Only include non-empty fields to avoid Anthropic API validation errors
            # (e.g. country must be ISO 3166-1 alpha-2, can't be empty string)
            if city or region or country or timezone:
                loc: dict = {"type": "approximate"}
                if city:
                    loc["city"] = city
                if region:
                    loc["region"] = region
                if country:
                    loc["country"] = country
                if timezone:
                    loc["timezone"] = timezone
                web_search_tool["user_location"] = loc

            claude_tools.append(web_search_tool)
            tool_names_seen.add("web_search")
            logger.debug(f"Added web_search tool: {web_search_type}")

        # Add web_fetch tool if enabled
        # web_fetch_20260209 has dynamic filtering (requires code execution)
        # web_fetch_20250910 works on all models without dynamic filtering
        model_info = self.get_model_info(actual_model_name)
        if self.valves.WEB_FETCH:
            use_dynamic_fetch = __user__["valves"].ENABLE_DYNAMIC_FILTERING
            if use_dynamic_fetch and model_info.get("supports_dynamic_filtering", False):
                web_fetch_type = "web_fetch_20260209"
            else:
                web_fetch_type = "web_fetch_20250910"
            web_fetch_tool = {
                "type": web_fetch_type,
                "name": "web_fetch",
            }
            # max_uses is only supported on web_fetch_20250910 (non-dynamic filtering)
            # Dynamic filtering versions (20260209) don't document max_uses support
            if web_fetch_type == "web_fetch_20250910":
                web_fetch_tool["max_uses"] = __user__["valves"].WEB_FETCH_MAX_USES
            claude_tools.append(web_fetch_tool)
            tool_names_seen.add("web_fetch")
            logger.debug(f"Added web_fetch tool: {web_fetch_type}")

        # Add advisor tool if enabled (beta). Executor↔advisor pair validation
        # The advisor must be at least as capable as the executor.
        # If the pair is invalid, downgrade the advisor to the next compatible model.
        # Opus 5.5 has no row in Anthropic's advisor compatibility table
        # (2026-09-22), so any advisor would 400 the request. Normalize first so a
        # dated id ("claude-opus-5-5-20260215" from Azure/custom proxies) still
        # trips both the skip guard and the executor->advisor lookup below, matching
        # get_model_info's handling of the same ids.
        normalized_model_name = self._normalize_model_name(actual_model_name)
        if __user__["valves"].ENABLE_ADVISOR_TOOL and normalized_model_name == "claude-opus-5-5":
            logger.warning("Advisor tool skipped: no valid advisor pair for claude-opus-5-5")
        elif __user__["valves"].ENABLE_ADVISOR_TOOL:
            executor_model = normalized_model_name
            advisor_model = __user__["valves"].ADVISOR_MODEL

            # Valid advisor models per executor (advisor must be ≥ executor in capability),
            # strongest first so allowed[0] is the best fallback. These lists already only
            # contain API-supported advisors, so a single membership check covers both
            # "unsupported" and "incompatible" cases.
            valid_advisors = {
                "claude-haiku-4-5": ["claude-opus-5", "claude-opus-4-8", "claude-opus-4-7"],
                "claude-haiku-5-5": [
                    "claude-opus-5-5", "claude-opus-5", "claude-opus-4-8", "claude-opus-4-7",
                    "claude-fable-5-1", "claude-fable-5", "claude-mythos-5-1", "claude-mythos-5",
                    "claude-sonnet-5-5", "claude-sonnet-5", "claude-haiku-5-5",
                ],
                "claude-sonnet-4-6": ["claude-opus-5", "claude-opus-4-8", "claude-opus-4-7"],
                "claude-sonnet-5-5": [
                    "claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5",
                    "claude-fable-5-1", "claude-fable-5", "claude-mythos-5-1", "claude-mythos-5",
                ],
                "claude-sonnet-5": ["claude-opus-5", "claude-opus-4-8"],
                "claude-opus-4-6": ["claude-opus-5", "claude-opus-4-8", "claude-opus-4-7"],
                "claude-opus-4-7": ["claude-opus-5", "claude-opus-4-8", "claude-opus-4-7"],
                "claude-opus-4-8": ["claude-opus-5", "claude-opus-4-8"],
                "claude-opus-5": ["claude-opus-5"],
                "claude-fable-5": ["claude-fable-5"],
                "claude-mythos-5": ["claude-mythos-5"],
            }
            allowed_advisors = valid_advisors.get(executor_model, ["claude-opus-5"])

            adjusted_advisor_model = advisor_model
            if advisor_model not in allowed_advisors:
                adjusted_advisor_model = allowed_advisors[0]
                logger.warning(
                    f"Advisor '{advisor_model}' invalid for executor '{executor_model}'. "
                    f"Downgrading to '{adjusted_advisor_model}'"
                )

            advisor_tool: dict = {
                "type": "advisor_20260301",
                "name": "advisor",
                "model": adjusted_advisor_model,
            }
            if __user__["valves"].ADVISOR_MAX_USES > 0:
                advisor_tool["max_uses"] = __user__["valves"].ADVISOR_MAX_USES
            if __user__["valves"].ADVISOR_CACHING != "off":
                advisor_tool["caching"] = {
                    "type": "ephemeral",
                    "ttl": __user__["valves"].ADVISOR_CACHING,
                }
            claude_tools.append(advisor_tool)
            tool_names_seen.add("advisor")
            logger.debug(
                f"Added advisor tool: model={adjusted_advisor_model} "
                f"max_uses={__user__['valves'].ADVISOR_MAX_USES or 'unlimited'} "
                f"caching={__user__['valves'].ADVISOR_CACHING}"
            )

        # Inject native bash tool (bridged to Open Terminal's run_command)
        if bash_active:
            claude_tools.append({"type": "bash_20250124", "name": "bash"})
            tool_names_seen.add("bash")
            logger.debug("Added native bash tool (bridged to run_command)")

        # Inject native text editor tool (bridged to write_file + replace_file_content)
        if text_editor_active:
            claude_tools.append({
                "type": "text_editor_20250728",
                "name": "str_replace_based_edit_tool",
                "max_characters": self.valves.TEXT_EDITOR_MAX_CHARACTERS,
            })
            tool_names_seen.add("str_replace_based_edit_tool")
            logger.debug(
                f"Added native text_editor tool (bridged to write_file+replace_file_content, "
                f"max_characters={self.valves.TEXT_EDITOR_MAX_CHARACTERS})"
            )

        # Process user tools from __tools__ (these have callables for execution)
        if __tools__ and len(__tools__) > 0:
            for tool_name, tool_data in __tools__.items():
                if not isinstance(tool_data, dict) or "spec" not in tool_data:
                    logger.debug(f"Skipping invalid tool: {tool_name} - missing spec")
                    continue

                spec = tool_data["spec"]

                # Extract basic tool info
                name = spec.get("name", tool_name)

                # Skip if tool name already exists
                if name in tool_names_seen:
                    continue

                if name in anthropic_server_tool_names:
                    continue

                # OpenWebUI's Tool Search held it back; Claude finds it via search_tools.
                if name in owui_held_back:
                    continue

                # Skip if toolname starts with _ or __
                if name.startswith("_"):
                    logger.debug(f"Skipping private tool: {name}")
                    continue

                # Skip Open Terminal callables that are bridged to native
                # Claude bash / text_editor tools — they must not appear as
                # regular user tools or Claude will see duplicates.
                if name in terminal_hidden_names:
                    logger.debug(f"Skipping bridged Open Terminal tool: {name}")
                    continue

                description = spec.get("description", f"Tool: {name}")
                parameters = spec.get("parameters", {})

                # Convert OpenWebUI parameters to Claude input_schema format
                # OpenWebUI parameters are typically already in JSON Schema format
                input_schema = {
                    "type": "object",
                    "properties": parameters.get("properties", {}),
                }

                # Add required fields if they exist
                if "required" in parameters:
                    input_schema["required"] = parameters["required"]

                # Create Claude tool format
                claude_tool = {
                    "name": name,
                    "description": description,
                    "input_schema": input_schema,
                }

                user_tools.append(claude_tool)
                tool_names_seen.add(name)

            claude_tools.extend(sorted(user_tools, key=lambda t: t["name"]))

        user_excludes = normalize_tool_name_list(
            __user__["valves"].TOOL_SEARCH_EXCLUDE_TOOLS
        )

        for claude_tool in claude_tools:
            # Check if tool should be deferred for tool search
            if (
                native_tool_search
                and claude_tool.get("name") in owui_deferred
                and claude_tool["name"] != forced_tool_name
            ):
                claude_tool["defer_loading"] = True
            elif native_tool_search:
                # Skip deferring if tool is in exclusion list, or if the caller
                # executes the tool itself. A passthrough tool is one the client
                # sent in body.tools and will run on its own; making the model
                # search for it first buys nothing and costs an extra round trip
                # before it can answer (#35).
                name = claude_tool["name"]
                if (
                    name not in api_tool_names
                    and name != forced_tool_name
                    and name not in user_excludes
                ):
                    # Calculate tool definition size (JSON representation)
                    tool_json = json.dumps(claude_tool)
                    tool_len = len(tool_json)
                    if len(tool_json) > __user__["valves"].TOOL_SEARCH_MAX_DESCRIPTION_LENGTH:
                        claude_tool["defer_loading"] = True
                    else:
                        logger.debug(f"Tool '{name}' will be loaded normally")

            # Add allowed_callers for programmatic tool calling (only if model supports it)
            # When enabled, tools can be called from code execution
            # With code_execution_20260120 explicitly in the tools list, we can safely
            # add allowed_callers even alongside dynamic filtering tools (20260209) —
            # the explicit code_execution_20260120 supersedes auto-injection.
            if self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
                model_info = self.get_model_info(actual_model_name)
                if model_info.get("supports_programmatic_calling", False):
                    # Only add to user-defined tools (not server tools like web_search, web_fetch, memory)
                    if "type" not in claude_tool:  # Server tools have a "type" field
                        claude_tool["allowed_callers"] = ["code_execution_20260120"]

            # Enable fine-grained tool streaming for user-defined tools
            # Streams tool input JSON without buffering, reducing latency for large inputs
            # GA on all models, no beta header required
            if "type" not in claude_tool:  # Only user-defined tools (not server tools)
                claude_tool["eager_input_streaming"] = True

        if any(tool.get("defer_loading", False) for tool in claude_tools):
            if __user__["valves"].TOOL_SEARCH_TYPE == "regex":
                tool_search_tool = {
                    "type": "tool_search_tool_regex_20251119",
                    "name": "tool_search_tool_regex",
                }
            else:  # bm25 (default)
                tool_search_tool = {
                    "type": "tool_search_tool_bm25_20251119",
                    "name": "tool_search_tool_bm25",
                }
            claude_tools.insert(0, tool_search_tool)

        logger.debug(f"Total tools converted: {len(claude_tools)}")
        for t in claude_tools:
            flags = []
            if t.get("defer_loading"):
                flags.append("DEFERRED")
            if t.get("allowed_callers"):
                flags.append(f"callers={t['allowed_callers']}")
            if t.get("type"):
                flags.append(f"type={t['type']}")
            if t.get("eager_input_streaming"):
                flags.append("eager_stream")
            logger.debug(f"  🔧 Tool: {t.get('name')} [{', '.join(flags) or 'normal'}]")

        return claude_tools, api_tool_names

    def _convert_tito_tools(
        self,
        actual_model_name: str,
        __user__: Dict[str, Any],
        __metadata__: dict[str, Any],
    ) -> tuple[List[dict], set]:
        """Build the Tito tools array (SPEC §2.2 + §5).

        Frozen user tools come from ``TITO_TOOLS_FILE`` (byte-stable across
        outages); the advisor and web_search/web_fetch server tools are built
        from ``TITO_CONFIG`` regardless of the matching valves. No deferral, no
        downgrade guard, no dynamic filtering.
        """
        tito_cfg = self._tito_config()
        tools: List[dict] = []
        names_seen: set[str] = set()

        frozen_fn = getattr(self, "_tito_frozen_tools", None)
        frozen = frozen_fn() if frozen_fn is not None else []
        for t in frozen:
            if not isinstance(t, dict):
                continue
            name = t.get("name")
            if name and name not in names_seen:
                tools.append(t)
                names_seen.add(name)

        # Advisor: always on for tito; the executor->advisor downgrade guard is
        # deliberately skipped (Sonnet-5-5 -> Opus-5-5 is a valid pair).
        advisor_cfg = tito_cfg.get("advisor") or {}
        if advisor_cfg.get("enabled", True):
            # The executor (actual_model_name) can override the advisor by id prefix.
            executor = actual_model_name.split("/")[-1]
            advisor_model = advisor_cfg.get("model") or "claude-opus-5-5"
            for prefix, model in (tito_cfg.get("advisor_by_executor") or {}).items():
                if executor.startswith(prefix):
                    advisor_model = model
                    break
            advisor: dict = {
                "type": "advisor_20260301",
                "name": "advisor",
                "model": advisor_model,
            }
            max_uses = advisor_cfg.get("max_uses")
            if max_uses:
                advisor["max_uses"] = max_uses
            caching = advisor_cfg.get("caching")
            if caching and caching != "off":
                advisor["caching"] = {"type": "ephemeral", "ttl": caching}
            tools.append(advisor)
            names_seen.add("advisor")

        # web_search: pinned to web_search_20250305 (no dynamic filtering), with
        # the Tito max_uses and user_location (only non-empty fields).
        web_search_enabled = self.valves.WEB_SEARCH or (__metadata__ or {}).get(
            "web_search_enforced", False
        )
        if web_search_enabled and self.get_model_info(actual_model_name).get(
            "supports_web_search_tool", True
        ):
            ws: dict = {"type": "web_search_20250305", "name": "web_search"}
            ws["max_uses"] = tito_cfg.get("web_search_max_uses", 3)
            loc_fields = {
                k: v for k, v in (tito_cfg.get("user_location") or {}).items() if v
            }
            if loc_fields:
                ws["user_location"] = {"type": "approximate", **loc_fields}
            tools.append(ws)
            names_seen.add("web_search")

        # web_fetch: default max_uses, pinned for stability.
        if self.valves.WEB_FETCH:
            wf: dict = {"type": "web_fetch_20250910", "name": "web_fetch"}
            wf["max_uses"] = tito_cfg.get("web_fetch_max_uses", 2)
            max_content_tokens = tito_cfg.get("web_fetch_max_content_tokens") or 0
            if max_content_tokens > 0:
                wf["max_content_tokens"] = max_content_tokens
            tools.append(wf)
            names_seen.add("web_fetch")

        return tools, set()

    def _native_tool_search_active(self, actual_model_name: str, __user__: Dict[str, Any]) -> bool:
        """Claude's own tool search (defer_loading) applies to this request.

        Off under programmatic tool calling: deferred tools loaded via tool
        search may bypass allowed_callers enforcement.
        """
        if not __user__["valves"].ENABLE_TOOL_SEARCH:
            return False
        if self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
            return not self.get_model_info(actual_model_name).get("supports_programmatic_calling", False)
        return True

    async def _get_pdf_base64_from_file_id(self, file_id: str) -> Optional[tuple[str, str]]:
        """
        Read a PDF file from storage and return base64 encoded data.

        Args:
            file_id: The OpenWebUI file ID

        Returns:
            tuple[str, str]: (base64_data, filename) or None if not available
        """
        if not FILES_AVAILABLE:
            logger.warning("Files/Storage modules not available for PDF native upload")
            return None

        try:
            file = await Files.get_file_by_id(file_id)
            if not file:
                logger.warning(f"File not found: {file_id}")
                return None

            # Check if it's a PDF
            content_type = file.meta.get("content_type", "")
            filename = file.meta.get("name", file.filename)

            if content_type != "application/pdf" and not filename.lower().endswith(
                ".pdf"
            ):
                logger.debug(f"File {file_id} is not a PDF: {content_type}")
                return None

            # Get file path from storage
            file_path = Storage.get_file(file.path)
            file_path = Path(file_path)

            if not file_path.is_file():
                logger.warning(f"PDF file not found on disk: {file_id}")
                return None

            # Read and encode the PDF
            with open(file_path, "rb") as pdf_file:
                pdf_data = pdf_file.read()
                encoded_data = base64.b64encode(pdf_data).decode("utf-8")

            # Check size limits (Anthropic has 32MB request limit, be conservative)
            MAX_PDF_SIZE = 25 * 1024 * 1024  # 25 MB
            if len(pdf_data) > MAX_PDF_SIZE:
                logger.warning(
                    f"PDF too large for native upload: {len(pdf_data)} bytes"
                )
                return None

            logger.debug(
                f"Successfully encoded PDF: {file_id} ({len(pdf_data)} bytes)"
            )
            return (encoded_data, filename)

        except Exception as e:
            logger.error(f"Error reading PDF file {file_id}: {e}")
            return None

    @staticmethod
    def _collect_file_ids(value: Any) -> List[str]:
        """Recursively collect file/id-like identifiers from a nested dict/list structure."""
        ids: List[str] = []
        if isinstance(value, dict):
            for key in ("id", "file_id"):
                file_id_value = value.get(key)
                if isinstance(file_id_value, str) and file_id_value:
                    ids.append(file_id_value)
            for key in ("file", "meta", "metadata"):
                nested = value.get(key)
                if nested is not None:
                    ids.extend(Pipe._collect_file_ids(nested))
        elif isinstance(value, list):
            for item in value:
                ids.extend(Pipe._collect_file_ids(item))
        return ids

    @classmethod
    def _resolve_full_context_anchors(
        cls,
        marker_kind: str,
        accept,
        __files__: Optional[List[Dict[str, Any]]],
        previous_marker_metadata: List[str],
        processed_messages: List[Dict[str, Any]],
        raw_messages: Optional[List[Dict[str, Any]]] = None,
    ) -> tuple[Dict[str, int], Dict[str, str]]:
        """Decide which user message each full-context file belongs to.

        Shared by the native-PDF path and the plain-text path: both must pin a
        file to the message it was attached to, because a block that moves to
        the newest message every turn rewrites the cache prefix every turn.

        Anchor priority per file:
          1) a marker persisted by an earlier pipe turn,
          2) ownership in OpenWebUI's raw ``message.files``,
          3) the latest user message, for genuinely new uploads.

        Files known only from prior markers are re-included, because OpenWebUI
        does not reliably re-send full-context files in ``__files__`` on
        follow-up turns; dropping them would make the block vanish mid-history.

        ``accept`` filters by filename (PDF vs. everything else). Returns
        ``(file_id -> anchor_msg_idx, file_id -> filename)``, both ordered by
        (anchor, file_id) so the rendered block order cannot drift between turns
        just because the underlying dicts were populated from different sources.
        """
        prior_msg_idx: Dict[str, int] = {}
        prior_filename: Dict[str, str] = {}
        for entry in previous_marker_metadata or []:
            parts = entry.split(":", 2)
            if len(parts) < 3 or parts[1] != marker_kind:
                continue
            try:
                msg_idx = int(parts[0])
            except ValueError:
                continue
            decoded = unquote(parts[2])
            file_id_part, _, fname_part = decoded.partition(":")
            if file_id_part:
                prior_msg_idx[file_id_part] = msg_idx
                if fname_part:
                    prior_filename[file_id_part] = fname_part

        user_msg_count = sum(1 for m in processed_messages if m.get("role") == "user")
        latest_user_msg_idx = max(0, user_msg_count - 1)

        raw_file_msg_idx: Dict[str, int] = {}
        if raw_messages:
            raw_user_msg_idx = -1
            for raw_msg in raw_messages:
                if not isinstance(raw_msg, dict) or raw_msg.get("role") != "user":
                    continue
                raw_user_msg_idx += 1
                for file_id in cls._collect_file_ids(raw_msg.get("files")):
                    raw_file_msg_idx.setdefault(file_id, raw_user_msg_idx)

        anchor: Dict[str, int] = {}
        filename: Dict[str, str] = {}

        for file in __files__ or []:
            if file.get("type") != "file" or file.get("context") != "full":
                continue
            file_id = file.get("id")
            if not file_id:
                continue
            file_name = file.get("name", "")
            if not accept(file_name):
                continue
            anchor[file_id] = prior_msg_idx.get(
                file_id, raw_file_msg_idx.get(file_id, latest_user_msg_idx)
            )
            filename[file_id] = file_name

        for file_id, msg_idx in prior_msg_idx.items():
            if file_id in anchor:
                continue
            anchor[file_id] = msg_idx
            if file_id in prior_filename:
                filename[file_id] = prior_filename[file_id]

        ordered = sorted(anchor.items(), key=lambda kv: (kv[1], kv[0]))
        return (
            {fid: idx for fid, idx in ordered},
            {fid: filename[fid] for fid, _ in ordered if fid in filename},
        )

    async def _get_file_text_from_file_id(self, file_id: str) -> Optional[str]:
        """Return the plain text OpenWebUI extracted for a file, or None.

        This is the same content OpenWebUI itself injects into its ``<context>``
        template for a full-context file, so reading it here changes what the
        model sees only in position, not in substance -- and it keeps working on
        later turns, when the file is gone from ``__files__``.
        """
        if not FILES_AVAILABLE:
            return None
        try:
            file = await Files.get_file_by_id(file_id)
        except Exception as e:
            logger.warning(f"Full-context text: could not load file {file_id}: {e}")
            return None
        if not file:
            return None
        data = getattr(file, "data", None)
        content = data.get("content") if isinstance(data, dict) else None
        if isinstance(content, str) and content.strip():
            return content.strip()
        return None

    async def _get_full_context_texts(
        self,
        __files__: Optional[List[Dict[str, Any]]],
        previous_marker_metadata: List[str],
        processed_messages: List[Dict[str, Any]],
        raw_messages: Optional[List[Dict[str, Any]]] = None,
        exclude_pdfs: bool = True,
    ) -> tuple[Dict[int, List[Dict[str, Any]]], List[str], List[str]]:
        """Turn non-native full-context uploads into anchored, cacheable text blocks.

        A file uploaded with Full Context arrives inside OpenWebUI's
        ``### Task: ... <context><source>...`` template, merged into the last
        user message. The cache-control pass has to treat that template as
        volatile -- for retrieved RAG chunks it genuinely is, they are re-ranked
        against every new question -- so the breakpoint lands *before* it and the
        file is re-sent uncached on every single turn. For a 2 MB EPUB that is
        the whole book, every turn.

        A full-context file is not volatile, though: it is the entire file, the
        same bytes each turn. So it gets the same treatment PDFs already get --
        anchored to the user message it was attached to, placed ahead of the
        prose, and cut out of the RAG template by the caller. From there the
        existing breakpoint covers it and the book is written to cache once.

        Returns ``(anchor_msg_idx -> blocks, markers, filenames)``; the filenames
        are what the caller must strip from the RAG template.
        """
        blocks_by_user_msg: Dict[int, List[Dict[str, Any]]] = {}
        markers: List[str] = []
        filenames: List[str] = []

        if not FILES_AVAILABLE:
            return blocks_by_user_msg, markers, filenames

        anchors, names = self._resolve_full_context_anchors(
            "fctx",
            lambda name: not (exclude_pdfs and name.lower().endswith(".pdf")),
            __files__,
            previous_marker_metadata,
            processed_messages,
            raw_messages,
        )

        for file_id, anchor_msg_idx in anchors.items():
            content = await self._get_file_text_from_file_id(file_id)
            if not content:
                continue
            title = names.get(file_id) or file_id
            blocks_by_user_msg.setdefault(anchor_msg_idx, []).append(
                {
                    "type": "text",
                    "text": f'<source name="{title}">\n{content}\n</source>',
                }
            )
            filenames.append(title)
            markers.append(
                self._create_metadata_marker(
                    "fctx", f"{file_id}:{title}", messagenum=anchor_msg_idx
                )
            )

        if filenames:
            logger.debug(
                f"📎 Full-context text: anchored {len(filenames)} file(s) as cacheable blocks"
            )
        return blocks_by_user_msg, markers, filenames

    async def _get_full_context_pdfs(
        self,
        __files__: Optional[List[Dict[str, Any]]],
        previous_marker_metadata: List[str],
        processed_messages: List[Dict[str, Any]],
        raw_messages: Optional[List[Dict[str, Any]]] = None,
    ) -> tuple[Dict[int, List[Dict[str, Any]]], List[str]]:
        """
        Extract PDFs from __files__ that should be uploaded as native documents.

        Each PDF is anchored to the user-message it was first attached to so that
        the byte-prefix of the conversation stays cache-stable across turns. New
        PDFs are anchored to the most recent user message; PDFs that were already
        anchored on previous turns are restored at the same anchor index by
        re-loading the base64 from disk.

        Args:
            __files__: List of file objects from OpenWebUI (current turn).
            previous_marker_metadata: Marker entries extracted from the prior
                assistant message. Each entry is "msg_idx:id:url_encoded_value".
            processed_messages: Full message list — used to count user messages
                and decide where to anchor new PDFs.
            raw_messages: Original OpenWebUI messages. Historical user messages
                can carry a `files` list, which is the most reliable source for
                restoring the original PDF attachment turn when OpenWebUI keeps
                passing old full-context files in `__files__`.

        Returns:
            tuple:
              - dict[int, list[dict]] mapping user_msg_index → list of document
                blocks to prepend to that message's content.
              - list of metadata markers (already formatted strings) that should
                be appended to the next assistant text response.
        """
        blocks_by_user_msg: Dict[int, List[Dict[str, Any]]] = {}
        markers: List[str] = []

        if not FILES_AVAILABLE:
            return blocks_by_user_msg, markers

        pdf_anchor, pdf_filename = self._resolve_full_context_anchors(
            "pdf",
            lambda name: name.lower().endswith(".pdf"),
            __files__,
            previous_marker_metadata,
            processed_messages,
            raw_messages,
        )

        for file_id, anchor_msg_idx in pdf_anchor.items():
            # Re-load base64 every turn (Anthropic native PDF blocks have no
            # file-id reuse; the bytes must be present for the cache prefix to
            # remain stable)
            result = await self._get_pdf_base64_from_file_id(file_id)
            if not result:
                continue
            encoded_data, filename = result
            title = pdf_filename.get(file_id) or filename

            blocks_by_user_msg.setdefault(anchor_msg_idx, []).append(
                {
                    "type": "document",
                    "source": {
                        "type": "base64",
                        "media_type": "application/pdf",
                        "data": encoded_data,
                    },
                    "title": title,
                }
            )
            markers.append(
                self._create_metadata_marker(
                    "pdf", f"{file_id}:{title}", messagenum=anchor_msg_idx
                )
            )

        return blocks_by_user_msg, markers

    async def _generate_file_download_link(
        self,
        file_id: str,
        api_key: str,
        user_id: str,
    ) -> str:
        """Download file from Anthropic Files API, save to OpenWebUI, return markdown link."""
        try:
            import hashlib
            import io
            import uuid

            client = self._build_anthropic_client(api_key)

            # Get file metadata first
            file_meta = await client.beta.files.retrieve_metadata(file_id=file_id)
            filename = getattr(file_meta, "filename", file_id) or file_id

            # Download file content (async binary response — .read() is a coroutine)
            response = await client.beta.files.download(file_id=file_id)
            content = await response.read()

            # Save to OpenWebUI storage. upload_file(file: BinaryIO, filename, tags)
            # returns a (contents, file_path) tuple; tags is required.
            owui_file_id = str(uuid.uuid4())
            storage_filename = f"code_exec_{owui_file_id}_{filename}"
            _, file_path = Storage.upload_file(io.BytesIO(content), storage_filename, {})

            # Create OpenWebUI file record
            file_hash = hashlib.sha256(content).hexdigest()
            await Files.insert_new_file(
                user_id=user_id,
                form_data=type("FileForm", (), {
                    "model_dump": lambda self_: {
                        "id": owui_file_id,
                        "hash": file_hash,
                        "filename": filename,
                        "path": file_path,
                        "data": {},
                        "meta": {
                            "content_type": getattr(file_meta, "mime_type", "application/octet-stream"),
                            "size": len(content),
                            "source": "anthropic_code_execution",
                            "anthropic_file_id": file_id,
                        },
                    }
                })(),
            )

            # Return markdown download link
            base_url = os.environ.get("WEBUI_URL", "")
            download_url = f"{base_url}/api/v1/files/{owui_file_id}/content"
            return f"[📥 {filename}]({download_url})"

        except Exception as e:
            logger.error(f"Failed to download file {file_id}: {e}")
            return f"⚠️ Failed to download file {file_id}"

    async def _process_files_api_data(
        self,
        __files__: Optional[List[Dict[str, Any]]],
        __event_emitter__: Callable[[Dict[str, Any]], Awaitable[None]],
        processed_messages: List[Dict[str, Any]],
    ) -> tuple[Dict[int, List[Dict[str, Any]]], List[str]]:
        """
        Process files for Anthropic Files API using container_upload.

        Uploads files to Anthropic and caches the file_id in OpenWebUI file metadata.
        Tracks which user message each file belongs to for correct positioning.

        Returns:
            tuple: (
                Dict mapping user_msg_number → list of container_upload blocks,
                List of filenames that were processed (for RAG source removal)
            )
        """
        blocks_by_user_msg: Dict[int, List[Dict[str, Any]]] = {}
        processed_filenames: List[str] = []
        status = StatusEmitter(__event_emitter__)

        async def emit_status(description: str, *, done: bool = False) -> None:
            """Emit a status update via StatusEmitter."""
            if done:
                await status.complete(description)
            else:
                await status.activity(description)

        async def emit_notification(content: str, *, type: str = "warning") -> None:
            """Emit a notification via StatusEmitter."""
            await status.notification(content, type=type)

        if not __files__:
            return blocks_by_user_msg, processed_filenames
        if not FILES_AVAILABLE:
            await emit_status("Files API unavailable", done=True)
            await emit_notification(
                "Anthropic Files API mode was requested, but OpenWebUI Files/Storage support is unavailable in this runtime."
            )
            return blocks_by_user_msg, processed_filenames

        import io

        # Count user messages to determine "current" position for new files
        user_msg_count = sum(1 for m in processed_messages if m["role"] == "user")
        current_user_msg_num = max(0, user_msg_count - 1)  # 0-based

        client = self._build_anthropic_client(self.valves.ANTHROPIC_API_KEY)

        for file in __files__:
            # Skip non-file entries (RAG chunks, knowledge base refs, etc.)
            if (
                file.get("type") != "file"
                or file.get("context") != "full"
                or file.get("collection_name")
                or file.get("docs")
            ):
                continue

            file_id_owui = file.get("id")
            file_name = file.get("name", "unknown")
            if not file_id_owui:
                continue

            # Skip images — they use Vision (base64/URL), not Files API
            content_type = file.get("content_type", "")
            if not content_type:
                # Fallback: check OpenWebUI file meta for content_type
                file_record_check = await Files.get_file_by_id(file_id_owui)
                if file_record_check and file_record_check.meta:
                    content_type = file_record_check.meta.get("content_type", "")
            if content_type and content_type.startswith("image/"):
                logger.debug(f"Skipping image file for Files API: {file_id_owui} ({content_type})")
                continue

            # Look up OpenWebUI file record for cached anthropic_file_id
            file_record = await Files.get_file_by_id(file_id_owui)
            if not file_record:
                logger.warning(f"File not found in DB: {file_id_owui}")
                continue

            meta = file_record.meta or {}
            anthropic_file_id = meta.get("anthropic_file_id")
            msg_num = meta.get("anthropic_file_msg_idx")

            if anthropic_file_id:
                # Cached — reuse without re-uploading
                if msg_num is None:
                    msg_num = current_user_msg_num
                logger.debug(f"♻️ Reusing cached file {file_id_owui} → {anthropic_file_id} (msg {msg_num})")
            else:
                # New file — upload to Anthropic
                try:
                    file_path = Storage.get_file(file_record.path)
                    if not file_path or not Path(file_path).is_file():
                        logger.warning(f"File not on disk: {file_id_owui}")
                        continue

                    with open(file_path, "rb") as f:
                        file_content = f.read()

                    await emit_status(f"☁️ Uploading {file_name}...")

                    upload_result = await client.beta.files.upload(
                        file=(file_name, io.BytesIO(file_content)),
                    )
                    anthropic_file_id = upload_result.id
                    msg_num = current_user_msg_num

                    # Cache in OpenWebUI file metadata
                    await Files.update_file_metadata_by_id(file_id_owui, {
                        "anthropic_file_id": anthropic_file_id,
                        "anthropic_file_msg_idx": msg_num,
                    })

                    logger.info(f"☁️ Uploaded {file_id_owui} → {anthropic_file_id} (msg {msg_num})")

                    await emit_status(f"☁️ Uploaded {file_name}", done=True)
                except Exception as e:
                    logger.error(f"Failed to upload {file_id_owui}: {e}")
                    await emit_notification(f"Failed to upload {file_name}: {str(e)[:100]}")
                    continue

            # Group container_upload block by user message number
            if msg_num not in blocks_by_user_msg:
                blocks_by_user_msg[msg_num] = []
            blocks_by_user_msg[msg_num].append({
                "type": "container_upload",
                "file_id": anthropic_file_id,
            })
            processed_filenames.append(file_name)

        return blocks_by_user_msg, processed_filenames

    async def _validate_and_get_skills(
        self,
        skill_names: List[str],
        api_key: str,
        __event_emitter__: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Validate user-specified skill names against the Anthropic List Skills API.

        Skills can be specified as:
        - Anthropic skills: Short names like "pptx", "xlsx", "docx", "pdf"
        - Custom skills: Full IDs like "skill_01AbCdEfGhIjKlMnOpQrStUv"

        Validation results are cached per API key to avoid repeated API calls.

        Args:
            skill_names: List of skill names/IDs from user's SKILLS valve
            api_key: Anthropic API key
            __event_emitter__: Optional event emitter for status updates

        Returns:
            List of validated skill configurations for the container parameter
        """
        if not skill_names:
            return []

        status = StatusEmitter(__event_emitter__) if __event_emitter__ else None

        async def emit_status(description: str, *, done: bool = False, hidden: bool | None = None) -> None:
            """Emit a status update via StatusEmitter."""
            if status:
                await status.emit(description, done=done, hidden=hidden)

        async def emit_notification(content: str, *, type: str = "warning") -> None:
            """Emit a notification via StatusEmitter."""
            if status:
                await status.notification(content, type=type)

        # Initialize cache for this API key if needed
        if api_key not in self._validated_skills_cache:
            self._validated_skills_cache[api_key] = {}

        cache = self._validated_skills_cache[api_key]

        # Check which skills need validation
        skills_to_validate = [s for s in skill_names if s not in cache]

        # If we have skills to validate, fetch from API
        if skills_to_validate:
            logger.debug(
                f"🔧 Validating {len(skills_to_validate)} skills via API: {skills_to_validate}"
            )

            await emit_status("🔧 Validating Skills...", hidden=True)

            try:
                client = self._build_anthropic_client(api_key)

                # Fetch all available skills
                available_skills = {}

                def index_skill(info: dict[str, Any]) -> None:
                    """Index a skill under its id/display_title and common format aliases (xlsx/pptx/docx/pdf)."""
                    skill_id = info.get("id", "")
                    display_title = info.get("display_title", "") or skill_id
                    for key in (skill_id, skill_id.lower(), display_title.lower()):
                        if key:
                            available_skills[key] = info
                    haystack = f"{skill_id} {display_title}".lower()
                    if "xlsx" in haystack or "excel" in haystack or "spreadsheet" in haystack:
                        available_skills.setdefault("xlsx", info)
                    if "pptx" in haystack or "powerpoint" in haystack or "presentation" in haystack:
                        available_skills.setdefault("pptx", info)
                    if "docx" in haystack or "word" in haystack or "document" in haystack:
                        available_skills.setdefault("docx", info)
                    if "pdf" in haystack:
                        available_skills.setdefault("pdf", info)

                # Fetch Anthropic skills
                try:
                    anthropic_skills = await client.beta.skills.list(
                        source="anthropic", betas=["skills-2025-10-02"]
                    )
                    for skill in anthropic_skills.data:
                        # Store by both id and display_title for flexible matching
                        info = {
                            "id": skill.id,
                            "type": "anthropic",
                            "source": "anthropic",
                            "display_title": getattr(skill, "display_title", skill.id),
                            "latest_version": getattr(
                                skill, "latest_version", "latest"
                            ),
                        }
                        index_skill(info)
                except Exception as e:
                    logger.warning(f"Failed to fetch Anthropic skills: {e}")

                # Fetch custom skills
                try:
                    custom_skills = await client.beta.skills.list(
                        source="custom", betas=["skills-2025-10-02"]
                    )
                    for skill in custom_skills.data:
                        info = {
                            "id": skill.id,
                            "type": "custom",
                            "source": "custom",
                            "display_title": getattr(skill, "display_title", skill.id),
                            "latest_version": getattr(
                                skill, "latest_version", "latest"
                            ),
                        }
                        index_skill(info)
                except Exception as e:
                    logger.warning(f"Failed to fetch custom skills: {e}")

                logger.debug(f"🔧 Found {len(available_skills)} available skills")

                # Validate each skill
                for skill_name in skills_to_validate:
                    skill_lower = skill_name.lower().strip()

                    # Try exact match first
                    if skill_name in available_skills:
                        cache[skill_name] = available_skills[skill_name]
                        logger.debug(f"✓ Validated skill '{skill_name}' (exact match)")
                    # Try lowercase match
                    elif skill_lower in available_skills:
                        cache[skill_name] = available_skills[skill_lower]
                        logger.debug(
                            f"✓ Validated skill '{skill_name}' (case-insensitive match)"
                        )
                    else:
                        # Mark as invalid
                        cache[skill_name] = None
                        logger.warning(
                            f"✗ Invalid skill '{skill_name}' - not found in available skills"
                        )

            except Exception as e:
                logger.error(f"Failed to validate skills: {e}")
                # Mark all as failed validation
                for skill_name in skills_to_validate:
                    cache[skill_name] = None

        # Build the validated skills list
        validated_skills = []
        invalid_skills = []

        for skill_name in skill_names:
            skill_info = cache.get(skill_name)
            if skill_info:
                requested_short_id = skill_name.lower().strip()
                skill_id = (
                    requested_short_id
                    if skill_info.get("type") == "anthropic"
                    and requested_short_id in {"pptx", "xlsx", "docx", "pdf"}
                    else skill_info["id"]
                )
                validated_skills.append(
                    {
                        "type": skill_info["type"],
                        "skill_id": skill_id,
                        "version": "latest",
                    }
                )
            else:
                invalid_skills.append(skill_name)

        if invalid_skills:
            await emit_notification(
                f"⚠️ Invalid Anthropic API Skills ignored: {', '.join(invalid_skills)}. "
                "These are Anthropic API Skills, not OpenWebUI Skills."
            )

        logger.debug(f"🔧 Returning {len(validated_skills)} validated skills")
        return validated_skills

    def _remove_sources_from_rag(
        self, rag_content: str, filenames_to_remove: List[str]
    ) -> str:
        """
        Remove specific <source> tags from RAG content by filename.

        Args:
            rag_content: RAG message with <context> and <source> tags
            filenames_to_remove: List of filenames to remove from RAG sources

        Returns:
            str: RAG content with specified sources removed, or empty string if all sources removed
        """
        if not filenames_to_remove:
            return rag_content

        # Remove each source tag that matches the filenames
        modified = rag_content
        for filename in filenames_to_remove:
            # Match source tags with this filename in the name attribute
            # Need to escape the filename for regex but match it exactly
            pattern = re.compile(
                rf'<source[^>]*name="{re.escape(filename)}"[^>]*>.*?</source>\s*',
                re.DOTALL,
            )
            modified = pattern.sub("", modified)

        # Check if all sources were removed (only <context></context> or empty context remains)
        if PATTERN_EMPTY_CONTEXT.search(modified) or not PATTERN_SOURCE_TAGS.search(
            modified
        ):
            # All sources removed - remove entire RAG template
            logger.debug(f"📋 RAG: All sources removed, clearing entire RAG message")
            return ""

        logger.debug(
            f"📋 RAG: Removed {len(filenames_to_remove)} source(s) from RAG content"
        )
        return modified

    def _remove_specific_sources_from_rag_message(
        self,
        processed_messages: List[Dict[str, Any]],
        filenames_to_remove: List[str],
    ) -> None:
        """
        Remove specific sources from RAG messages by filename.
        Only removes the sources matching the given filenames, keeps other sources.
        If all sources are removed, the entire RAG template is removed.

        Args:
            processed_messages: List of messages to process
            filenames_to_remove: List of filenames whose sources should be removed from RAG
        """
        if not filenames_to_remove:
            return

        # Find the last user message with RAG content
        for i in range(len(processed_messages) - 1, -1, -1):
            msg = processed_messages[i]
            if msg.get("role") != "user":
                continue

            content = msg.get("content")
            if not isinstance(content, list):
                continue

            modified = False
            new_content: List[Dict[str, Any]] = []

            for block in content:
                if block.get("type") != "text":
                    new_content.append(block)
                    continue

                text = block.get("text", "")
                match = PATTERN_RAG_MESSAGE.search(text)

                if not match:
                    new_content.append(block)
                    continue

                # Found RAG content - extract and modify it
                rag_content = match.group(0)
                modified_rag = self._remove_sources_from_rag(
                    rag_content, filenames_to_remove
                )

                start, end = match.span()
                if not modified_rag:
                    # All sources removed - remove entire RAG block
                    new_text = text[:start] + text[end:]
                    logger.debug(
                        f"📋 RAG: Removed entire RAG block (all sources matched)"
                    )
                else:
                    # Some sources remain - update with modified RAG
                    new_text = text[:start] + modified_rag + text[end:]
                    logger.debug(
                        f"📋 RAG: Kept partial RAG content (some sources remain)"
                    )

                # Strip whitespace to prevent cache invalidation from leftover newlines
                new_text = new_text.strip()
                if new_text:
                    new_block = dict(block)
                    new_block["text"] = new_text
                    new_content.append(new_block)

                modified = True

            if modified:
                processed_messages[i]["content"] = new_content
                return  # Only process the first matching user message

    def _extract_and_remove_memories(self, text: str) -> tuple[str, Optional[str]]:
        """
        Extract memories injected by the OpenWebUI Memory System out of the system
        prompt and remove them from it.

        Two injection formats are recognised, because OpenWebUI changed shape:
          * ``<memory_context>...</memory_context>`` (current, utils/memory.py) —
            can sit anywhere in the system message.
          * ``\nUser Context:\n...`` (legacy) — runs to the end of the string.

        Both are re-retrieved and re-ranked per request, so they are never stable
        across turns. Leaving them in ``system`` costs a full prefix rewrite every
        turn (the API reports it as cache_miss_reason=system_changed); the caller
        relocates the return value to the last user message instead.

        Returns:
            tuple[str, Optional[str]]: (cleaned_text, extracted_context)
            - cleaned_text: Original text with all memory blocks removed (stripped)
            - extracted_context: The extracted memories with label, or None if none found
        """
        # Fast path: two substring scans are far cheaper than two regex scans,
        # and presence of the marker is the ground truth. Deliberately *not*
        # gated on a config flag — OpenWebUI decides to inject based on the
        # request's `features.memory` plus an admin-level ConfigVar, neither of
        # which the pipe can observe reliably. A gate that disagrees with what
        # actually arrived is what broke the cache in the first place.
        if "<memory_context>" not in text and "User Context:" not in text:
            return text.strip(), None

        extracted_parts: list[str] = []

        # <memory_context> may appear anywhere; strip every occurrence.
        def _take_memory_context(match) -> str:
            content = match.group(1).strip()
            if content:
                extracted_parts.append(content)
            return ""

        cleaned_text = PATTERN_MEMORY_CONTEXT.sub(_take_memory_context, text)

        # Legacy tail form.
        match = PATTERN_USER_CONTEXT.search(cleaned_text)
        if match:
            context_content = match.group(1).strip()
            if context_content:
                extracted_parts.append(f"User Context:\n{context_content}")
            # Remove "\nUser Context:\n" and everything after it
            cleaned_text = cleaned_text[: match.start()]

        extracted_context = "\n\n".join(extracted_parts) if extracted_parts else None
        return cleaned_text.strip(), extracted_context

    def _create_metadata_marker(self, id: str, value: str, messagenum: int = 0) -> str:
        """Build a URL-encoded inline metadata marker string for embedding in assistant text."""
        # URL-encode to handle special characters
        encoded_value = quote(value, safe="")
        return f" [](anthropic:{messagenum}:{id}:{encoded_value}) "

    def _extract_metadata_marker_from_message(self, message) -> List[str]:
        """
        Extract Anthropic metadata from the LAST assistant message in conversation.
        """
        metadata: List[str] = []
        if not isinstance(message, dict):
            return metadata
        if message.get("role") == "assistant":
            text = None
            content = message.get("content")
            if isinstance(content, list):
                # Join all text blocks for searching, but also update blocks in-place
                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        block_text = block.get("text", "")
                        matches = self.METADATA_PATTERN.findall(block_text)
                        for match in matches:
                            metadata.append(match)
                        # Remove all metadata markers from this block
                        cleaned_text = self.METADATA_PATTERN.sub("", block_text)
                        block["text"] = cleaned_text
            elif isinstance(content, str):
                matches = self.METADATA_PATTERN.findall(content)
                for match in matches:
                    metadata.append(match)
                # Remove all metadata markers from the string
                message["content"] = self.METADATA_PATTERN.sub("", content)
        return metadata

    @staticmethod
    def _encode_block_payload(payload: Any) -> str:
        """Base64-encode a server-tool block payload (JSON) for byte-exact
        round-trip through OpenWebUI storage."""
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        return base64.b64encode(raw.encode("utf-8")).decode("ascii")

    @staticmethod
    def _decode_block_payload(payload_b64: str) -> Optional[Any]:
        """Decode a base64-encoded JSON payload. Returns None on failure."""
        try:
            return json.loads(base64.b64decode(payload_b64).decode("utf-8"))
        except Exception:
            return None

    @staticmethod
    def _block_visibility_key(name: str) -> str:
        """Map a tool name or *_tool_result block type onto its visibility key.

        A single logical block reaches the formatters under several names
        (`tool_search_tool_bm25` for the call, `tool_search_tool_result` for the
        result), but the user hides *one* concept. Normalising here keeps the
        HIDE_BLOCKS valve spelled in concepts rather than wire names.
        """
        key = name[: -len("_tool_result")] if name.endswith("_tool_result") else name
        if key.startswith("tool_search"):
            return "tool_search"
        # bash_code_execution / text_editor_code_execution are variants of the
        # same user-facing concept; hiding "code_execution" must cover all three.
        if key.endswith("code_execution"):
            return "code_execution"
        return key

    def _is_block_hidden(self, name: str) -> bool:
        """True when HIDE_BLOCKS opts this block concept out of visible rendering.

        Read from the request-scoped HIDDEN_BLOCKS ContextVar, which pipe() fills
        from the requesting user's UserValves — hiding a collapsible is a personal
        display preference, not an admin-wide one.
        """
        if SLIM_OUTPUT.get():
            return True
        hidden = HIDDEN_BLOCKS.get()
        if not hidden:
            return False
        return self._block_visibility_key(name) in hidden

    @staticmethod
    def _parse_hidden_blocks(raw: Any) -> frozenset:
        """Normalize the HIDE_BLOCKS valve into a set of block concept keys.

        The valve is a multiselect (``list[str]``) since v0.9.25. Values saved
        under the previous comma-separated ``str`` form are still accepted so an
        upgrade does not silently drop a user's preference.
        """
        if isinstance(raw, str):
            raw = raw.split(",")
        if not raw:
            return frozenset()
        return frozenset(str(part).strip() for part in raw if str(part).strip())

    def _format_hidden_block(self, payloads: list, label_id: str = "") -> str:
        """Render API blocks as an invisible, replay-stable markdown carrier.

        A markdown *link reference definition* is consumed by the tokenizer into
        the link table and produces no token at all, so OpenWebUI renders exactly
        nothing — unlike an HTML comment (shown as escaped text) or an empty
        `[](...)` link (an empty paragraph taking vertical space). The payload
        rides in the destination, which may not contain spaces; base64 satisfies
        that. Read back by ``PATTERN_HIDDEN_BLOCK`` on replay.

        The leading BLANK line is load-bearing, and a single newline is not
        enough: with only one, markdown absorbs the definition into the
        preceding paragraph as a lazy continuation line and renders the whole
        payload as visible text. Verified against marked 9.1.6 with OpenWebUI's
        `breaks: true` — "prose\\n[def]" leaks, "prose\\n\\n[def]" yields no token.
        """
        if SLIM_OUTPUT.get():
            # Nothing will ever replay this run, and the parent agent pays for
            # every byte of it. Drop the carrier entirely.
            return ""
        suffix = f"-{re.sub(r'[^A-Za-z0-9_]', '', label_id)}" if label_id else ""
        return f"\n\n[anthropic-hidden{suffix}]: #{self._encode_block_payload(payloads)}\n"

    @staticmethod
    def _stringify_terminal_result(result: Any) -> str:
        """Normalize Open Terminal callable results to a plain string.

        ``execute_tool_server`` returns a ``(data, headers)`` tuple where
        ``headers`` is a ``CIMultiDictProxy`` (not JSON-serializable). The
        OpenWebUI middleware unpacks ``[0]`` before dumping; we do the same
        here, then JSON-encode the data half.
        """
        if isinstance(result, tuple) and result:
            result = result[0]
        if isinstance(result, str):
            return result
        try:
            return json.dumps(result, ensure_ascii=False, default=str)
        except (TypeError, ValueError):
            return str(result)

    async def _emit_terminal_event(
        self,
        emitter: Optional[Callable],
        event_type: str,
        path: str = "",
    ) -> None:
        """Emit a ``terminal:*`` UI event so Open Terminal refreshes the panel.

        Mirrors OpenWebUI's ``terminal_event_handler``: run_command → empty
        data, file ops → ``{"path": ...}``. Best-effort — event emission must
        never break tool execution, so failures are swallowed.
        """
        if not emitter:
            return
        data = {"path": path} if path else {}
        try:
            await emitter({"type": f"terminal:{event_type}", "data": data})
        except Exception:
            logger.debug("terminal:%s event emit failed", event_type, exc_info=True)

    async def _dispatch_bash_tool(
        self,
        tool_input: dict,
        __tools__: dict,
        emitter: Optional[Callable] = None,
    ) -> str:
        """Bridge native bash tool calls to Open Terminal's run_command callable.

        Open Terminal's `run_command` is *asynchronous*: it returns a process
        descriptor (``id``, ``status="running"``, empty ``output``) immediately
        and the actual stdout/stderr must be polled via ``get_process_status``.
        This wrapper hides that detail from the model — it polls until the
        process completes (or times out) and returns a single concatenated
        result string, so Claude's bash tool semantics ("send command, receive
        output") are preserved.

        - {command: "..."}  → run_command + poll until done.
        - {restart: true}   → no native restart endpoint exists; reset CWD via `cd ~`.
        """
        try:
            run_cmd = __tools__.get("run_command", {}).get("callable")
            if not run_cmd:
                return "Error: run_command callable is not available."
            if tool_input.get("restart"):
                await run_cmd(command="cd ~")
                await self._emit_terminal_event(emitter, "run_command")
                return "Bash session reset (working dir → $HOME)."
            command = tool_input.get("command", "")
            if not command:
                return "Error: missing required parameter `command`."

            result = await self._run_terminal_command(__tools__, command)
            await self._emit_terminal_event(emitter, "run_command")
            return result
        except Exception as e:
            logger.exception("bash dispatch failed")
            return f"Error executing bash command: {e}"

    async def _run_terminal_command(self, __tools__: dict, command: str) -> str:
        """Run a shell command via Open Terminal and wait for its result.

        Open Terminal's ``run_command`` is asynchronous by default, but both
        ``run_command`` and ``get_process_status`` accept a server-side
        long-poll ``wait`` (≤300s) that returns early when the process exits.
        Prefer that; fall back to sleep-polling for older terminal builds.
        Path/query parameter names must match the OpenAPI spec exactly
        (``process_id``, not ``id``) — OpenWebUI's tool wrapper silently drops
        unknown parameters, which turns into 404 "Process not found"."""
        run_cmd = __tools__.get("run_command", {}).get("callable")
        if not run_cmd:
            return "Error: run_command callable is not available."
        timeout_s = max(5, int(self.valves.BASH_TOOL_TIMEOUT))
        deadline = time.monotonic() + timeout_s
        try:
            raw = await run_cmd(command=command, wait=min(timeout_s, 300))
        except TypeError:
            raw = await run_cmd(command=command)
        data = self._parse_terminal_payload(raw)

        # Synchronous path: server returned a final status (no id, or already done).
        if not isinstance(data, dict) or "id" not in data:
            return self._stringify_terminal_result(raw)
        status = data.get("status")
        if status and status != "running":
            return self._format_bash_process_result(data)

        process_id = data["id"]
        poll_cb = __tools__.get("get_process_status", {}).get("callable")
        if not poll_cb:
            # No polling tool available — surface the async descriptor as-is.
            return self._stringify_terminal_result(raw)

        delay = 0.25  # exponential backoff: 0.25 → 0.5 → 1 → 2 (cap)
        offset = 0
        collected: list = list(data.get("output") or [])
        last_status: dict = data
        use_wait = True
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                last_status["status"] = last_status.get("status") or "timeout"
                last_status["timed_out_after_s"] = timeout_s
                break
            try:
                if use_wait:
                    poll_raw = await poll_cb(
                        process_id=process_id, offset=offset, wait=min(remaining, 25)
                    )
                else:
                    await asyncio.sleep(delay)
                    delay = min(delay * 2, 2.0)
                    poll_raw = await poll_cb(process_id=process_id, offset=offset)
            except TypeError:
                # Older terminal builds may not accept `wait` / `offset`
                if use_wait:
                    use_wait = False
                    continue
                poll_raw = await poll_cb(process_id=process_id)
            poll_data = self._parse_terminal_payload(poll_raw)
            if not isinstance(poll_data, dict):
                last_status = {"id": process_id, "status": "unknown"}
                break
            if "status" not in poll_data and "output" not in poll_data:
                # Error payload (e.g. {"detail": "Process not found"}) — stop
                # instead of hammering the endpoint until the deadline.
                collected.append(json.dumps(poll_data))
                last_status = {"id": process_id, "status": "error"}
                break
            last_status = poll_data
            new_chunk = poll_data.get("output") or []
            if isinstance(new_chunk, list):
                collected.extend(new_chunk)
                offset = poll_data.get("next_offset", offset + len(new_chunk))
            if poll_data.get("status") and poll_data["status"] != "running":
                break

        last_status["output"] = collected
        return self._format_bash_process_result(last_status)

    async def _await_tool_approval(self, tool_call_data: dict) -> tuple[bool, Any]:
        """Ask the user to allow this tool call when approval mode is 'ask'.

        OpenWebUI 0.11.1 added human-in-the-loop tool approval, but it is enforced
        inside `utils/middleware.py` — i.e. only around OpenWebUI's OWN tool loop.
        A manifold that runs its own loop (this one) would execute tools
        unchallenged while the UI claims approval is on, so the gate is
        reproduced here at the single point where a tool coroutine is awaited.

        Returns ``(approved, denial_payload)``. The denial payload is fed back to
        Claude as this call's tool result, so a refusal reads as a normal
        (negative) result and the tool loop continues instead of stalling.
        """
        mode, event_call = TOOL_APPROVAL.get()
        if mode != "ask" or event_call is None:
            return True, None

        name = tool_call_data.get("name", "tool")
        try:
            args = json.dumps(
                tool_call_data.get("input") or {}, ensure_ascii=False, indent=2
            )
        except (TypeError, ValueError):
            args = str(tool_call_data.get("input"))
        if len(args) > 2000:
            args = args[:2000] + "\n… (truncated)"

        try:
            answer = await event_call(
                {
                    "type": "confirmation",
                    "data": {
                        "title": f"Run tool: {name}?",
                        "message": f"The model wants to call `{name}` with:\n\n```json\n{args}\n```",
                        # OpenWebUI >= 0.12 shows its native Tool Permissions
                        # dialog (incl. "always allow") when tool_call is set.
                        "tool_call": {
                            "id": tool_call_data.get("id"),
                            "name": name,
                            "arguments": tool_call_data.get("input") or {},
                        },
                    },
                }
            )
        except Exception as e:
            # A broken approval channel must not silently turn into free
            # execution — that is the exact failure the gate exists to prevent.
            logger.warning("Tool approval prompt failed for '%s': %s", name, e)
            answer = False

        # Only a literal True approves: a timeout or closed tab comes back as a
        # truthy {"error": ...} / {"status": "cancelled"} dict.
        if answer is True:
            logger.info("Tool '%s' approved by user", name)
            return True, None

        logger.info("Tool '%s' denied by user", name)
        return False, json.dumps(
            {"error": f"The user denied permission to run '{name}'."},
            ensure_ascii=False,
        )

    async def _await_tool_task_result(
        self,
        tool_call_data: dict,
        awaitable: Awaitable[Any],
        timeout_s: Optional[float] = None,
    ) -> tuple[dict, Any, Optional[Exception]]:
        """Await a tool coroutine and keep its tool_use metadata attached.

        ``timeout_s`` overrides the generic TOOL_CALL_TIMEOUT valve — the Open
        Terminal bash/text_editor bridges poll internally up to
        BASH_TOOL_TIMEOUT and must not be killed early by the generic limit."""
        if timeout_s is None:
            timeout_s = getattr(self.valves, "TOOL_CALL_TIMEOUT", self.TOOL_CALL_TIMEOUT)

        approved, denial = await self._await_tool_approval(tool_call_data)
        if not approved:
            if hasattr(awaitable, "close"):
                awaitable.close()  # never started; release it without a warning
            return tool_call_data, denial, None

        try:
            result = await asyncio.wait_for(awaitable, timeout=max(1, float(timeout_s)))
            return tool_call_data, result, None
        except asyncio.TimeoutError:
            return tool_call_data, None, TimeoutError(
                f"tool call timed out after {timeout_s}s"
            )
        except Exception as e:
            return tool_call_data, None, e

    @staticmethod
    def _parse_terminal_payload(raw: Any) -> Any:
        """Normalize an Open Terminal callable result into a Python object.

        ``execute_tool_server`` returns ``(data, headers)``. ``data`` is usually
        already a dict, but some callables stringify their JSON. Handle both."""
        if isinstance(raw, tuple) and raw:
            raw = raw[0]
        if isinstance(raw, str):
            try:
                return json.loads(raw)
            except (TypeError, ValueError):
                return raw
        return raw

    @staticmethod
    def _format_bash_process_result(data: dict) -> str:
        """Render a completed Open Terminal process descriptor as a readable
        text payload for Claude. Concatenates ``output`` lines (which may be
        ``{stream: stdout|stderr, data: "..."}`` objects or plain strings) and
        appends exit metadata."""
        chunks_out: list[str] = []
        chunks_err: list[str] = []
        for entry in data.get("output") or []:
            if isinstance(entry, dict):
                stream = entry.get("stream") or entry.get("type") or "stdout"
                text = entry.get("data") or entry.get("text") or ""
                (chunks_err if stream == "stderr" else chunks_out).append(str(text))
            else:
                chunks_out.append(str(entry))
        stdout = "".join(chunks_out).rstrip()
        stderr = "".join(chunks_err).rstrip()

        parts: list[str] = []
        if stdout:
            parts.append(stdout)
        if stderr:
            parts.append(f"[stderr]\n{stderr}")

        meta_bits: list[str] = []
        status = data.get("status")
        # Open Terminal reports success as "done"; older builds may use "completed".
        if status and status not in ("done", "completed"):
            meta_bits.append(f"status={status}")
        exit_code = data.get("exit_code")
        if exit_code not in (None, 0):
            meta_bits.append(f"exit_code={exit_code}")
        if data.get("truncated"):
            meta_bits.append("truncated=true")
        if "timed_out_after_s" in data:
            meta_bits.append(f"timed_out_after_s={data['timed_out_after_s']}")
        if meta_bits:
            parts.append("[" + " ".join(meta_bits) + "]")

        if not parts:
            return "(no output)"
        return "\n".join(parts)

    async def _dispatch_text_editor_tool(
        self,
        tool_input: dict,
        __tools__: dict,
        emitter: Optional[Callable] = None,
    ) -> str:
        """Bridge native text_editor (str_replace_based_edit_tool) calls to
        Open Terminal's write_file / replace_file_content + run_command fallback
        for view/insert operations.
        """
        try:
            command = tool_input.get("command", "")
            path = tool_input.get("path", "")
            run_cmd = __tools__.get("run_command", {}).get("callable")

            if command == "view":
                # Prefer run_command with sed/cat -n; directory listings use ls.
                if not run_cmd:
                    return "Error: run_command callable required for `view`."
                view_range = tool_input.get("view_range")
                # Escape path minimally for shell
                safe_path = path.replace("'", "'\\''")
                if view_range and isinstance(view_range, list) and len(view_range) == 2:
                    start, end = view_range
                    if end == -1:
                        shell = f"sed -n '{int(start)},$p' '{safe_path}' | nl -ba -s': ' -w1"
                    else:
                        shell = f"sed -n '{int(start)},{int(end)}p' '{safe_path}' | nl -ba -s': ' -v{int(start)} -w1"
                else:
                    # Detect directory vs file, fall back to ls for dirs
                    shell = (
                        f"if [ -d '{safe_path}' ]; then ls -la '{safe_path}'; "
                        f"else cat -n '{safe_path}'; fi"
                    )
                text = await self._run_terminal_command(__tools__, shell)
                # view is read-only → open the file preview in the panel.
                await self._emit_terminal_event(emitter, "display_file", path)
                max_chars = self.valves.TEXT_EDITOR_MAX_CHARACTERS
                if len(text) > max_chars:
                    text = text[:max_chars] + f"\n…[truncated to {max_chars} chars]"
                return text

            elif command == "str_replace":
                replace_cb = __tools__.get("replace_file_content", {}).get("callable")
                if not replace_cb:
                    return "Error: replace_file_content callable is not available."
                old_str = tool_input.get("old_str", "")
                new_str = tool_input.get("new_str", "")
                result = await replace_cb(path=path, old_str=old_str, new_str=new_str)
                await self._emit_terminal_event(emitter, "replace_file_content", path)
                return self._stringify_terminal_result(result)

            elif command == "create":
                write_cb = __tools__.get("write_file", {}).get("callable")
                if not write_cb:
                    return "Error: write_file callable is not available."
                file_text = tool_input.get("file_text", "")
                result = await write_cb(path=path, content=file_text)
                await self._emit_terminal_event(emitter, "write_file", path)
                return self._stringify_terminal_result(result)

            elif command == "insert":
                # Implement via run_command: read → splice → write back.
                if not run_cmd:
                    return "Error: run_command callable required for `insert`."
                insert_line = int(tool_input.get("insert_line", 0))
                insert_text = tool_input.get("insert_text", "")
                payload = json.dumps({
                    "path": path,
                    "line": insert_line,
                    "text": insert_text,
                }, ensure_ascii=False)
                # Embed the JSON inside a python3 heredoc; parse with json.loads
                # so newlines/quotes in payload are safe.
                shell = (
                    "python3 <<'PYEOF'\n"
                    "import json\n"
                    f"d=json.loads({json.dumps(payload)})\n"
                    "p=d['path']; ln=d['line']; t=d['text']\n"
                    "with open(p,'r',encoding='utf-8') as f: lines=f.readlines()\n"
                    "ins=t if t.endswith('\\n') else t+'\\n'\n"
                    "lines.insert(ln, ins)\n"
                    "with open(p,'w',encoding='utf-8') as f: f.writelines(lines)\n"
                    "print(f'Inserted {len(ins.splitlines())} line(s) at position {ln} in {p}')\n"
                    "PYEOF"
                )
                result_text = await self._run_terminal_command(__tools__, shell)
                # insert mutates the file → treat as a content replacement refresh.
                await self._emit_terminal_event(emitter, "replace_file_content", path)
                return result_text

            else:
                return f"Error: unsupported text_editor command '{command}'."
        except Exception as e:
            logger.exception("text_editor dispatch failed")
            return f"Error in text_editor.{tool_input.get('command', '?')}: {e}"

    def _format_server_tool_use_block(
        self,
        tool_name: str,
        tool_use_id: str,
        tool_input: Any,
        display_body: str = "",
        *,
        result_payload: Optional[Any] = None,
        result_block_type: str = "",
        result_summary: str = "",
        result_display_body: str = "",
        after_client: bool = False,
    ) -> str:
        """Persist a server_tool_use block (web_search, web_fetch, code_execution…)
        as collapsible <details> HTML carrying the opaque payload in a
        ``data-payload-b64`` attribute. Needed so the block can be
        reconstructed byte-exact on the next turn's API replay — otherwise
        thinking-block positions shift and the API rejects the assistant
        message with "thinking blocks cannot be modified".

        If ``result_payload`` + ``result_block_type`` are provided, the carrier
        ALSO embeds the matching *_tool_result payload via ``data-result-payload-b64``
        and ``data-result-block-type``. This lets a single visible collapsible
        represent BOTH the tool call and its result (API replay still emits
        two separate blocks in their original order).
        """
        payload = {
            "type": "server_tool_use",
            "id": tool_use_id,
            "name": tool_name,
            "input": tool_input if isinstance(tool_input, (dict, list)) else {},
        }
        payload_b64 = self._encode_block_payload(payload)
        icon = {
            "web_search": "🔍",
            "web_fetch": "🌐",
            "tool_search_tool_regex": "🧰",
            "tool_search_tool_bm25": "🧰",
            "advisor": "🧑‍⚖️",
        }.get(tool_name, "🔧")
        hint = ""
        if isinstance(tool_input, dict):
            hint = tool_input.get("query") or tool_input.get("url") or ""
            if not hint:
                # tool_search_tool_regex uses "patterns" (list),
                # tool_search_tool_bm25 uses "queries" (list).
                for list_key in ("patterns", "queries"):
                    val = tool_input.get(list_key)
                    if isinstance(val, list) and val:
                        hint = ", ".join(str(v) for v in val[:3])
                        break
        default_summary = f"{icon} {tool_name}"
        if hint:
            default_summary += f": {str(hint)[:120]}"

        result_attrs = ""
        result_payload_dict = (
            {
                "type": result_block_type,
                "tool_use_id": tool_use_id,
                "content": result_payload,
            }
            if result_payload is not None and result_block_type
            else None
        )

        if self._is_block_hidden(tool_name):
            # Hidden: the whole <details> goes, not just its body. The status
            # emitter carries the user-facing information for this turn; the
            # carrier below only has to survive replay.
            blocks = [payload] + ([result_payload_dict] if result_payload_dict else [])
            return self._format_hidden_block(blocks, tool_use_id)

        if result_payload_dict is not None:
            result_payload_b64 = self._encode_block_payload(result_payload_dict)
            # NOTE: attribute key MUST NOT contain "type=" as a substring.
            # marked's attribute tokenizer `(\w+)="(.*?)"` greedily picks up
            # `type="..."` anywhere in the tag and overwrites the primary
            # `type="tool_calls"`. Using `data-result-kind` instead of
            # `data-result-block-type` avoids that collision.
            result_attrs = (
                f' data-result-kind="{html.escape(result_block_type)}"'
                f' data-result-payload-b64="{result_payload_b64}"'
            )
            summary_text = result_summary or default_summary
            body_src = result_display_body or display_body
        else:
            summary_text = default_summary
            body_src = display_body

        # NOTE: type="tool_calls" (not "server_tool_use") is intentional —
        # OpenWebUI's Svelte parser only groups consecutive <details> into a
        # single "Exploring/Explored" bubble when each one carries
        # type ∈ {tool_calls, reasoning, code_interpreter}. A custom type
        # between reasoning and code_interpreter would break the group.
        # data-block-kind disambiguates our carriers from regular OpenWebUI
        # tool_calls UI artifacts (which we still strip on replay).
        #
        # CRITICAL: empty body MUST NOT produce a blank line between
        # <summary> and </details>. Markdown tokenizer treats `\n\n` as
        # block break and splits the adjacent <details> out of the group.
        body_part = f"{body_src}\n" if body_src else ""
        after_client_attr = ' data-after-client="true"' if after_client else ""
        return (
            f'<details type="tool_calls" done="true"'
            f' data-block-kind="server_tool_use"'
            f' data-tool-name="{html.escape(tool_name)}"'
            f' data-tool-use-id="{html.escape(tool_use_id)}"'
            f' data-payload-b64="{payload_b64}"'
            f'{after_client_attr}'
            f'{result_attrs}>\n'
            f'<summary>{html.escape(summary_text)}</summary>\n'
            f"{body_part}"
            f"</details>\n"
        )

    def _format_server_tool_result_block(
        self,
        block_type: str,
        tool_use_id: str,
        content_payload: Any,
        display_body: str = "",
        summary_text: str = "",
    ) -> str:
        """Persist a *_tool_result block (web_search/web_fetch/code_execution
        results) as collapsible <details> HTML with opaque payload in
        ``data-payload-b64``. See _format_server_tool_use_block for rationale.
        """
        payload = {
            "type": block_type,
            "tool_use_id": tool_use_id,
            "content": content_payload,
        }
        if self._is_block_hidden(block_type):
            return self._format_hidden_block([payload], tool_use_id)
        payload_b64 = self._encode_block_payload(payload)
        summary = summary_text or block_type
        # NOTE: type="tool_calls" — see _format_server_tool_use_block.
        # Empty body avoids `\n\n` which breaks markdown grouping.
        body_part = f"{display_body}\n" if display_body else ""
        return (
            f'<details type="tool_calls" done="true"'
            f' data-block-kind="server_tool_result"'
            f' data-block-type="{html.escape(block_type)}"'
            f' data-tool-use-id="{html.escape(tool_use_id)}"'
            f' data-payload-b64="{payload_b64}">\n'
            f"<summary>{html.escape(summary)}</summary>\n"
            f"{body_part}"
            f"</details>\n"
        )

    def _serialize_tool_result_content(self, result_block: Any) -> Optional[Any]:
        """Best-effort serialization of a Claude server-tool result payload
        into a JSON-serializable form. Returns None if nothing to persist."""
        if result_block is None:
            return None
        if hasattr(result_block, "model_dump"):
            try:
                return result_block.model_dump(exclude_none=True, mode="json")
            except Exception:
                try:
                    return result_block.model_dump(exclude_none=True)
                except Exception:
                    return None
        if isinstance(result_block, (dict, list, str, int, float, bool)):
            return result_block
        return None

    async def _persist_server_tool_result(
        self,
        content_block: Any,
        block_type: str,
        emit_message_delta,
        summary_text: str = "",
    ) -> None:
        """Emit a hidden <details type="server_tool_result"> carrying the full
        API payload, so the next turn can reconstruct the exact assistant
        block sequence. Required alongside the visible display block
        (<details type="code_interpreter">) which is stripped on replay."""
        tool_use_id = getattr(content_block, "tool_use_id", "") or ""
        if not tool_use_id:
            return
        result_block = getattr(content_block, "content", None)
        serialized = self._serialize_tool_result_content(result_block)
        if serialized is None:
            serialized = {}
        persisted = self._format_server_tool_result_block(
            block_type=block_type,
            tool_use_id=tool_use_id,
            content_payload=serialized,
            display_body="",
            summary_text=summary_text or block_type,
        )
        await emit_message_delta(persisted)

    def _format_compaction_block(self, summary: str) -> str:
        """Format a compaction block as a collapsible <details> for display/storage."""
        if self._is_block_hidden("compaction"):
            return self._format_hidden_block([{"type": "compaction", "content": summary}])
        return (
            '<details type="compaction">\n'
            "<summary>📦 Context Summary</summary>\n\n"
            f"{summary}\n\n"
            "</details>\n\n"
        )

    @staticmethod
    def _append_block_to_text(text: str, block: str) -> str:
        """Append a rendered block with a safe markdown/html separator."""
        if not text:
            return block
        if not block:
            return text
        if text.endswith(("\n", "\r")) or block.startswith(("\n", "\r")):
            return text + block
        return f"{text}\n{block}"

    def _format_thinking_block(
        self, content: str, duration: Optional[float] = None,
        signature: Optional[str] = None,
    ) -> str:
        """Format a thinking block with OpenWebUI native <details type='reasoning'> format.

        This produces the same format that OpenWebUI's built-in pipes use,
        enabling proper spinner, localized text, and collapsible behavior.

        ``signature`` (when provided) is persisted as an HTML attribute so the
        block can be reconstructed as a valid Claude API ``thinking`` block on
        subsequent turns. The signature is an opaque server-issued token that
        must be sent back byte-exact; without it, the API rejects replayed
        thinking blocks with a 400 error.
        """
        if SLIM_OUTPUT.get():
            # A sub-agent's reasoning is not part of its answer. The parent only
            # needs the conclusion, and the signature is worthless here because
            # the block is never replayed.
            return ""

        # Profile hide_thinking (mimi): no visible reasoning at all. While
        # streaming emit nothing; when done, emit the block in the invisible
        # carrier so the next turn can replay it byte-exact.
        _prof_cv = getattr(self, "TITO_PROFILE", None)
        _prof = _prof_cv.get() if _prof_cv is not None else None
        if isinstance(_prof, dict) and _prof.get("hide_thinking"):
            if duration is None or not signature:
                return ""
            return self._format_hidden_block(
                [{"type": "thinking", "thinking": content, "signature": signature}]
            )

        # Escape content and add > prefix per line (OpenWebUI quota block style)
        escaped_lines = "\n".join(
            f"> {html.escape(line)}" if not line.startswith(">") else html.escape(line)
            for line in content.splitlines()
        )

        sig_attr = f' data-signature="{html.escape(signature)}"' if signature else ""

        if duration is not None:
            duration_int = int(duration)
            return (
                f'<details type="reasoning" done="true" duration="{duration_int}"{sig_attr}>\n'
                f"<summary>Thought for {duration_int} seconds</summary>\n"
                f"{escaped_lines}\n"
                f"</details>\n"
            )
        else:
            return (
                f'<details type="reasoning" done="false"{sig_attr}>\n'
                f"<summary>Thinking…</summary>\n"
                f"{escaped_lines}\n"
                f"</details>\n"
            )

    def _format_tool_result_block(
        self,
        tool_call_id: str,
        tool_name: str,
        tool_input: dict,
        tool_output: str,
        is_error: bool = False,
        done: bool = True,
        embeds: list = None,
        files: list = None,
    ) -> str:
        """Format a tool result block with OpenWebUI native <details type='tool_calls'> format.

        This produces the same format that OpenWebUI's built-in pipes use,
        enabling proper spinner, localized text, and collapsible behavior.

        Args:
            done: If True, shows "Tool Executed". If False, shows "Executing..." with spinner.
            embeds: List of embed content (HTML strings, URLs) from process_tool_result.
            files: List of file dicts from process_tool_result.
        """
        if SLIM_OUTPUT.get():
            # The tool ran; only its effect on the answer matters to the parent
            # agent. Arguments, raw result, embeds and file chips are markup a
            # human would expand -- nobody will.
            return ""

        # Escape arguments for HTML attribute
        escaped_args = (
            html.escape(json.dumps(tool_input, ensure_ascii=False))
            if tool_input
            else ""
        )

        done_str = "true" if done else "false"
        summary = "Tool Executed" if done else "Executing..."
        error_attr = ' error="true"' if is_error and done else ""

        if done:
            # Escape result for HTML attribute
            try:
                if isinstance(tool_output, str):
                    try:
                        parsed = json.loads(tool_output)
                        escaped_result = html.escape(
                            json.dumps(parsed, ensure_ascii=False)
                        )
                    except (json.JSONDecodeError, ValueError):
                        escaped_result = html.escape(
                            json.dumps(tool_output, ensure_ascii=False)
                        )
                else:
                    escaped_result = html.escape(
                        json.dumps(tool_output, ensure_ascii=False)
                    )
            except Exception:
                escaped_result = html.escape(
                    json.dumps(str(tool_output), ensure_ascii=False)
                )

            escaped_embeds = (
                html.escape(json.dumps(embeds, ensure_ascii=False))
                if embeds
                else ""
            )

            return (
                f'<details type="tool_calls" done="{done_str}" id="{html.escape(tool_call_id)}" name="{html.escape(tool_name)}" '
                f'arguments="{escaped_args}" result="{escaped_result}" '
                f'files="{html.escape(json.dumps(files)) if files else ""}" '
                f'embeds="{escaped_embeds}"{error_attr}>\n'
                f"<summary>{summary}</summary>\n"
                f"</details>\n"
            )
        else:
            # In-progress tool call - no result yet
            return (
                f'<details type="tool_calls" done="{done_str}" id="{html.escape(tool_call_id)}" name="{html.escape(tool_name)}" '
                f'arguments="{escaped_args}">\n'
                f"<summary>{summary}</summary>\n"
                f"</details>\n"
            )

    def _format_code_execution_block(
        self,
        code: str,
        language: str = "python",
        done: bool = False,
        duration: float = None,
        stdout: str = "",
        stderr: str = "",
        return_code: int = None,
        download_links: list = None,
        tool_calls_info: list = None,
    ) -> str:
        """Format code execution as <details type="code_interpreter"> matching OpenWebUI native format.

        Uses the same HTML structure as OpenWebUI's built-in code_interpreter,
        giving us spinner, Analyzing.../Analyzed transitions, and output display for free.
        """
        if self._is_block_hidden("code_execution"):
            # Reached directly by the code-execution handlers rather than through
            # the server-tool formatters, so it needs its own guard. Covers both
            # SLIM_OUTPUT (sub-agent runs) and an explicit HIDE_BLOCKS opt-out —
            # without this, hiding "code_execution" silently did nothing.
            return ""

        done_str = "true" if done else "false"
        summary = "Analyzed" if done else "Analyzing…"

        # Build display content (code block inside details body)
        display = f"```{language}\n{code}\n```" if code else ""

        # Build output JSON for the output attribute
        # CodeBlock.svelte expects {stdout, stderr, result} keys
        output_data = {}
        if stdout:
            output_data["stdout"] = stdout
        if stderr:
            output_data["stderr"] = stderr
        # Build a result summary for tool calls and other info
        result_parts = []
        if return_code is not None and return_code != 0:
            result_parts.append(f"Exit code: {return_code}")
        if tool_calls_info:
            for tc in tool_calls_info:
                name = tc.get("name", "?")
                res = tc.get("result", "")[:200]
                error = " ❌" if tc.get("is_error") else ""
                result_parts.append(f"🔧 {name}: {res}{error}")
        if download_links:
            result_parts.append("Files: " + ", ".join(download_links))
        if result_parts:
            output_data["result"] = "\n".join(result_parts)

        # Build attributes
        attrs = f'type="code_interpreter" done="{done_str}"'
        if duration is not None and done:
            attrs += f' duration="{duration:.1f}"'
        if output_data:
            output_json = json.dumps(output_data, ensure_ascii=False)
            attrs += f' output="{html.escape(output_json)}"'

        return f"<details {attrs}>\n<summary>{summary}</summary>\n{display}\n</details>\n"

    @staticmethod
    def _try_parse_partial_json(buffer: str):
        """Try to parse partial JSON by attempting various closing strategies.

        During input_json_delta streaming, the input JSON arrives incrementally.
        This attempts to close the partial JSON to extract a parseable value
        for live UI updates. Returns parsed dict/list/value on success, None on failure.
        """
        if not buffer or not buffer.strip():
            return None
        # Try as-is first (might already be complete)
        for suffix in ("", "}", '"}', '"}}', "]}"):
            try:
                return json.loads(buffer + suffix)
            except (json.JSONDecodeError, ValueError):
                continue
        return None

    # One AsyncAnthropic per distinct connection config, shared process-wide.
    # Keys are (sha256(api_key), base_url, sorted headers, timeout): the key
    # itself never appears, so a dump of this dict cannot leak a credential.
    # The lookup is sync and this process runs one event loop, so a plain dict
    # is enough; the client is never closed per request because it outlives it.
    _anthropic_clients: Dict[tuple, Any] = {}

    @classmethod
    def _parse_api_capabilities(cls, model) -> dict:
        """Parse capabilities from an Anthropic API ModelInfo object into our internal format."""
        caps = getattr(model, "capabilities", None)
        _sup = lambda obj, attr="supported": getattr(obj, attr, False) if obj else False

        thinking = getattr(caps, "thinking", None) if caps else None
        thinking_types = getattr(thinking, "types", None) if thinking else None
        effort = getattr(caps, "effort", None) if caps else None
        ctx_mgmt = getattr(caps, "context_management", None) if caps else None
        server_tools = getattr(caps, "server_tools", None) if caps else None

        max_tokens = getattr(model, "max_tokens", 0) or 0
        max_input = getattr(model, "max_input_tokens", 0) or 0

        info = {
            "max_tokens": max_tokens if max_tokens > 0 else 4096,
            "context_length": max_input if max_input > 0 else 200000,
            "supports_thinking": _sup(thinking),
            "supports_adaptive_thinking": _sup(getattr(thinking_types, "adaptive", None)) if thinking_types else False,
            "supports_effort": _sup(effort),
            "supports_effort_max": _sup(getattr(effort, "max", None)) if effort else False,
            "supports_effort_xhigh": _sup(getattr(effort, "xhigh", None)) if effort else False,
            "supports_vision": _sup(getattr(caps, "image_input", None)) if caps else True,
            "supports_programmatic_calling": _sup(getattr(caps, "code_execution", None)) if caps else False,
            "supports_compaction": _sup(getattr(ctx_mgmt, "compact_20260112", None)) if ctx_mgmt else False,
            "supports_structured_outputs": _sup(getattr(caps, "structured_outputs", None)) if caps else False,
            # Server tools default to available: endpoints that predate the
            # field (proxies, older API versions) keep sending the tools.
            "supports_web_search_tool": _sup(getattr(server_tools, "web_search", None)) if server_tools else True,
            "supports_code_execution_tool": _sup(getattr(server_tools, "code_execution", None)) if server_tools else True,
            # All Claude 4+ models support memory
            "supports_memory": True,
            # Defaults for fields not in API — overridden by MODEL_CAPABILITY_OVERRIDES
            "supports_dynamic_filtering": False,
            "supports_fast_mode": False,
            "thinking_on_by_default": False,
            # tool_choice "tool"/"any"; pinned False by identity where the API 400s
            "supports_forced_tool_choice": True,
            # server-side refusal fallback; pinned False by identity (Haiku 5.5)
            "supports_refusal_fallback": True,
        }
        # How a thinking-on-by-default model turns thinking off: "disabled"
        # where the API accepts it, else "between_tools" (no up-front
        # thinking). Only read when thinking_on_by_default is pinned below.
        if (
            thinking_types
            and _sup(getattr(thinking_types, "between_tools", None))
            and not _sup(getattr(thinking_types, "disabled", None))
        ):
            info["thinking_off_type"] = "between_tools"

        # Apply model-specific overrides for fields not available from API
        model_id = model.id if hasattr(model, "id") else ""
        overrides = cls.MODEL_CAPABILITY_OVERRIDES.get(model_id, {})
        info.update(overrides)

        return info

    @staticmethod
    def _normalize_model_name(model_name: str) -> str:
        """
        Strip a trailing -YYYYMMDD date suffix from a model id.

        Endpoints that don't serve dated aliases (Azure/custom proxies) may hand
        us a dated id like "claude-opus-4-6-20251022". This is the single source
        of truth for that normalization; both capability lookups and any literal
        model-id comparisons must go through it so dated and undated ids behave
        identically.
        """
        return re.sub(r"-\d{8}$", "", model_name)

    @classmethod
    def get_model_info(cls, model_name: str) -> dict:
        """
        Get model capabilities by name. Reads from API cache first,
        falls back to safe defaults for unknown models.
        """
        if model_name in cls._api_capabilities_cache:
            return cls._api_capabilities_cache[model_name]

        # Endpoints that don't serve dated aliases (Azure/custom proxies) may hand
        # us a dated id like "claude-opus-4-6-20251022". Strip the -YYYYMMDD suffix
        # and retry both the API cache and the capability overrides with the base id.
        normalized = cls._normalize_model_name(model_name)
        if normalized != model_name and normalized in cls._api_capabilities_cache:
            return cls._api_capabilities_cache[normalized]

        # Return conservative defaults for unknown models, then apply identity
        # overrides for beta features whose API capability metadata can lag.
        info = {
            # 64000 rather than a timid 4096: every current Claude sustains at
            # least that much output (Haiku 4.5 and Opus 4.5 are the floor), and
            # proxies that rename models — litellm/Bedrock ids like
            # "us.anthropic.claude-sonnet-5-v1:0" — miss the table above and land
            # here. A too-small ceiling truncates answers with stop_reason
            # "max_tokens", which reads like a context problem and is not one.
            "max_tokens": cls.MODEL_MAX_TOKENS_FALLBACK.get(model_name)
            or cls.MODEL_MAX_TOKENS_FALLBACK.get(normalized, 64000),
            "context_length": cls.MODEL_CONTEXT_LENGTH_FALLBACK.get(model_name)
            or cls.MODEL_CONTEXT_LENGTH_FALLBACK.get(normalized, 200000),
            "supports_thinking": True,
            "supports_memory": False,
            "supports_vision": True,
            "supports_effort": False,
            "supports_programmatic_calling": False,
            "supports_compaction": False,
            "supports_structured_outputs": False,
            "supports_dynamic_filtering": False,
            "supports_adaptive_thinking": False,
            "supports_effort_max": False,
            "supports_effort_xhigh": False,
            "supports_fast_mode": False,
            "thinking_on_by_default": False,
            "supports_forced_tool_choice": True,
            "supports_refusal_fallback": True,
        }
        overrides = cls.MODEL_CAPABILITY_OVERRIDES.get(model_name)
        if overrides is None:
            overrides = cls.MODEL_CAPABILITY_OVERRIDES.get(normalized, {})
        info.update(overrides)
        return info

    def _model_pricing(self) -> "ModelPricing":
        """Rate card for this pipe, with the admin's MODEL_PRICING_OVERRIDES applied."""
        return ModelPricing(getattr(self.valves, "MODEL_PRICING_OVERRIDES", "") or "")

    def _model_cache_signature(self) -> str:
        """Fingerprint of the settings the model list depends on.

        The API key is hashed rather than stored so the signature can be logged
        safely. Any change here means the cached list came from a different
        endpoint or allow-list and must not be reused.

        Uses the stored (possibly encrypted) key rather than decrypting it: the
        stored value is stable between saves, and a spurious change would only
        cost one extra model fetch -- decrypting here could raise on a rotated
        WEBUI_SECRET_KEY and take the model list down with it.
        """
        parts = [
            (self.valves.ANTHROPIC_API_KEY or "").strip(),
            (self.valves.ANTHROPIC_BASE_URL or "").strip(),
            (getattr(self.valves, "ANTHROPIC_WORKSPACE_ID", "") or "").strip(),
            (getattr(self.valves, "ENABLED_MODELS", "") or "").strip(),
        ]
        return hashlib.sha1("\x1f".join(parts).encode("utf-8")).hexdigest()

    async def get_anthropic_models(self) -> List[dict]:
        """
        Fetches the current list of Anthropic models using the official Anthropic Python SDK.
        Parses capabilities from the API response and caches them.
        Returns OpenWebUI model dicts.
        """
        # Explicit allow-list bypass: endpoints without a /v1/models route (Azure,
        # some proxies) can't be auto-discovered. When ENABLED_MODELS is set, build
        # entries directly from the listed ids plus their capability overrides.
        enabled_raw = getattr(self.valves, "ENABLED_MODELS", "") or ""
        if enabled_raw.strip():
            enabled_list = [m.strip() for m in enabled_raw.split(",") if m.strip()]
            return [
                self._build_openwebui_model_entry(name, self.get_model_info(name))
                for name in enabled_list
            ]

        # Return cached result if still fresh AND fetched with the same
        # connection settings. A TTL of 0 disables caching entirely.
        cache_sig = self._model_cache_signature()
        ttl = int(getattr(self.valves, "MODEL_CACHE_TTL_MINUTES", 1440)) * 60
        cache_valid = (
            self._api_capabilities_cache
            and cache_sig == self._api_capabilities_cache_sig
            and ttl > 0
            and time.time() - self._api_capabilities_cache_ts < ttl
        )
        if cache_valid:
            models = []
            for name, info in self._api_capabilities_cache.items():
                models.append(self._build_openwebui_model_entry(
                        name, info, info.get("_display_name", "")
                    ))
            return models

        from anthropic import AsyncAnthropic

        models = []
        new_cache: Dict[str, dict] = {}
        try:
            api_key = self.valves.ANTHROPIC_API_KEY
            client = self._build_anthropic_client(api_key)
            async for m in client.models.list():
                name = m.id
                display_name = getattr(m, "display_name", name)

                # Parse capabilities directly from API response
                info = self._parse_api_capabilities(m)
                info["_display_name"] = display_name
                new_cache[name] = info

                entry = self._build_openwebui_model_entry(name, info, display_name)
                models.append(entry)

            # Endpoint served no models (some proxies answer 200 with an empty
            # list) — fall back to the static override-derived list.
            if not models:
                logger.warning("Model listing returned no models; using static fallback")
                return self._static_fallback_models()

            # Update class-level cache
            Pipe._api_capabilities_cache = new_cache
            Pipe._api_capabilities_cache_ts = time.time()
            Pipe._api_capabilities_cache_sig = cache_sig
            logger.info(f"Cached capabilities for {len(new_cache)} models from API")
            return models
        except Exception as e:
            logging.warning(
                f"Could not fetch models from SDK/API: {e}"
            )
            # If we have stale cache from the same endpoint, use it. A cache from
            # different connection settings would advertise the wrong endpoint's
            # models, which is worse than showing none.
            if (
                self._api_capabilities_cache
                and self._api_capabilities_cache_sig == cache_sig
            ):
                logging.info("Using stale capability cache as fallback")
                for name, info in self._api_capabilities_cache.items():
                    models.append(self._build_openwebui_model_entry(
                        name, info, info.get("_display_name", "")
                    ))
                return models
            # No cache available (e.g. fresh restart + rejected key): keep the
            # known models visible so chats reach the pipe and show the Tito
            # error text + Discord alert instead of an empty model list.
            logging.warning("No capability cache; using static fallback model list")
            return self._static_fallback_models()

    @staticmethod
    def _build_openwebui_model_entry(
        name: str, info: dict, display_name: str = ""
    ) -> dict:
        """Build an OpenWebUI model dict from a model name and its capability info."""
        return {
            "id": f"anthropic/{name}",
            "name": display_name or name,
            "context_length": info["context_length"],
            "supports_vision": info["supports_vision"],
            "supports_thinking": info["supports_thinking"],
            "is_hybrid_model": info["supports_thinking"],
            "max_output_tokens": info["max_tokens"],
            "info": {
                "meta": {
                    "capabilities": {
                        "status_updates": True
                    }
                }
            },
        }

    def _build_anthropic_client(
        self,
        api_key: str,
        default_headers: Optional[dict] = None,
        timeout: Optional[float] = None,
    ):
        """Central Anthropic async client factory.

        All client creation routes through here so ANTHROPIC_BASE_URL and the
        ANTHROPIC_WORKSPACE_ID header (required by the AWS 'Claude on AWS'
        aws-external-anthropic endpoints) stay consistent across every request
        path (model listing, tasks, file downloads, main pipe loop).

        Resolves ``AsyncAnthropic`` from module scope on purpose: a function-local
        ``from anthropic import AsyncAnthropic`` shadows the module global and makes
        the class unpatchable, which silently sends every mocked test to the live API.
        """
        # Single decryption point: every request path (model listing, tasks,
        # file downloads, the main loop) builds its client here, and the key may
        # arrive either from a valve or via the x-api-key header built in
        # create_request_payload. Plaintext keys pass through untouched.
        api_key = decrypt_valve_secret(api_key)
        base_url = self.valves.ANTHROPIC_BASE_URL.strip() or None
        # SDK 2.x sends api_key as "Authorization: Bearer" only. Proxies and
        # gateways behind a custom ANTHROPIC_BASE_URL often still read
        # "x-api-key", so those endpoints get the key in both headers (the Claude
        # API accepts the pair, verified 2026-10-23). A caller's own x-api-key
        # entry may still be encrypted, hence dropped in favour of api_key.
        headers = {
            k: v
            for k, v in (default_headers or {}).items()
            if k.lower() != "x-api-key"
        }
        if base_url and base_url.rstrip("/") != self._DEFAULT_API_BASE:
            headers["x-api-key"] = api_key
        ws_id = (getattr(self.valves, "ANTHROPIC_WORKSPACE_ID", "") or "").strip()
        if ws_id:
            headers.setdefault("anthropic-workspace-id", ws_id)

        # Cache key: hashed key, endpoint, headers and timeout. The literal
        # api_key is never a dict key -- it is also filtered out of `headers`
        # above and re-added below only for custom endpoints, so header values
        # are safe to compare here.
        cache_key = (
            hashlib.sha256(api_key.encode("utf-8")).hexdigest(),
            base_url or "",
            tuple(
                sorted(
                    (k, v)
                    for k, v in headers.items()
                    if k.lower() != "x-api-key"
                )
            ),
            timeout,
        )
        cached = self._anthropic_clients.get(cache_key)
        if cached is not None:
            return cached

        kwargs: Dict[str, Any] = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        if headers:
            kwargs["default_headers"] = headers
        if timeout is not None:
            kwargs["timeout"] = timeout
        client = AsyncAnthropic(**kwargs)
        self._anthropic_clients[cache_key] = client
        return client

    def _static_fallback_models(self) -> List[dict]:
        """Model list used when live discovery fails or returns nothing.

        Derives entries from MODEL_CAPABILITY_OVERRIDES so custom/proxy endpoints
        without a /v1/models route still surface the known Claude models.
        """
        return [
            self._build_openwebui_model_entry(name, self.get_model_info(name))
            for name in self.MODEL_CAPABILITY_OVERRIDES
        ]

    async def pipes(self) -> List[dict]:
        """OpenWebUI entry point returning the list of available Anthropic models."""
        return await self.get_anthropic_models()

    # OpenWebUI's background memory review arrives as a task whose name is not in
    # the TASKS enum — functions.py forwards metadata.task verbatim.
    MEMORY_REVIEW_TASK = "memory_review"

    # Upper bound on max_tokens for the non-streaming task request.
    #
    # The SDK refuses a non-streaming call outright -- before any network I/O --
    # when max_tokens implies a response that could take over 10 minutes:
    # `3600 * max_tokens / 128000 > 600`, i.e. anything above ~21.3k. It also
    # keeps a stricter per-model table (8192 for the Opus 4 generation).
    # Handing it the model's full output limit therefore raised ValueError for
    # every current model -- 64k on Haiku 4.5, 128k on the rest -- and the
    # blanket except returned "", so EVERY task silently produced nothing.
    #
    # 8192 clears both thresholds and is still far more than a title, a tag
    # list or a memory-operations array will ever need.
    TASK_MAX_TOKENS_CAP = 8192

    # Response schemas for the task requests whose prompt asks for raw JSON.
    #
    # OpenWebUI parses these answers with json.loads and drops the whole task
    # when it fails, so every one of its prompts spends several lines begging
    # for "no markdown fences, no preamble". Structured outputs make that a
    # guarantee instead of a plea: the model cannot emit anything but a
    # conforming object.
    #
    # Keys are the task names OpenWebUI passes in metadata.task. Deliberately
    # absent: emoji_generation and moa_response_generation (their prompts ask
    # for prose, not JSON) and function_calling (the pipe uses native tools).
    #
    # `additionalProperties: false` everywhere -- OpenWebUI reads exactly one
    # key out of each of these and extra keys are pure token cost.
    TASK_RESPONSE_SCHEMAS = {
        "title_generation": {
            "type": "object",
            "properties": {"title": {"type": "string"}},
            "required": ["title"],
            "additionalProperties": False,
        },
        "tags_generation": {
            "type": "object",
            "properties": {"tags": {"type": "array", "items": {"type": "string"}}},
            "required": ["tags"],
            "additionalProperties": False,
        },
        "follow_up_generation": {
            "type": "object",
            "properties": {"follow_ups": {"type": "array", "items": {"type": "string"}}},
            "required": ["follow_ups"],
            "additionalProperties": False,
        },
        "query_generation": {
            "type": "object",
            "properties": {"queries": {"type": "array", "items": {"type": "string"}}},
            "required": ["queries"],
            "additionalProperties": False,
        },
        "image_prompt_generation": {
            "type": "object",
            "properties": {"prompt": {"type": "string"}},
            "required": ["prompt"],
            "additionalProperties": False,
        },
        "autocomplete_generation": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
            "additionalProperties": False,
        },
        MEMORY_REVIEW_TASK: {
            "type": "object",
            "properties": {
                "operations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "enum": ["add", "replace", "move", "remove"],
                            },
                            "id": {"type": "string"},
                            "type": {"type": "string", "enum": ["user", "context"]},
                            "path": {"type": "string"},
                            "content": {"type": "string"},
                        },
                        # One flat object rather than a per-action union: the
                        # required field set differs per action, and structured
                        # outputs does not accept anyOf/oneOf. OpenWebUI
                        # validates the per-action requirements itself
                        # (validate_memory_operations), so pinning the action
                        # vocabulary and the field names is the useful part --
                        # it is what stops the model from inventing the
                        # "score"/"importance"/"stability" keys the prompt
                        # explicitly warns against.
                        "required": ["action"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["operations"],
            "additionalProperties": False,
        },
    }

    async def _run_task_model_request(
        self,
        body: dict[str, Any],
        task: Optional[str] = None,
    ) -> str:
        """
        Handle task model requests (title generation, tags, follow-ups etc.) by making a
        non-streaming request to Anthropic API and returning only the text response.

        Task models should return plain text without any JSON formatting or status updates
        mixed into the response.
        """
        try:
            # Extract model and messages from body
            actual_model_name = self._resolve_task_model(body, task)
            messages = body.get("messages", [])
            model_info = self.get_model_info(actual_model_name)

            # Build simple payload for task request (non-streaming)
            task_payload = {
                "model": actual_model_name,
                # The model's real output limit, but capped: a non-streaming
                # request may not ask for more than TASK_MAX_TOKENS_CAP.
                "max_tokens": min(
                    body.get("max_tokens") or model_info.get("max_tokens", 4096),
                    self.TASK_MAX_TOKENS_CAP,
                ),
                "messages": self._process_messages_for_task(messages),
                "stream": False,
            }

            # Pin the response shape for the JSON-answering tasks, so a stray
            # markdown fence or a polite preamble can no longer cost OpenWebUI
            # the entire task.
            response_schema = (
                self.TASK_RESPONSE_SCHEMAS.get(task) if isinstance(task, str) else None
            )
            if response_schema and model_info.get("supports_structured_outputs"):
                task_payload["output_config"] = {
                    "format": {"type": "json_schema", "schema": response_schema}
                }
                logger.debug(f"Structured output enabled for task {task}")

            # Some task callers rely on their system prompt: OpenWebUI's memory
            # background review (metadata.task == "memory_review") instructs the
            # model to answer with valid JSON only, and drops the whole turn when
            # the answer is prose. Forward it instead of silently discarding it.
            task_system = self._extract_task_system(messages)
            if task_system:
                task_payload["system"] = task_system

            if logger.isEnabledFor(logging.DEBUG):
                try:
                    logger.debug(
                        "[PAYLOAD] task %s",
                        json.dumps(
                            self._strip_payload(task_payload),
                            ensure_ascii=False,
                            separators=(",", ":"),
                            default=str,
                        ),
                    )
                except Exception as _pl_err:
                    logger.debug(f"[PAYLOAD] task strip/log failed: {_pl_err}")

            # Make synchronous request to Anthropic API
            # For task requests, we don't have __user__ context, so use default key
            api_key = self.valves.ANTHROPIC_API_KEY
            client = self._build_anthropic_client(api_key)

            try:
                response = await client.messages.create(**task_payload)
            except Exception as struct_err:
                # Self-healing fallback. `supports_structured_outputs` can be
                # wrong in the optimistic direction on a proxy endpoint that
                # serves an Anthropic model id without implementing
                # output_config. Losing the schema costs a markdown fence;
                # losing the request costs the whole task, so retry plain
                # rather than let the outer handler swallow it.
                if "output_config" not in task_payload:
                    raise
                logger.warning(
                    f"Task {task} rejected with structured outputs, retrying "
                    f"without: {struct_err}"
                )
                task_payload.pop("output_config", None)
                response = await client.messages.create(**task_payload)

            # Extract text from response
            text_parts = []
            for content_block in response.content:
                if content_block.type == "text":
                    text_parts.append(content_block.text)

            # Join without adding line breaks - preserve original formatting
            result = "".join(text_parts).strip()

            logger.debug(f"Task response: {len(result)}c")

            return result

        except Exception as e:
            # Warning, not debug: returning "" makes OpenWebUI drop the task
            # silently, so at debug level a total task outage left no trace at
            # default log settings. That is how the max_tokens ValueError above
            # went unnoticed.
            logger.warning(f"Task model error ({task}): {e}")
            return ""

    def _process_messages_for_task(self, messages: List[dict]) -> List[dict]:
        """
        Process messages for task requests - convert to simple Anthropic format.
        Task requests don't need complex content processing, but they do need the
        UI artefacts stripped (see _sanitize_task_text).
        """
        processed = []
        for msg in messages:
            role = msg.get("role")
            if role == "system":
                continue  # Hoisted into the payload's top-level `system` field

            content = msg.get("content", "")
            if isinstance(content, str):
                text = content
            elif isinstance(content, list):
                # Extract text from content blocks
                text = " ".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                )
            else:
                continue

            text = self._sanitize_task_text(text)
            # A message whose entire content was a collapsible sanitises to "".
            # The API rejects empty text blocks, so drop it rather than send it.
            if not text:
                continue

            # Dropping a message can leave two same-role messages adjacent, which
            # the API rejects. Merge instead of emitting an invalid sequence.
            if processed and processed[-1]["role"] == role:
                processed[-1]["content"] = f"{processed[-1]['content']}\n\n{text}"
            else:
                processed.append({"role": role, "content": text})

        return processed

    def _resolve_task_model(self, body: dict, task: Optional[str]) -> str:
        """Pick the model for a task request, honouring MEMORY_REVIEW_MODEL.

        OpenWebUI runs the background memory review on whatever model the chat
        uses, so an Opus conversation pays Opus rates to maintain its own memory
        bookkeeping. Every other task keeps the requested model.
        """
        requested = body["model"].split("/")[-1]
        if task != self.MEMORY_REVIEW_TASK:
            return requested

        override = getattr(self.valves, "MEMORY_REVIEW_MODEL", "same as chat model")
        if not override or override == "same as chat model":
            return requested

        logger.debug(f"Memory review routed to {override} instead of {requested}")
        return override

    @classmethod
    def _sanitize_task_text(cls, text: str) -> str:
        """Reduce persisted chat content to the prose a task model actually needs.

        OpenWebUI hands task requests the stored message content, which carries
        every collapsible this pipe ever wrote — tool calls, reasoning, cache
        diagnostics, code interpreter output — plus the invisible carriers and
        inline metadata markers used for replay. None of it round-trips: task
        requests are one-shot. Stripping it cuts the bill and stops the task model
        from reasoning about its own UI artefacts. It matters most for the memory
        review, which truncates each message to 1600 characters and would
        otherwise spend that budget on a token-usage dump.
        """
        if not text or ("<" not in text and "[" not in text):
            return text

        cleaned = PATTERN_ANY_DETAILS.sub("\n", text)
        cleaned = PATTERN_HIDDEN_BLOCK.sub("", cleaned)
        cleaned = PATTERN_INLINE_METADATA_MARKER.sub(" ", cleaned)
        cleaned = PATTERN_TRAILING_SPACES.sub("", cleaned)
        return PATTERN_EXCESS_BLANK_LINES.sub("\n\n", cleaned).strip()

    @classmethod
    def _extract_task_system(cls, messages: List[dict]) -> str:
        """Collect the system messages of a task request into a single string.

        Returned as plain text rather than a block list: task requests are
        one-shot and never cached, so there is nothing to attach cache_control to.
        """
        parts = []
        for msg in messages:
            if msg.get("role") != "system":
                continue
            content = msg.get("content", "")
            if isinstance(content, str):
                text = content
            elif isinstance(content, list):
                text = " ".join(
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                )
            else:
                continue
            if text.strip():
                parts.append(text.strip())

        return "\n\n".join(parts)

    def _handle_message_start_usage(
        self,
        event: Any,
        *,
        include_usage: bool,
        total_usage: Optional[dict[str, int]],
        stream_output_tokens: int,
    ) -> int:
        """Handle message_start usage accounting and return updated stream output tokens."""

        message = getattr(event, "message", None)
        if not message:
            return stream_output_tokens

        request_id = getattr(message, "id", None)
        logger.debug(f" Message started with ID: {request_id}")

        # thinking-binding-controls beta: replayed thinking blocks the API
        # dropped. prefix_binding_mismatch means our request prefix changed
        # since the block was produced (the model answers without that
        # reasoning and the cache restarts at the edit) - worth a warning.
        transformations = getattr(message, "input_transformations", None) or []
        if transformations:
            reasons: dict[str, int] = {}
            for entry in transformations:
                reason = getattr(entry, "reason", None)
                if reason is None and isinstance(entry, dict):
                    reason = entry.get("reason")
                reasons[str(reason)] = reasons.get(str(reason), 0) + 1
            level = logging.WARNING if "prefix_binding_mismatch" in reasons else logging.INFO
            logger.log(level, f"API dropped {len(transformations)} replayed thinking block(s): {reasons}")

        if not include_usage or total_usage is None:
            return stream_output_tokens

        usage = getattr(message, "usage", {})
        if not usage:
            return stream_output_tokens

        input_tokens = getattr(usage, "input_tokens", 0)
        current_output_tokens = getattr(usage, "output_tokens", 0)

        total_usage["input_tokens"] += input_tokens
        diff = current_output_tokens - stream_output_tokens
        total_usage["output_tokens"] += diff
        stream_output_tokens = current_output_tokens

        if self.valves.CACHE_CONTROL != "cache disabled":
            cache_creation_input_tokens = getattr(usage, "cache_creation_input_tokens", 0) or 0
            cache_read_input_tokens = getattr(usage, "cache_read_input_tokens", 0) or 0
            # Accumulated, because every call is billed for its own cache traffic:
            # a write costs 1.25x (5m) or 2x (1h) and a read 0.1x, each time it
            # happens. Reporting only the last call's numbers hid the writes
            # entirely on any multi-call turn -- exactly the turns that cost the
            # most. Multi-call happens on client tool loops, `pause_turn`
            # continuations (server tools such as web_search) and retries.
            total_usage["cache_creation_input_tokens"] += cache_creation_input_tokens
            total_usage["cache_read_input_tokens"] += cache_read_input_tokens
            # 5m and 1h writes are billed at 1.25x and 2x respectively, so the
            # cost estimate needs the split. The API reports it in
            # `cache_creation`; without it, attribute the whole write to the
            # configured TTL (loses precision only when the tools/system TTL
            # differs from the messages TTL).
            breakdown = getattr(usage, "cache_creation", None)
            write_5m = getattr(breakdown, "ephemeral_5m_input_tokens", None) if breakdown else None
            write_1h = getattr(breakdown, "ephemeral_1h_input_tokens", None) if breakdown else None
            if write_5m is None and write_1h is None:
                if self.valves.CACHE_TTL == "1 hour":
                    write_1h = cache_creation_input_tokens
                else:
                    write_5m = cache_creation_input_tokens
            total_usage["_cache_write_5m"] = total_usage.get("_cache_write_5m", 0) + (write_5m or 0)
            total_usage["_cache_write_1h"] = total_usage.get("_cache_write_1h", 0) + (write_1h or 0)
            logger.debug(
                f" Usage stats: input={input_tokens}, output={current_output_tokens}, "
                f"cache_creation={cache_creation_input_tokens}, cache_read={cache_read_input_tokens}"
            )
        else:
            cache_creation_input_tokens = 0
            cache_read_input_tokens = 0
            write_5m = write_1h = 0
            logger.debug(f" Usage stats: input={input_tokens}, output={current_output_tokens}")

        total_usage["_calls"] = total_usage.get("_calls", 0) + 1
        ModelPricing.record_call(
            total_usage,
            input_tokens=input_tokens or 0,
            output_tokens=current_output_tokens or 0,
            cache_write_5m=write_5m or 0,
            cache_write_1h=write_1h or 0,
            cache_read=cache_read_input_tokens,
        )
        ModelPricing.record_billing_modifiers(usage, total_usage)

        # Two different questions, deliberately kept apart:
        #
        # "What did this turn cost?" -> cumulative. Every call is billed
        #   separately, so the usage dict sums input, output and cache traffic.
        # "How full is the context window?" -> point in time. Never a sum: call
        #   N's input already CONTAINS calls 1..N-1's outputs, so adding the
        #   running output total on top counts every intermediate answer twice
        #   and the error grows with each tool iteration.
        #
        # `_ctx_*` are private (stripped before the usage dict is handed to
        # OpenWebUI) and describe the last call only.
        total_usage["_ctx_input"] = (
            input_tokens + cache_creation_input_tokens + cache_read_input_tokens
        )
        total_usage["_ctx_output"] = current_output_tokens
        # OpenWebUI's contract (utils/response.py normalize_usage):
        # total_tokens == input_tokens + output_tokens, with cache traffic kept
        # in its own two fields. Adding the cache counters here double-counted
        # them against every other provider on the analytics page.
        total_usage["total_tokens"] = (
            total_usage.get("input_tokens", 0) + total_usage.get("output_tokens", 0)
        )
        logger.debug(f" Accumulated usage: {total_usage}")

        return stream_output_tokens

    @staticmethod
    def _public_usage(total_usage: dict[str, int]) -> dict[str, int]:
        """Project the internal usage tally onto OpenWebUI's usage schema.

        OpenWebUI reads token counts through two different field pairs, and it
        asks a different question with each. Filling both lets one usage dict
        answer both correctly instead of forcing a compromise:

        `input_tokens`/`output_tokens`/`total_tokens` -- cumulative over the
            whole turn, input counted UNCACHED-ONLY. This is OpenWebUI's own
            convention (`utils/anthropic.py` derives `input_tokens` as
            `prompt_tokens - cache_creation - cache_read`) and matches how the
            Anthropic API reports `input_tokens` natively. Cost and the
            analytics page read these, and cache traffic stays in its own two
            fields so nothing is counted twice.
        `prompt_tokens`/`completion_tokens` -- the LAST call only, with input
            counted in FULL (uncached + cache writes + cache reads). This is
            the real occupancy of the context window, which is what the
            auto-compaction reader needs. Cumulative sums would understate it
            badly under caching (most input arrives as cache reads), so
            compaction would fire far too late or never.

        `cache_n` is deliberately NOT set: the compaction reader adds it on top
        of `prompt_tokens`, which already includes the cached tokens here.
        """

        public = {k: v for k, v in total_usage.items() if not k.startswith("_")}
        public["prompt_tokens"] = total_usage.get("_ctx_input", 0)
        public["completion_tokens"] = total_usage.get("_ctx_output", 0)
        return public

    async def _handle_stream_exception(
        self,
        exc: Exception,
        *,
        retry_attempts: int,
        request_ctx: PipeRequestContext,
    ) -> tuple[bool, int, str]:
        """Central stream exception policy.

        Returns: (should_retry, updated_retry_attempts, response_suffix)
        """

        max_retries = self.valves.MAX_RETRIES
        status = StatusEmitter(request_ctx.emit_event)

        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        tito_active = bool(_tito_cv is not None and _tito_cv.get())

        def _final_suffix(default: str) -> str:
            """P5: for Tito the final error line is the fixed Vietnamese text."""
            if not tito_active:
                return default
            self._tito_discord_alert(
                f"[{self._tito_error_code(exc)}] {self._tito_label()}: "
                f"Anthropic API error: {self._tito_safe_err(exc)}"
            )
            return self._tito_error_text(exc)

        non_retry_map: dict[type[Exception], str] = {
            RateLimitError: f"\n\n⚠️ Rate limit exceeded - maximum retries ({max_retries}) reached. Please try again later.",
            AuthenticationError: f"\n\nError: API key issues. Reason: {getattr(exc, 'message', str(exc))}",
            PermissionDeniedError: f"\n\nError: Permission denied. Reason: {getattr(exc, 'message', str(exc))}",
            NotFoundError: f"\n\nError: Resource not found. Reason: {getattr(exc, 'message', str(exc))}",
            BadRequestError: f"\n\nError: Invalid request format. Reason: {getattr(exc, 'message', str(exc))}",
            UnprocessableEntityError: f"\n\nError: Unprocessable entity. Reason: {getattr(exc, 'message', str(exc))}",
        }

        for error_type, suffix in non_retry_map.items():
            if isinstance(exc, error_type):
                await self.handle_errors(exc, request_ctx.event_emitter)
                return (False, retry_attempts, _final_suffix(suffix))

        retryable_with_status: list[tuple[type[Exception], str, str]] = [
            (OverloadedError, "⏳ API overloaded, retrying...", "🔧 API overloaded"),
            (InternalServerError, "⏳ Server error, retrying...", "🔧 Server error"),
            (APIConnectionError, "🌐 Connection error, retrying...", "🌐 Network connection failed"),
        ]

        for error_type, status_label, fail_label in retryable_with_status:
            if isinstance(exc, error_type):
                retry_attempts += 1
                if retry_attempts <= max_retries:
                    await status.activity(f"{status_label} ({retry_attempts}/{max_retries})")
                    return (True, retry_attempts, "")

                await self.handle_errors(exc, request_ctx.event_emitter)
                if isinstance(exc, APIConnectionError):
                    return (
                        False,
                        retry_attempts,
                        _final_suffix(
                            f"\n\n{fail_label} after {max_retries} attempts. Please check your connection."
                        ),
                    )
                return (
                    False,
                    retry_attempts,
                    _final_suffix(
                        f"\n\n{fail_label} - maximum retries ({max_retries}) reached. Please try again later."
                    ),
                )

        if isinstance(exc, APIStatusError):
            error_body = getattr(exc, "body", None) or {}
            error_info = error_body.get("error", {}) if isinstance(error_body, dict) else {}
            is_overloaded = error_info.get("type") == "overloaded_error"

            if is_overloaded and retry_attempts < max_retries:
                retry_attempts += 1
                await status.activity(
                    f"⏳ API overloaded (streaming), retrying... ({retry_attempts}/{max_retries})"
                )
                return (True, retry_attempts, "")

            await self.handle_errors(exc, request_ctx.event_emitter)
            if is_overloaded:
                return (
                    False,
                    retry_attempts,
                    _final_suffix(
                        f"\n\n🔧 API overloaded (streaming) - maximum retries ({max_retries}) reached. Please try again later."
                    ),
                )
            return (
                False,
                retry_attempts,
                _final_suffix(
                    f"\n\nError: Anthropic API error. Reason: {getattr(exc, 'message', str(exc))}"
                ),
            )

        await self.handle_errors(exc, request_ctx.event_emitter)
        return (
            False,
            retry_attempts,
            _final_suffix(f"\n\nError: {type(exc).__name__} occurred. Reason: {exc}"),
        )

    async def _apply_sdk_stop_reason_fallback(
        self,
        *,
        sdk_final_message: Any,
        conversation_ended: bool,
        has_pending_tool_calls: bool,
        tool_calls: list[dict[str, Any]],
        tool_loop_iteration: int,
        payload_for_stream: dict[str, Any],
        stream_event_counts: dict[str, int],
        request_ctx: PipeRequestContext,
    ) -> tuple[bool, bool, list[dict[str, Any]]]:
        """Apply fallback stop-reason logic when message_delta was missing."""

        if not sdk_final_message or conversation_ended or has_pending_tool_calls:
            return conversation_ended, has_pending_tool_calls, tool_calls

        status = StatusEmitter(request_ctx.emit_event)

        sdk_stop = getattr(sdk_final_message, "stop_reason", None)
        sdk_content = getattr(sdk_final_message, "content", [])

        if sdk_stop:
            logger.info(f"📍 Fallback stop_reason from SDK message: {sdk_stop}")
            if sdk_stop == "end_turn":
                conversation_ended = True
            elif sdk_stop == "tool_use":
                has_pending_tool_calls = True
                if not tool_calls:
                    for block in sdk_content:
                        if getattr(block, "type", None) == "tool_use":
                            logger.warning(
                                f"📍 Rebuilding tool_call from SDK: {getattr(block, 'name', '?')}"
                            )
                            tool_calls.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": getattr(block, "id", ""),
                                    "content": "Error: tool call was not processed during streaming",
                                    "is_error": True,
                                }
                            )
            elif sdk_stop == "pause_turn":
                has_pending_tool_calls = True
                await status.activity("⏳ Long-running turn paused, continuing...")
            elif sdk_stop in (
                "max_tokens",
                "refusal",
                "stop_sequence",
                "model_context_window_exceeded",
            ):
                conversation_ended = True
                if sdk_stop == "max_tokens":
                    # Same wording as the streaming path: this is the per-call
                    # output ceiling, not the context window.
                    _cap = payload_for_stream.get("max_tokens")
                    await request_ctx.emit_delta(
                        "\n\n⚠️ Response cut off: the model hit its output limit"
                        + (f" (max_tokens = {_cap:,})" if _cap else "")
                        + ". This is not the context window — raise max_tokens for this model."
                    )
                elif sdk_stop == "model_context_window_exceeded":
                    await request_ctx.emit_delta("\n\n⚠️ Context window exceeded.")
                elif sdk_stop == "refusal":
                    _stop_details = getattr(sdk_final_message, "stop_details", None)
                    _category = getattr(_stop_details, "category", None) if _stop_details else None
                    _explanation = getattr(_stop_details, "explanation", None) if _stop_details else None
                    _REFUSAL_LABELS = {
                        "cyber": "cybersecurity policy",
                        "bio": "biological safety policy",
                        "reasoning_extraction": "reasoning extraction policy",
                    }
                    _cat_label = _REFUSAL_LABELS.get(_category, "content policy") if _category else "content policy"
                    _ref_msg = f"\u26a0\ufe0f Request declined by Claude ({_cat_label})."
                    if _explanation:
                        _ref_msg += f"\n\n_{_explanation}_"
                    await request_ctx.emit_block(_ref_msg)
        elif not sdk_content:
            logger.warning(
                f"⚠️ Empty API response (no stop_reason, no content). "
                f"Container: {payload_for_stream.get('container', 'NONE')}. "
                f"Events: {stream_event_counts}. Treating as end_turn."
            )
            conversation_ended = True
            if tool_loop_iteration > 1:
                await request_ctx.emit_delta(
                    "\n\n⚠️ Code execution continuation returned empty response. "
                    "The container may have timed out."
                )
        else:
            # stop_reason is None but content exists (e.g. thinking + server_tool blocks
            # without any text). This typically happens when the API is overloaded and
            # returns a truncated stream after 200 OK. Anthropic warns:
            # "When receiving a streaming response via SSE, it's possible that an error
            # can occur after returning a 200 response."
            # We leave conversation_ended=False here so the main loop's safety-break
            # section can detect this and trigger an auto-retry.
            block_types = [getattr(b, "type", "?") for b in sdk_content]
            has_text = any(
                getattr(b, "type", None) == "text"
                and len(getattr(b, "text", "") or "") > 0
                for b in sdk_content
            )
            logger.warning(
                f"⚠️ Truncated stream: no stop_reason but content present. "
                f"Blocks: {block_types}. has_text={has_text}. "
                f"Container: {payload_for_stream.get('container', 'NONE')}. "
                f"Events: {stream_event_counts}."
            )
            # Don't set conversation_ended — let the safety-break handle retry logic

        return conversation_ended, has_pending_tool_calls, tool_calls

    async def handle_errors(
        self,
        exception,
        __event_emitter__: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ):
        """Map an exception to a user-facing message and emit error/status events."""
        # P5: for Tito every API error maps to the fixed Vietnamese line; the raw
        # error goes to Discord, never to the user (no traceback "source" event).
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        if _tito_cv is not None and _tito_cv.get():
            await self._tito_handle_error(exception, __event_emitter__)
            return

        # Determine specific error message based on exception type
        if isinstance(exception, RateLimitError):
            error_msg = "Rate limit exceeded. Please wait before making more requests."
            user_msg = "⚠️ Rate limit reached. Please try again in a moment."
        elif isinstance(exception, AuthenticationError):
            error_msg = "Authentication failed. Please check your API key."
            user_msg = (
                "🔑 Invalid API key. Please verify your Anthropic API key is correct."
            )
        elif isinstance(exception, PermissionDeniedError):
            error_msg = (
                "Permission denied. Your API key may not have access to this resource."
            )
            user_msg = "🚫 Access denied. Your API key doesn't have permission for this request."
        elif isinstance(exception, NotFoundError):
            error_msg = (
                "Resource not found. The requested model or endpoint may not exist."
            )
            user_msg = "❓ Resource not found. Please check if the model is available."
        elif isinstance(exception, BadRequestError):
            error_msg = f"Bad request: {str(exception)}"
            user_msg = (
                "📝 Invalid request format. Please check your input and try again."
            )
        elif isinstance(exception, UnprocessableEntityError):
            error_msg = f"Unprocessable entity: {str(exception)}"
            user_msg = "📄 Request format issue. Please check your message structure and try again."
        elif isinstance(exception, InternalServerError):
            error_msg = "Anthropic server error. Please try again later."
            user_msg = (
                "🔧 Server temporarily unavailable. Please try again in a few moments."
            )
        elif isinstance(exception, APIConnectionError):
            error_msg = (
                "Network connection error. Please check your internet connection."
            )
            user_msg = "🌐 Connection error. Please check your network and try again."
        elif isinstance(exception, APIStatusError):
            status_code = getattr(exception, "status_code", "Unknown")
            error_msg = f"API Error ({status_code}): {str(exception)}"
            user_msg = (
                f"⚡ API Error ({status_code}). Please try again or contact support."
            )
        else:
            error_msg = f"Unexpected error: {str(exception)}"
            user_msg = "💥 An unexpected error occurred. Please try again."

        logger.error(f"Exception: {error_msg}")
        # Add request ID if available for debugging
        if isinstance(exception, APIStatusError) and hasattr(exception, "response"):
            try:
                request_id = exception.response.headers.get("request-id")
                if request_id:
                    logger.info(f"Request ID: %s", request_id)
            except Exception:
                pass  # Ignore if we can't get request ID

        await self.emit_event(
            {
                "type": "notification",
                "data": {
                    "type": "error",
                    "content": user_msg,
                },
            },
            __event_emitter__,
        )

        tb = traceback.format_exc()

        await self.emit_event(
            {
                "type": "source",
                "data": {
                    "source": {"name": "Anthropic Error", "url": None},
                    "document": [tb],
                    "metadata": [
                        {
                            "source": "anthropic api",
                            "type": "error",
                            "date_accessed": datetime.utcnow().isoformat(),
                        }
                    ],
                },
            },
            __event_emitter__,
        )
        await self.emit_event(
            {
                "type": "status",
                "data": {
                    "description": "❌ Response with Errors",
                    "done": True,
                },
            },
            __event_emitter__,
        )

    async def _tito_handle_error(
        self,
        exception,
        __event_emitter__: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ):
        """Tito's error path (P5): Vietnamese line to the user, raw error to Discord.

        Deliberately omits the ``source``/traceback event the non-tito path
        emits — that would leak the raw error into the chat.
        """
        raw = f"{type(exception).__name__}: {exception}"
        code = self._tito_error_code(exception)
        logger.error("[%s] %s API error (mapped to Vietnamese): %s", code, self._tito_label(), raw)
        self._tito_discord_alert(
            f"[{code}] {self._tito_label()}: Anthropic API error: {self._tito_safe_err(exception)}"
        )

        await self.emit_event(
            {
                "type": "notification",
                "data": {"type": "error", "content": self._tito_error_text(exception)},
            },
            __event_emitter__,
        )
        await self.emit_event(
            {
                "type": "status",
                "data": {"description": "❌ Response with Errors", "done": True},
            },
            __event_emitter__,
        )

    async def handle_citation(self, event, __event_emitter__, citation_counter=None):
        """
        Handle web search citation events from Anthropic API and emit appropriate source events to OpenWebUI.

        Args:
            event: The citation event from Anthropic (content_block_delta with citations_delta)
            __event_emitter__: OpenWebUI event emitter function
            citation_counter: Optional citation number for inline citations
        """
        try:
            logger.debug(
                f" Processing citation event type: {getattr(event, 'type', 'unknown')}"
            )

            # Extract citation from delta within content_block_delta event
            delta = getattr(event, "delta", None)
            citation = None

            if delta and hasattr(delta, "citation"):
                citation = delta.citation
            elif hasattr(event, "citation"):
                # Fallback: direct citation in event
                citation = event.citation

            if not citation:
                logger.debug(f"No citation data found in event")
                return

            logger.debug(f" Citation data found: {getattr(citation, 'type', None) or (citation.get('type') if isinstance(citation, dict) else '?')}")

            # Only handle web search result citations
            citation_type = getattr(citation, "type", "")
            if citation_type != "web_search_result_location":
                logger.debug(f" Skipping non-web-search citation type: {citation_type}")
                return

            # Extract web search citation information
            url = getattr(citation, "url", "")
            title = getattr(citation, "title", "Unknown Source")
            cited_text = getattr(citation, "cited_text", "")

            # CRITICAL: metadata.source is used by OpenWebUI as the grouping ID
            # Must be unique for each citation to prevent Citation merging
            metadata = {
                "source": f"{url}#{citation_counter}",
                "date_accessed": datetime.now().isoformat(),
                "name": f"[{citation_counter}]",
            }

            source_data = {
                "source": {
                    "name": title,
                    "url": url,
                    "id": f"{citation_counter}",  # Unique source ID
                },
                "document": [cited_text],
                "metadata": [metadata],
            }

            # Emit the source event
            await self.emit_event(
                {"type": "source", "data": source_data}, __event_emitter__
            )

        except Exception as e:
            logger.error(f"Error handling citation: {str(e)}")
            await self.handle_errors(e, __event_emitter__)

    async def emit_event(
        self,
        event: Dict[str, Any],
        __event_emitter__: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ) -> None:
        """
        Safely emit an event, handling None __event_emitter__ (e.g., in Channel contexts).

        In OpenWebUI Channels, when models are mentioned, __event_emitter__ is None
        because the channel context doesn't provide a socket connection for status updates.
        This helper prevents 'NoneType' object is not callable errors.
        """
        if __event_emitter__ is None:
            return
        # Tito quiet UI: status/source/non-error notifications never reach the
        # frontend. Message and error events are untouched (see status_events).
        if _should_drop_event(event):
            return
        try:
            await __event_emitter__(event)
        except Exception as e:
            logger.warning(f"Event emitter failed: {e}")

    def _convert_sdk_message_to_api_blocks(self, message) -> list:
        """Convert SDK accumulated BetaMessage content to API-compatible block dicts.

        Mirrors the SDK's own tool runner behavior: keeps ALL content blocks
        (including server_tool_use, *_tool_result, compaction) to preserve
        thinking block positions and compaction boundaries. Skips structural
        meta-events (context_cleared).

        Strict key sanitization is applied ONLY to thinking/redacted_thinking
        blocks (to prevent cache_control from being sent). All other blocks
        are passed through with minimal processing.
        """
        blocks = []
        for block in message.content:
            block_dict = block.model_dump(exclude_none=True)
            block_type = block_dict.get("type", "")

            # Skip structural meta-events (not real content blocks)
            if block_type in self._SKIP_BLOCK_TYPES:
                continue

            # Compaction: preserve as {type: "compaction"} so the API
            # recognises the boundary and drops all prior content blocks.
            if block_type == "compaction":
                content = block_dict.get("content", "")
                if content:
                    blocks.append({"type": "compaction", "content": content})
                continue

            # Thinking/redacted_thinking: strict key sanitization
            sanitize_keys = self._SANITIZE_BLOCK_KEYS.get(block_type)
            if sanitize_keys is not None:
                blocks.append({k: v for k, v in block_dict.items() if k in sanitize_keys})
                continue

            # Text blocks: strip citations (response-only presentation data)
            if block_type == "text":
                block_dict.pop("citations", None)
                blocks.append(block_dict)
                continue

            # tool_use blocks: strip "direct" caller (API rejects it),
            # but preserve programmatic caller (needed for code_execution routing)
            if block_type == "tool_use":
                caller = block_dict.get("caller")
                if caller and caller.get("type") == "direct":
                    block_dict.pop("caller", None)
                blocks.append(block_dict)
                continue

            # All other blocks (server_tool_use, *_tool_result, etc.):
            # pass through as-is to preserve thinking block positions
            blocks.append(block_dict)

        return blocks

    async def pipe(
        self,
        body: dict[str, Any],
        __user__: Dict[str, Any],
        __event_emitter__: Callable[[Dict[str, Any]], Awaitable[None]],
        __metadata__: dict[str, Any] = {},
        __tools__: Optional[Dict[str, Dict[str, Any]]] = None,
        __files__: Optional[Dict[str, Any]] = None,
        __task__: Optional[dict[str, Any]] = None,
        __task_body__: Optional[dict[str, Any]] = None,
        __request__: Optional[Any] = None,
        __event_call__: Optional[Callable[[Dict[str, Any]], Awaitable[Any]]] = None,
    ):
        """
        OpenWebUI Claude streaming pipe with integrated streaming logic.
        """
        # =========================================================================
        # PHASE 1: RESPONSE ACCUMULATION STATE
        # =========================================================================
        # Tito quiet UI: hide status lines, source chips and info toasts for the
        # Tito model. Set before StatusEmitter is built so every construction
        # site sees it; non-Tito requests reset it to False every turn.
        QUIET_UI.set(self._tito_quiet_ui(__metadata__))
        request_ctx = PipeRequestContext(pipe=self, event_emitter=__event_emitter__)
        final_message = request_ctx.final_message
        emit_event_local = request_ctx.emit_event
        emit_message_delta = request_ctx.emit_delta
        emit_message_replace = request_ctx.emit_replace
        update_content_block = request_ctx.update_content_block
        final_text = request_ctx.text
        status = StatusEmitter(emit_event_local)
        request_ctx.status = status
        request_ctx.metadata = __metadata__ or {}
        request_ctx.user = __user__ or {}
        request_ctx.tools = __tools__
        # Tito (D4): set once per request so deep methods (messages, cache,
        # runtime) can read it without threading metadata through the call chain.
        self.TITO_ACTIVE.set(bool(self._is_tito(__metadata__)))
        # Tito profile (tito / mimi) of this request; None for every other model.
        self.TITO_PROFILE.set(self._tito_profile(__metadata__))
        # Content-block dispatch. Handlers own one block family each and read
        # everything off request_ctx; families not migrated yet return False and
        # fall through to the inline chain below.
        handler_registry = HandlerRegistry(default_handlers())
        # Bound here, not only inside the try below: the finalisation phase reads
        # it from outside the try block.
        is_internal = False

        # Run marker. Every later lifecycle line carries the same `run=`, so a log
        # window can be split into invocations without guessing from timestamps —
        # the thing that made the doubled cache-diagnostics block hard to pin down.
        run_id = request_ctx.run_id
        request_ctx.timing["t0"] = time.monotonic()
        logger.info(
            "[RUN %s] pipe() start chat_id=%s message_id=%s session_id=%s",
            run_id,
            (__metadata__ or {}).get("chat_id"),
            (__metadata__ or {}).get("message_id"),
            (__metadata__ or {}).get("session_id"),
        )


        try:
            # =========================================================================
            # PHASE 2: VALIDATION & SETUP
            # =========================================================================

            # Debug: Log all Valves and UserValves settings
            if logger.isEnabledFor(logging.DEBUG):
                # Environment first: most bug reports come down to an OpenWebUI
                # version whose behaviour differs from the one under test.
                logger.debug(f"OpenWebUI version: {OPENWEBUI_VERSION}")
                logger.debug(f"Valves: {self.valves.model_dump(exclude={'ANTHROPIC_API_KEY'})}")
                user_valves = __user__.get("valves")
                if user_valves and hasattr(user_valves, "model_dump"):
                    logger.debug(f"UserValves: {user_valves.model_dump(exclude={'ANTHROPIC_API_KEY'})}")

            # Get API key - check UserValves first, then fall back to admin valve
            user_valves = __user__.get("valves")
            user_api_key = getattr(user_valves, "ANTHROPIC_API_KEY", "") if user_valves else ""
            api_key = user_api_key.strip() if user_api_key and user_api_key.strip() else self.valves.ANTHROPIC_API_KEY
            # Compare against the plaintext: an encrypted valve never equals the
            # placeholder, so an unconfigured pipe would otherwise sail past this
            # check and fail later with a 401.
            resolved_api_key = decrypt_valve_secret(api_key).strip()
            if not resolved_api_key or resolved_api_key == "Your API Key Here":
                error_msg = "Error: No API key configured. Set it in admin Valves or your personal UserValves."
                logger.error(f"{error_msg}")
                await status.complete("No API Key Set!")
                return error_msg

            # Publish this user's block visibility preference for the formatters,
            # which are too deep in the call chain to be handed a request context.
            if self.TITO_ACTIVE.get():
                HIDDEN_BLOCKS.set(
                    frozenset(self._tito_config().get("hide_blocks", []))
                )
            else:
                HIDDEN_BLOCKS.set(
                    self._parse_hidden_blocks(getattr(user_valves, "HIDE_BLOCKS", None))
                )

            # Human-in-the-loop tool approval (OpenWebUI 0.11.1+). The mode is a
            # per-conversation chat param; automations, channel replies and
            # temporary chats never carry "ask". Without an __event_call__ there
            # is no channel to ask on, so the gate stays open — matching
            # OpenWebUI, which also only prompts in a saved conversation.
            TOOL_APPROVAL.set(
                (
                    (__metadata__ or {}).get("params", {}).get("tool_approval_mode", "full"),
                    __event_call__,
                )
            )

            # OpenWebUI marks sub-agent runs with request.state.internal; it is
            # the same flag OpenWebUI itself uses to skip chat persistence and to
            # refuse nested delegation. Such a run has no human reader -- its
            # text is handed straight to the parent agent -- so strip the whole
            # presentation layer and emit plain prose.
            is_internal = bool(
                __request__ is not None
                and getattr(getattr(__request__, "state", None), "internal", False) is True
            )
            SLIM_OUTPUT.set(is_internal)
            if is_internal:
                logger.debug("Internal (sub-agent) run: emitting slim prose output")

            # STEP 1: Detect if task model (generate title, tags, follow-ups etc.), handle it separately
            if __task__:
                return await self._run_task_model_request(body, task=__task__)

            # Tito budget gate (SPEC §6): short-circuit before any client build
            # or API call. Hard cap returns a fixed Vietnamese message; soft cap
            # sends one Discord warning per Pacific month.
            if self.TITO_ACTIVE.get():
                from datetime import timezone as _tz

                _now = datetime.now(_tz.utc)
                _spend = await self.month_spend_usd(_now)
                _decision, _hard_text = self._tito_budget_decision(_spend)
                if _decision == "hard":
                    logger.warning("%s hard budget cap reached: spend=%s", self._tito_label(), _spend)
                    # Return only (like the other Tito error paths); also emitting
                    # the delta would show the text twice.
                    return _hard_text
                if _decision == "soft":
                    _month_key = self._tito_pacific_month(_now)
                    _warned = getattr(self, "_tito_soft_warned", None)
                    if _warned is None:
                        _warned = set()
                        self._tito_soft_warned = _warned
                    # Keyed by profile too, so mimi's soft warning is not hidden by tito's.
                    _warn_key = (self._tito_active_profile()["id"], _month_key)
                    if _warn_key not in _warned:
                        _warned.add(_warn_key)
                        self._tito_discord_alert(
                            f"{self._tito_label()}: soft budget cap reached (${_spend:.2f} USD) for {_month_key}"
                        )

            # Mimi rewrite intent gate (TITO_INTENT_ENABLED): decide the language of a
            # write / translate request before the main call. Fails open; none = a
            # normal turn. DIALOG returns the canned question with no Anthropic call
            # (return only, like the budget gate: emitting a delta too shows it twice).
            intent_inject_text = ""
            if self.TITO_ACTIVE.get() and not is_internal and self._tito_intent_on():
                _intent = await self._tito_intent_gate(body, __metadata__)
                if _intent["canned"]:
                    return _intent["canned"]
                intent_inject_text = _intent["inject"]
                if _intent["messages"] is not None:
                    body["messages"] = _intent["messages"]

            # STEP 2: Await tools if needed
            if inspect.isawaitable(__tools__):
                __tools__ = await __tools__

            # STEP 2.5: Get builtin tools from OpenWebUI (for tools from body.tools)
            builtin_tools = {}
            if BUILTIN_TOOLS_AVAILABLE and __request__:
                try:
                    # Determine if memory feature is enabled
                    memory_enabled = (
                        __user__.get("settings", {}).get("ui", {}).get("memory", False)
                        if __user__
                        else False
                    )
                    # Skill tools come from OpenWebUI in __tools__ when the
                    # model's Builtin Tools > Skills switch allows them.
                    builtin_tools = get_builtin_tools(
                        __request__,
                        {
                            "__user__": __user__,
                            "__event_emitter__": __event_emitter__,
                            "__chat_id__": (
                                __metadata__.get("chat_id") if __metadata__ else None
                            ),
                            "__message_id__": (
                                __metadata__.get("message_id") if __metadata__ else None
                            ),
                        },
                        features={"memory": memory_enabled},
                        model={"info": {"meta": {"builtinTools": {"skills": False}}}},
                    )
                    if inspect.isawaitable(builtin_tools):
                        builtin_tools = await builtin_tools
                    logger.debug(
                        f"Loaded {len(builtin_tools)} builtin tools: {list(builtin_tools.keys())}"
                    )
                except Exception as e:
                    logger.warning(f"Could not load builtin tools: {e}")
                    builtin_tools = {}

            # Merge external tools from metadata (Open Terminal, external tool servers)
            # These have callables for execution but are not in __tools__ or builtin_tools
            metadata_tools = __metadata__.get("tools", {}) if __metadata__ else {}
            if metadata_tools:
                for t_name, t_data in metadata_tools.items():
                    if t_name not in builtin_tools and (not __tools__ or t_name not in __tools__):
                        if isinstance(t_data, dict) and t_data.get("callable"):
                            builtin_tools[t_name] = t_data
                if builtin_tools:
                    logger.debug(
                        f"After metadata merge, builtin_tools: {list(builtin_tools.keys())}"
                    )

            # STEP 3: OpenWebUI < 0.10 only — an unset function_calling meant the
            # prompt-based mode there, which bypasses this pipe's tool loop. From
            # 0.10 on unset means native, and an explicit "legacy" is the admin's call.
            if __tools__ and MODELS_AVAILABLE and _owui_version_below((0, 10, 0)):
                openwebui_model_id = (__metadata__ or {}).get("model_id") or body.get("model")
                try:
                    model = Models.get_model_by_id(openwebui_model_id) if openwebui_model_id else None
                    if inspect.isawaitable(model):  # sync before OpenWebUI 0.9
                        model = await model
                    params = dict(model.params or {}) if model else {}
                    if model and params.get("function_calling") != "native":
                        params["function_calling"] = "native"
                        form_data = model.model_dump()
                        form_data["params"] = params
                        updated = Models.update_model_by_id(openwebui_model_id, ModelForm(**form_data))
                        if inspect.isawaitable(updated):
                            await updated
                        await emit_event_local({
                            "type": "notification",
                            "data": {
                                "type": "info",
                                "content": f"Enabling native function calling for model: {openwebui_model_id}. Please re-run your query.",
                            },
                        })
                except Exception as e:
                    logger.warning(f"Could not auto-enable native function calling: {e}")

            # Tell middleware to skip reasoning tag detection — the pipe renders
            # its own <details type="reasoning"> blocks which must not be re-parsed.
            if __metadata__ is not None:
                __metadata__.setdefault("params", {})["reasoning_tags"] = False

            # OpenWebUI Tool Search manifest: with Claude's tool search on, its
            # tools go out with native `defer_loading` instead (request/tools.py),
            # so the manifest's "call search_tools" instruction would point at a
            # missing tool. With it off, OWUI's search runs and needs the manifest.
            if (
                __metadata__
                and (
                    self.TITO_ACTIVE.get()
                    or (
                        __metadata__.get("deferred_tools")
                        and self._native_tool_search_active(
                            body["model"].split("/")[-1], __user__
                        )
                    )
                )
            ):
                for msg in body.get("messages", []):
                    if msg.get("role") == "system" and isinstance(msg.get("content"), str):
                        msg["content"] = OWUI_TOOL_MANIFEST_RE.sub("", msg["content"])

            payload, headers, new_marker_metadata, api_tool_names = await self._create_payload(
                body, __metadata__, __user__, __tools__, __event_emitter__, __files__
            )

            # =========================================================================
            # PHASE 3: STREAMING STATE INITIALIZATION
            # =========================================================================
            api_key = headers.get("x-api-key", self.valves.ANTHROPIC_API_KEY)
            # Use UserValves API key if available (override header-level key too)
            if user_api_key and user_api_key.strip():
                api_key = user_api_key.strip()
                logger.debug("Using user-provided API key from UserValves")
            request_timeout = self.valves.REQUEST_TIMEOUT
            # Tool resolution and auth are settled — hand them to the handlers.
            request_ctx.api_key = api_key
            request_ctx.builtin_tools = builtin_tools
            request_ctx.api_tool_names = api_tool_names
            client = self._build_anthropic_client(api_key, default_headers=headers, timeout=request_timeout)
            payload_for_stream = {k: v for k, v in payload.items() if k != "stream"}
            include_usage = (
                self.TITO_ACTIVE.get()
                or __user__["valves"].SHOW_TOKEN_COUNT != "Off"
                or body.get("stream_options", {}).get("include_usage", False)
            )
            total_usage: Optional[dict[str, int]] = None
            if include_usage:
                total_usage = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "_ctx_input": 0, "_ctx_output": 0}
                if self.valves.CACHE_CONTROL != "cache disabled":
                    total_usage["cache_creation_input_tokens"] = 0
                    total_usage["cache_read_input_tokens"] = 0
            # Per-turn capture of Anthropic cache diagnostics (beta cache-diagnosis-2026-04-07).
            # First entry that has a non-null cache_miss_reason wins for display.
            cache_diagnostics_records: list[dict[str, Any]] = []
            cache_diagnostics_chat_id: Optional[str] = (
                __metadata__.get("chat_id") if __metadata__ else None
            )

            # Stream configuration from valves
            max_function_calls = self.valves.MAX_TOOL_CALLS

            # Thinking state lives on request_ctx.state.thinking, owned by
            # ThinkingBlockHandler. Compaction likewise on .state.compaction.

            # SDK-accumulated message: captured after each stream completes
            # Replaces manual api_assistant_blocks/thinking_blocks accumulation
            sdk_final_message = None

            # Tool execution state is owned by ClientToolUseBlockHandler and lives on
            # request_ctx.state.tool_use. The alias keeps the still-inline tool-result
            # processing below on the same object the handler mutates.
            # Note: tool_use_blocks and current_tool_caller removed - SDK preserves these in accumulated message
            tool_use_state = request_ctx.state.tool_use
            has_pending_tool_calls = False
            tool_calls = []

            # Server-tool state (web_search, code_execution, text_editor) is owned by
            # ServerToolUseBlockHandler and the code-execution result handlers, and
            # lives on request_ctx.state.server_tool. The alias keeps the still-inline
            # sites below (programmatic tool-call capture, final flush) on the same
            # object those handlers mutate.
            server_tool_state = request_ctx.state.server_tool

            # Dynamic filtering detection:
            # If code_execution was NOT explicitly added to tools (no code_execution_20250825 or
            # code_execution_20260120 in payload), then any code_execution in the stream is from
            # dynamic filtering auto-injection → suppress UI.
            # If code_execution WAS explicitly added, code_exec blocks could be real code → show UI.
            payload_tools = payload.get("tools", [])
            has_explicit_code_execution = any(
                t.get("name") == "code_execution" for t in payload_tools
            )
            server_tool_state.has_explicit_code_execution = has_explicit_code_execution

            # Text/citation state is owned by TextBlockHandler and lives on
            # request_ctx.state.text. The alias keeps the still-inline call sites below
            # (metadata markers, tool-result flush, stop-reason messages) on the very
            # same object the handler mutates.
            text_state = request_ctx.state.text

            # Loop control state
            conversation_ended = False
            retry_attempts = 0
            current_function_calls = 0

            await status.waiting()

            # =========================================================================
            # PHASE 4: MAIN STREAMING LOOP
            # Continues until conversation ends or max tool calls reached
            # =========================================================================
            tool_loop_iteration = 0
            vn_reminder_state = None  # Tito VN reminder, iteration 1 only
            tito_decide_state = None  # Tito decide shadow (TITO_DECIDE), iteration 1 only
            tito_inject_text = ""  # Tito decide INJECT block (TITO_DECIDE_INJECT), iteration 1 only
            while (
                current_function_calls < max_function_calls
                and not conversation_ended
                and retry_attempts <= self.valves.MAX_RETRIES
            ):
                tool_loop_iteration += 1
                # Reset per-iteration state
                stream_output_tokens = 0
                stream_web_search_requests = 0
                stream_advisor_snapshot: dict = {}

                try:
                    stream_event_counts = {}  # Track event types for diagnostics#
                    # Tito VN reminder lives only in iteration 1's request. Drop it
                    # before breakpoints are re-placed so later iterations never carry it.
                    if vn_reminder_state is not None:
                        self._tito_vn_reminder_remove(payload_for_stream, vn_reminder_state)
                        vn_reminder_state = None
                    # Apply cache breakpoints right before sending to API
                    self._apply_cache_control(
                        payload_for_stream,
                        is_tool_loop=(tool_loop_iteration > 1),
                        iteration=tool_loop_iteration,
                    )
                    # Tito image shrink (valve TITO_IMAGE_MAX_PX, default off). Runs on
                    # every iteration because tool results can add images to the list.
                    if self.TITO_ACTIVE.get() and int(getattr(self.valves, "TITO_IMAGE_MAX_PX", 0) or 0) > 0:
                        payload_for_stream["messages"] = self._tito_shrink_images(payload_for_stream)["messages"]
                    # Tito per-turn fingerprint: one line, warn + Discord on drift.
                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1:
                        self._tito_log_fingerprint(payload_for_stream, __metadata__)
                    # Log message-hash diff vs previous request on same chat_id
                    # to pinpoint byte-drift that breaks the prompt cache prefix.
                    _diff_chat_id = __metadata__.get("chat_id") if __metadata__ else None
                    self._log_message_hash_diff(_diff_chat_id, payload_for_stream)
                    # Tito VN reminder (valve TITO_VN_REMINDER, default off): one text block
                    # after every cache breakpoint, iteration 1 only. Added after the hash
                    # diff so the logged message hashes match what the next turn sends.
                    # Tito decide shadow (TITO_DECIDE): start the MSD-1 calls here, before
                    # the stream, so they run in parallel. Text is read before the VN
                    # reminder is added. Never awaited here; collected after the reply.
                    if (
                        self.TITO_ACTIVE.get()
                        and tool_loop_iteration == 1
                        and not is_internal
                        and tito_decide_state is None
                    ):
                        tito_decide_state = self._tito_decide_start(payload_for_stream)
                        if tito_decide_state is not None and self._tito_decide_inject_on():
                            # INJECT: the input result is awaited here, before the main call,
                            # and its lines join the VN reminder slot. Never raises.
                            tito_inject_text = await self._tito_decide_inject(tito_decide_state)
                            tito_decide_state = None
                    # Mimi one-turn injections (profile "injects": goose once per person,
                    # else bear news): joined into the same VN reminder slot. Mimi has
                    # decide off, so tito_inject_text is "" there.
                    if (
                        self.TITO_ACTIVE.get()
                        and tool_loop_iteration == 1
                        and not is_internal
                        and self._tito_active_profile().get("injects")
                    ):
                        _mimi_inject = await self._tito_mimi_inject(payload_for_stream, __metadata__, __user__)
                        tito_inject_text = "\n\n".join(part for part in (tito_inject_text, _mimi_inject) if part)
                    # Mimi intent gate: the <tito_intent/> line joins the same slot, iteration 1 only.
                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1 and intent_inject_text:
                        tito_inject_text = "\n\n".join(part for part in (tito_inject_text, intent_inject_text) if part)
                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1:
                        vn_reminder_state =self._tito_vn_reminder_apply(payload_for_stream, tito_inject_text)
                    # Dump the full (stripped) outgoing payload so we can audit
                    # cache_control placement, tool list, message order and byte
                    # drift across turns without logging megabytes of base64.
                    if logger.isEnabledFor(logging.DEBUG):
                        try:
                            logger.debug(
                                "[PAYLOAD run=%s] iter=%d retry=%d %s",
                                run_id,
                                tool_loop_iteration,
                                retry_attempts,
                                json.dumps(
                                    self._strip_payload(payload_for_stream),
                                    ensure_ascii=False,
                                    separators=(",", ":"),
                                    default=str,
                                ),
                            )
                        except Exception as _pl_err:
                            logger.debug(f"[PAYLOAD] strip/log failed: {_pl_err}")
                    # Fast mode has its own rate limit; fail a fast request
                    # immediately instead of letting the SDK back off, so the
                    # 429 handler below can fall back to standard speed.
                    if "images" not in request_ctx.timing:
                        self._tito_count_images(request_ctx, payload_for_stream)
                    _stream_open = time.monotonic()
                    _stream_client = (
                        client.with_options(max_retries=0)
                        if payload_for_stream.get("speed") == "fast"
                        else client
                    )
                    async with _stream_client.beta.messages.stream(
                        **payload_for_stream
                    ) as stream:
                        async for event in stream:
                            event_type = getattr(event, "type", None)
                            if "ttfb" not in request_ctx.timing:
                                request_ctx.timing["ttfb"] = time.monotonic()
                            stream_event_counts[event_type] = stream_event_counts.get(event_type, 0) + 1
                            logger.debug(f"Received stream event: {event_type} | counts: {stream_event_counts}")
                            if event_type == "message_start":
                                # Note: Container ID is not in message_start for streaming;
                                # it arrives in message_delta.
                                stream_output_tokens = self._handle_message_start_usage(
                                    event,
                                    include_usage=include_usage,
                                    total_usage=total_usage if include_usage else None,
                                    stream_output_tokens=stream_output_tokens,
                                )
                                if getattr(self.valves, "ENABLE_CACHE_DIAGNOSTICS", False):
                                    msg = getattr(event, "message", None)
                                    msg_id = getattr(msg, "id", None) if msg else None
                                    # Capture HTTP request-id from response headers for
                                    # matching against the Anthropic Console / dashboard.
                                    http_request_id = None
                                    try:
                                        http_request_id = stream.response.headers.get("request-id")
                                    except Exception:
                                        pass
                                    # `diagnostics` is attached to the response Message when
                                    # the cache-diagnosis beta is active. SDK exposes it as
                                    # an attribute; fall back to dict-style for resilience.
                                    diag_obj = getattr(msg, "diagnostics", None) if msg else None
                                    if diag_obj is None and isinstance(msg, dict):
                                        diag_obj = msg.get("diagnostics")
                                    diag_dump = self._dump_sdk_obj(diag_obj) if diag_obj else None
                                    # Capture per-call usage (input/output/cache tokens).
                                    usage_obj = getattr(msg, "usage", None) if msg else None
                                    usage_dump = self._dump_sdk_obj(usage_obj) if usage_obj else None
                                    if msg_id or diag_dump or http_request_id or usage_dump:
                                        cache_diagnostics_records.append(
                                            {"message_id": msg_id, "request_id": http_request_id, "usage": usage_dump, "diagnostics": diag_dump}
                                        )
                                        logger.info(
                                            f"[CACHE-DIAG run={run_id}] record #{len(cache_diagnostics_records)} "
                                            f"iter={tool_loop_iteration} retry={retry_attempts} "
                                            f"chat_id={cache_diagnostics_chat_id} "
                                            f"message_id={msg_id} request_id={http_request_id} "
                                            f"usage={usage_dump} diagnostics={diag_dump}"
                                        )

                            # ---------------------------------------------------------
                            # EVENT: content_block_start
                            # Routed to the handler owning this block type; see
                            # stream/handlers.py for the block-type -> handler map.
                            # ---------------------------------------------------------
                            elif event_type == "content_block_start":
                                content_block = getattr(event, "content_block", None)
                                content_type = getattr(content_block, "type", None)
                                if not content_block:
                                    continue
                                # No status is emitted here: each handler announces
                                # its own phase on start. Emitting a generic one for
                                # every block put a meaningless "Responding..." into
                                # the (persistent, user-visible) status history after
                                # every single tool result.
                                await handler_registry.handle_start(event, request_ctx)

                            # ---------------------------------------------------------
                            # EVENT: content_block_delta
                            # Routed by the block type recorded at content_block_start.
                            # ---------------------------------------------------------
                            elif event_type == "content_block_delta":
                                await handler_registry.handle_delta(event, request_ctx)

                            # ---------------------------------------------------------
                            # EVENT: content_block_stop
                            # Routed by the block's own type, falling back to the type
                            # recorded at start for raw SDK events that omit it.
                            # ---------------------------------------------------------
                            elif event_type == "content_block_stop":
                                await handler_registry.handle_stop(event, request_ctx)

                            # ---------------------------------------------------------
                            # EVENT: message_delta
                            # Updates output token counts, handles stop_reason
                            # Flushes buffered chunks
                            # ---------------------------------------------------------
                            elif event_type == "message_delta":
                                if include_usage:
                                    usage = getattr(event, "usage", None)
                                    if usage:
                                        current_output_tokens = getattr(
                                            usage, "output_tokens", 0
                                        )
                                        diff = (
                                            current_output_tokens - stream_output_tokens
                                        )
                                        total_usage["output_tokens"] += diff
                                        stream_output_tokens = current_output_tokens
                                        # Cost total, and this call's own output for
                                        # the context gauge — see
                                        # _handle_message_start_usage for why the two
                                        # must not be mixed.
                                        total_usage["_ctx_output"] = current_output_tokens
                                        # OpenWebUI contract: input + output only,
                                        # cache traffic stays in its own fields.
                                        total_usage["total_tokens"] = (
                                            total_usage.get("input_tokens", 0)
                                            + total_usage.get("output_tokens", 0)
                                        )
                                        # Web searches are billed per request
                                        # ($10/1k). Like output_tokens, the
                                        # count is cumulative within one API
                                        # call, so accumulate the delta.
                                        server_tool_use = getattr(usage, "server_tool_use", None)
                                        current_searches = (
                                            getattr(server_tool_use, "web_search_requests", 0) or 0
                                        ) if server_tool_use else 0
                                        total_usage["_web_search_requests"] = (
                                            total_usage.get("_web_search_requests", 0)
                                            + (current_searches - stream_web_search_requests)
                                        )
                                        stream_web_search_requests = current_searches
                                        # Advisor sub-inferences (usage.iterations),
                                        # priced at the advisor model's own rates.
                                        stream_advisor_snapshot = ModelPricing.record_advisor_iterations(
                                            usage, total_usage, stream_advisor_snapshot
                                        )
                                        ModelPricing.record_billing_modifiers(usage, total_usage)
                                        ModelPricing.update_call_output(total_usage, current_output_tokens)
                                delta = getattr(event, "delta", None)
                                code_execution_container_id = getattr(delta, "container", None)
                                if code_execution_container_id:
                                    delta_container_id = getattr(code_execution_container_id, "id", None) if hasattr(code_execution_container_id, "id") else (code_execution_container_id.get("id") if isinstance(code_execution_container_id, dict) else str(code_execution_container_id))
                                    if delta_container_id:
                                        current_container_id = payload_for_stream.get("container")
                                        if current_container_id != delta_container_id:
                                            text_state.chunk += self._create_metadata_marker(
                                                "container_id",
                                                delta_container_id,
                                                messagenum=len(
                                                    payload_for_stream.get("messages", [])
                                                ),
                                            )
                                            logger.debug(
                                                f"📦 Container ID from message_delta: {delta_container_id}"
                                            )
                                        payload_for_stream["container"] = delta_container_id

                                stop_reason = getattr(delta, "stop_reason", None)
                                if stop_reason:
                                    logger.debug(f"📍 stop_reason received: {stop_reason}")
                                if stop_reason == "tool_use":
                                    # Emit any remaining text chunk before tool results
                                    if text_state.chunk:
                                        if not text_state.chunk.endswith("\n"):
                                            text_state.chunk += "\n"
                                        await emit_message_delta(text_state.chunk)
                                        text_state.chunk = ""
                                        text_state.chunk_count = 0

                                    # API tool passthrough — skip tool loop, return directly
                                    if tool_use_state.api_passthrough and not tool_use_state.running_tasks:
                                        logger.info(
                                            "🔄 API tool passthrough complete — skipping tool loop"
                                        )
                                        conversation_ended = True
                                        break

                                    # Wait for all running tool tasks to complete
                                    if tool_use_state.running_tasks:
                                        logger.debug(
                                            f"⏳ Waiting for %d tool tasks to complete...",
                                            len(tool_use_state.running_tasks),
                                        )

                                        try:
                                            completed_results = 0

                                            # Build tool_result messages and emit to UI as each task completes.
                                            for completed_task in asyncio.as_completed(
                                                tool_use_state.running_tasks
                                            ):
                                                (
                                                    tool_call_data,
                                                    tool_result,
                                                    task_error,
                                                ) = await completed_task
                                                completed_results += 1
                                                tool_use_id = tool_call_data.get(
                                                    "id", ""
                                                )
                                                tool_name = tool_call_data.get(
                                                    "name", ""
                                                )
                                                tool_input = tool_call_data.get(
                                                    "input", {}
                                                )

                                                if task_error is not None:
                                                    tool_result = f"Error executing tool '{tool_name}': {task_error}"

                                                # Tito (AC9): a frozen tool whose live callable vanished
                                                # gets an is_error result + Discord, never a raw English error.
                                                tito_missing_tool = False
                                                if self.TITO_ACTIVE.get():
                                                    _live = (
                                                        bool(
                                                            __tools__
                                                            and tool_name in __tools__
                                                            and __tools__[tool_name].get("callable")
                                                        )
                                                        or bool(
                                                            builtin_tools
                                                            and tool_name in builtin_tools
                                                            and builtin_tools[tool_name].get("callable")
                                                        )
                                                    )
                                                    if not _live:
                                                        tito_missing_tool = True
                                                        tool_result = self._tito_missing_tool_result(
                                                            tool_use_id, tool_name
                                                        )["content"]
                                                        self._tito_discord_alert(
                                                            f"{self._tito_label()}: missing live tool '{tool_name}'"
                                                        )

                                                # Process tool result through OpenWebUI's handler
                                                # for Rich UI (HTMLResponse, embeds, files)
                                                tool_result_embeds = []
                                                tool_result_files = []
                                                if (
                                                    PROCESS_TOOL_RESULT_AVAILABLE
                                                    and __request__
                                                    and not tito_missing_tool
                                                ):
                                                    try:
                                                        tool_result, tool_result_files, tool_result_embeds = (
                                                            await process_tool_result(
                                                                __request__,
                                                                tool_name,
                                                                tool_result,
                                                                "pipe",
                                                                metadata=__metadata__,
                                                                user=__user__,
                                                            )
                                                        )
                                                    except Exception as e:
                                                        logger.warning(f"process_tool_result failed for '{tool_name}': {e}")

                                                # Emit files event if tool produced files
                                                if tool_result_files and __event_emitter__:
                                                    await __event_emitter__(
                                                        {
                                                            "type": "files",
                                                            "data": {"files": tool_result_files},
                                                        }
                                                    )

                                                # OpenWebUI renders Tool Rich UI inline only when
                                                # embeds are attached to the matching tool_calls
                                                # details block. Message-level `embeds` events render
                                                # above the response text, so we deliberately avoid
                                                # emitting them here and persist the embed with the
                                                # completed tool block below.

                                                # Determine if error
                                                is_error = tito_missing_tool or (
                                                    isinstance(tool_result, str)
                                                    and (
                                                        tool_result.startswith("Error:")
                                                        or tool_result.startswith(
                                                            "Error executing tool"
                                                        )
                                                    )
                                                )

                                                # Build result block for API
                                                # Ensure result is valid JSON string (not Python repr with single quotes)
                                                if isinstance(tool_result, str):
                                                    result_str = tool_result
                                                else:
                                                    try:
                                                        result_str = json.dumps(tool_result, ensure_ascii=False)
                                                    except (TypeError, ValueError):
                                                        result_str = str(tool_result)
                                                # Same bytes the next turn replays from the stored block.
                                                result_str = self._canonical_tool_result_text(result_str)
                                                # Convert any embedded data:image;base64 URI (e.g. a
                                                # read_file tool returning a PNG) into a real Anthropic
                                                # image block instead of raw base64 TEXT, and apply the
                                                # TOOL_RESULT_MAX_TOKENS backstop to non-image output.
                                                result_block = {
                                                    "type": "tool_result",
                                                    "tool_use_id": tool_use_id,
                                                    "content": self._convert_tool_result_content(result_str, __user__),
                                                }
                                                if is_error:
                                                    result_block["is_error"] = True
                                                tool_calls.append(result_block)

                                                if server_tool_state.in_code_execution:
                                                    # Accumulate for unified code execution display
                                                    server_tool_state.tool_calls_info.append({
                                                        "name": tool_name,
                                                        "input": tool_input,
                                                        "result": result_str,
                                                        "is_error": is_error,
                                                    })
                                                else:
                                                    # Replace the in-progress block with completed version.
                                                    # Tool Rich UI HTML belongs to the tool_calls block:
                                                    # OpenWebUI renders message.embeds above the text, but
                                                    # tool-call embeds inline at the tool call indicator.
                                                    completed = self._format_tool_result_block(
                                                        tool_use_id, tool_name, tool_input,
                                                        result_str, is_error=is_error, done=True,
                                                        files=tool_result_files,
                                                        embeds=tool_result_embeds,
                                                    )
                                                    old_block = tool_use_state.progress_blocks.pop(tool_use_id, None)
                                                    if old_block:
                                                        text = final_text()
                                                        text = text.replace(old_block, completed, 1)
                                                        final_message.clear()
                                                        final_message.append(text)
                                                        await request_ctx.emit_event({"type": "replace", "data": {"content": text}})
                                                    else:
                                                        # Fallback: append if placeholder not found
                                                        text = self._append_block_to_text(final_text(), completed)
                                                        final_message.clear()
                                                        final_message.append(text)
                                                        await emit_message_replace(text)

                                            logger.debug(
                                                f"✅ All %d tool tasks completed",
                                                completed_results,
                                            )
                                        except Exception as ex:
                                            logger.error(
                                                f"❌ Tool execution failed: %s", ex
                                            )
                                            for task in tool_use_state.running_tasks:
                                                if not task.done():
                                                    task.cancel()

                                            # Create error results and update in-progress blocks
                                            for tool_use_id, old_block in list(tool_use_state.progress_blocks.items()):
                                                error_result = f"Error executing tool: {str(ex)}"
                                                tool_calls.append(
                                                    {
                                                        "type": "tool_result",
                                                        "tool_use_id": tool_use_id,
                                                        "content": error_result,
                                                        "is_error": True,
                                                    }
                                                )
                                                completed = self._format_tool_result_block(
                                                    tool_use_id,
                                                    "unknown",
                                                    {},
                                                    error_result,
                                                    is_error=True,
                                                    done=True,
                                                )
                                                if old_block:
                                                    text = final_text()
                                                    text = text.replace(old_block, completed, 1)
                                                    final_message.clear()
                                                    final_message.append(text)
                                                    await request_ctx.emit_event({"type": "replace", "data": {"content": text}})

                                            tool_use_state.progress_blocks = {}

                                    logger.debug(
                                        f" Tool use detected, collected {len(tool_calls)} tool results"
                                    )

                                    # Reset for next iteration
                                    tool_use_state.reset_for_iteration()
                                    has_pending_tool_calls = True
                                elif stop_reason == "max_tokens":
                                    # OUTPUT ceiling for this one call, not the
                                    # context window -- the old wording said
                                    # "maximum token limit" and sent people
                                    # hunting through their context for a
                                    # problem that was never there. Name the
                                    # limit so it diagnoses itself.
                                    _cap = payload_for_stream.get("max_tokens")
                                    text_state.chunk += (
                                        "\n\n⚠️ Response cut off: the model hit its output limit"
                                        + (f" (max_tokens = {_cap:,})" if _cap else "")
                                        + ". This is not the context window — raise max_tokens for this model."
                                    )
                                    # Without this the loop falls through to the
                                    # truncated-stream retry below and replays
                                    # the whole request MAX_RETRIES times, each
                                    # one truncating at the same ceiling and each
                                    # one billed. The turn is over; say so.
                                    conversation_ended = True
                                elif stop_reason == "end_turn":
                                    conversation_ended = True
                                elif stop_reason == "pause_turn":
                                    # API paused a long-running turn — auto-continue
                                    has_pending_tool_calls = True  # reuses tool loop mechanism
                                    # tool_calls stays empty → PHASE 5 detects pause_turn
                                    await status.activity("⏳ Long-running turn paused, continuing...")
                                elif stop_reason == "refusal":
                                    # Extract stop_details from the live SDK snapshot.
                                    # Available after the message_delta event updates it.
                                    _snap = getattr(stream, "current_message_snapshot", None)
                                    _stop_details = getattr(_snap, "stop_details", None) if _snap else None
                                    _category = getattr(_stop_details, "category", None) if _stop_details else None
                                    _explanation = getattr(_stop_details, "explanation", None) if _stop_details else None
                                    _REFUSAL_LABELS = {
                                        "cyber": "cybersecurity policy",
                                        "bio": "biological safety policy",
                                        "reasoning_extraction": "reasoning extraction policy",
                                    }
                                    _cat_label = _REFUSAL_LABELS.get(_category, "content policy") if _category else "content policy"
                                    _ref_msg = f"\u26a0\ufe0f Request declined by Claude ({_cat_label})."
                                    if _explanation:
                                        _ref_msg += f"\n\n_{_explanation}_"
                                    logger.info(f"\U0001f6ab Refusal: category={_category!r} explanation={len(_explanation or '')}c")
                                    text_state.chunk += _ref_msg
                                    conversation_ended = True
                                elif stop_reason == "stop_sequence":
                                    text_state.chunk += "Claude stopped generating based on stop sequence."
                                    conversation_ended = True
                                elif stop_reason == "model_context_window_exceeded":
                                    text_state.chunk += "Claude has reached the maximum context window for this model."
                                    conversation_ended = True
                                elif stop_reason == "compaction":
                                    # Compaction triggered — response contains only the compaction block.
                                    # We need to continue the conversation with the compacted context.
                                    # Reuse tool loop mechanism to auto-continue.
                                    has_pending_tool_calls = True
                                    logger.info("Compaction stop_reason — will auto-continue")

                            # ---------------------------------------------------------
                            # EVENT: message_stop
                            # Stream complete for this turn
                            # ---------------------------------------------------------
                            elif event_type == "message_stop":
                                pass  # No deferred blocks to flush

                            # ---------------------------------------------------------
                            # EVENT: message_error
                            # Handle stream-level errors
                            # ---------------------------------------------------------
                            elif event_type == "message_error":
                                error = getattr(event, "error", None)
                                if error:
                                    # Handle stream errors through handle_errors method
                                    error_details = f"Stream Error: {getattr(error, 'message', str(error))}"
                                    if hasattr(error, "type"):
                                        error_details = f"Stream Error ({error.type}): {getattr(error, 'message', str(error))}"

                                    # Create a mock exception for consistent error handling
                                    stream_error = Exception(error_details)
                                    await self.handle_errors(
                                        stream_error, __event_emitter__
                                    )
                                    if self.TITO_ACTIVE.get():
                                        return self._tito_error_text(stream_error)
                                    return (
                                        final_text()
                                        + f"\n\nAn error occurred: {error_details}"
                                    )

                            if text_state.chunk_count > 1:
                                if text_state.chunk:
                                    await emit_message_delta(text_state.chunk)
                                    text_state.chunk = ""
                                    text_state.chunk_count = 0

                        # Capture SDK accumulated message after stream is fully consumed
                        # This replaces manual api_assistant_blocks/thinking_blocks accumulation
                        sdk_final_message = stream.current_message_snapshot
                        request_ctx.timing["stream"] = request_ctx.timing.get("stream", 0.0) + (
                            time.monotonic() - _stream_open
                        )
                    # Log stream event diagnostics
                    logger.debug(f"📊 Stream events: {stream_event_counts}")

                    # Cache diagnostics: the `cache_miss_reason` inside `diagnostics`
                    # is pending/null on the `message_start` event during streaming and
                    # is only fully populated on the final accumulated message. Refresh
                    # the record captured at message_start so the rendered details block
                    # and logs show the authoritative miss reason and final usage.
                    if (
                        getattr(self.valves, "ENABLE_CACHE_DIAGNOSTICS", False)
                        and cache_diagnostics_records
                    ):
                        try:
                            _fmsg = sdk_final_message
                            _final_diag = getattr(_fmsg, "diagnostics", None) if _fmsg else None
                            if _final_diag is None and isinstance(_fmsg, dict):
                                _final_diag = _fmsg.get("diagnostics")
                            _final_diag_dump = self._dump_sdk_obj(_final_diag) if _final_diag else None
                            _final_usage = getattr(_fmsg, "usage", None) if _fmsg else None
                            _final_usage_dump = self._dump_sdk_obj(_final_usage) if _final_usage else None
                            _rec = cache_diagnostics_records[-1]
                            if _final_diag_dump:
                                _rec["diagnostics"] = _final_diag_dump
                            if _final_usage_dump:
                                _rec["usage"] = _final_usage_dump
                            logger.info(
                                f"[CACHE-DIAG run={run_id}] final-message refresh "
                                f"chat_id={cache_diagnostics_chat_id} "
                                f"message_id={_rec.get('message_id')} "
                                f"diagnostics={_final_diag_dump}"
                            )
                        except Exception as _e:
                            logger.debug(f"[CACHE-DIAG] final-message refresh failed: {_e}")

                    conversation_ended, has_pending_tool_calls, tool_calls = await self._apply_sdk_stop_reason_fallback(
                        sdk_final_message=sdk_final_message,
                        conversation_ended=conversation_ended,
                        has_pending_tool_calls=has_pending_tool_calls,
                        tool_calls=tool_calls,
                        tool_loop_iteration=tool_loop_iteration,
                        payload_for_stream=payload_for_stream,
                        stream_event_counts=stream_event_counts,
                        request_ctx=request_ctx,
                    )

                    if text_state.chunk:
                        await emit_message_delta(text_state.chunk)
                        text_state.chunk = ""
                        text_state.chunk_count = 0

                    # ---------------------------------------------------------
                    # PHASE 5: TOOL EXECUTION LOOP
                    # After stream ends, if tools were called:
                    # 1. Check max tool call limit
                    # 2. Build assistant message with thinking + text + tool_use blocks
                    # 3. Execute tools and collect results
                    # 4. Add tool_result blocks as user message
                    # 5. Loop back to API for continuation
                    # ---------------------------------------------------------
                    if has_pending_tool_calls and tool_calls:
                        # Log tool call details
                        tool_names = [tc.get("name", tc.get("tool_use_id", "?")) for tc in tool_calls]
                        sdk_block_types = [getattr(b, "type", "?") for b in sdk_final_message.content] if sdk_final_message else []
                        logger.info(
                            f"🔧 Tool loop iter {tool_loop_iteration} complete | "
                            f"{len(tool_calls)} tool results: {tool_names} | "
                            f"SDK blocks: {sdk_block_types}"
                        )
                        # Check if we've reached the max tool call limit
                        # Count actual tool results (not loop iterations) for accurate tracking
                        num_tool_results = sum(1 for tc in tool_calls if tc.get("type") == "tool_result")
                        current_function_calls += num_tool_results
                        if current_function_calls >= max_function_calls:
                            await status.complete(
                                f"⚠️ Maximum tool call limit ({max_function_calls}) reached. Stopping tool execution."
                            )
                            await emit_event_local(
                                {
                                    "type": "notification",
                                    "data": {
                                        "type": "warning",
                                        "content": f"Tool call limit ({max_function_calls}) reached. Increase MAX_TOOL_CALLS in valves if needed.",
                                    },
                                }
                            )
                            await emit_message_delta(
                                f"\n\n⚠️ **Tool call limit reached** ({current_function_calls}/{max_function_calls}). Some tool results may not have been processed. You can increase the limit in the model's valve settings."
                            )
                            break

                        # Tools were already executed during stream (in message_delta)
                        # tool_calls now contains tool_result blocks ready for API
                        # UI output was already emitted during message_delta

                        # Build assistant message from SDK accumulated message
                        # SDK correctly handles: signature accumulation, block ordering,
                        # caller field preservation, input JSON assembly
                        if sdk_final_message:
                            assistant_content = self._convert_sdk_message_to_api_blocks(sdk_final_message)
                            logger.debug(
                                f"Built assistant_content from SDK message: "
                                f"{[b.get('type') for b in assistant_content]}"
                            )
                        else:
                            # Fallback: build from final_message text
                            assistant_content = []
                            final_message_snapshot = final_text()
                            if final_message_snapshot.strip():
                                assistant_content.append({"type": "text", "text": final_message_snapshot})
                            logger.warning("No SDK message available, using text fallback")

                        if assistant_content:
                            # Log detailed block analysis for debugging
                            for i, block in enumerate(assistant_content):
                                btype = block.get("type", "?")
                                if btype == "thinking":
                                    logger.debug(
                                        f"  assistant_content[{i}]: thinking "
                                        f"({len(block.get('thinking', ''))}c, "
                                        f"sig={len(block.get('signature', ''))}c)"
                                    )
                                elif btype == "redacted_thinking":
                                    logger.debug(
                                        f"  assistant_content[{i}]: redacted_thinking "
                                        f"(data={len(block.get('data', ''))}c)"
                                    )
                                elif btype == "tool_use":
                                    logger.debug(
                                        f"  assistant_content[{i}]: tool_use "
                                        f"name={block.get('name')}, id={block.get('id')}"
                                    )
                                elif btype == "text":
                                    logger.debug(
                                        f"  assistant_content[{i}]: text ({len(block.get('text', ''))}c)"
                                    )
                                else:
                                    logger.debug(f"  assistant_content[{i}]: {btype}")

                            payload_for_stream["messages"].append(
                                {"role": "assistant", "content": assistant_content}
                            )

                        # Safety: ensure every tool_use in assistant has a tool_result
                        tool_use_ids_in_assistant = {
                            b.get("id") for b in assistant_content
                            if b.get("type") == "tool_use"
                        }
                        tool_result_ids = {
                            b.get("tool_use_id") for b in tool_calls
                            if b.get("type") == "tool_result"
                        }
                        missing_ids = tool_use_ids_in_assistant - tool_result_ids
                        for missing_id in missing_ids:
                            logger.warning(f"⚠️ Missing tool_result for tool_use {missing_id}, adding error result")
                            tool_calls.append({
                                "type": "tool_result",
                                "tool_use_id": missing_id,
                                "content": "Error: tool execution failed - no result was produced",
                                "is_error": True,
                            })

                        # Add user message with tool results (tool_calls already contains tool_result blocks)
                        user_content = tool_calls.copy()
                        if user_content:
                            # Optimization: Move cache_control to the end for multi-step tool loops
                            # This ensures we cache the tool results for the next iteration
                            # IMPORTANT: Skip when programmatic tool calling is active - Anthropic rejects
                            payload_for_stream["messages"].append(
                                {"role": "user", "content": user_content}
                            )
                            # Debug log tool results with content sizes
                            if logger.isEnabledFor(logging.DEBUG):
                                for b in user_content:
                                    if b.get("type") == "tool_result":
                                        _content = b.get("content", "")
                                        _clen = len(_content) if isinstance(_content, str) else len(json.dumps(_content, default=str))
                                        logger.debug(
                                            f"📤 tool_result: id={b.get('tool_use_id', '?')[:25]} | "
                                            f"is_error={b.get('is_error', False)} | "
                                            f"content_size={_clen}c"
                                        )

                        # Ensure we added at least one message, otherwise break the loop
                        if not assistant_content and not user_content:
                            logger.debug(
                                f"🔧 No valid content to add, ending conversation"
                            )
                            break

                        # Check if we're approaching the limit BEFORE next iteration
                        # (current_function_calls already updated above with actual tool result count)
                        remaining = max_function_calls - current_function_calls
                        if remaining <= 0:
                            # Hard limit reached - this shouldn't happen as we check above, but safety first
                            break
                        elif remaining == 1:
                            # Only 1 call left - warn Claude this is the final chance
                            await status.activity(
                                f"⚠️ Final tool call available ({current_function_calls}/{max_function_calls} used)"
                            )
                            await asyncio.sleep(0.05)

                            # Add system message to warn Claude
                            # Skip when programmatic tool calling is active - only tool_result blocks allowed
                            if not self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
                                payload_for_stream["messages"].append(
                                    {
                                        "role": "user",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": f"⚠️ SYSTEM WARNING: Tool call limit nearly reached ({current_function_calls}/{max_function_calls} used). You have 1 tool call remaining. After the next tool use, the conversation will be automatically terminated. Please provide a comprehensive text response instead of calling more tools, and suggest the user continue manually if needed.",
                                            }
                                        ],
                                    }
                                )
                        elif remaining <= 5:
                            # Approaching limit - inform both user and Claude
                            await status.activity(
                                f"⚠️ {remaining} tool call(s) remaining ({current_function_calls}/{max_function_calls} used)"
                            )
                            await asyncio.sleep(0.05)

                            # Notify Claude about remaining calls so it can plan accordingly
                            if not self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
                                payload_for_stream["messages"].append(
                                    {
                                        "role": "user",
                                        "content": [
                                            {
                                                "type": "text",
                                                "text": f"[SYSTEM: {remaining} tool call(s) remaining out of {max_function_calls}. Plan your remaining tool calls carefully.]",
                                            }
                                        ],
                                    }
                                )

                        has_pending_tool_calls = False
                        tool_calls = []
                        sdk_final_message = None  # Reset for next iteration
                        current_tool_choice = payload_for_stream.get("tool_choice")
                        if (
                            isinstance(current_tool_choice, dict)
                            and current_tool_choice.get("type") in {"tool", "any"}
                        ):
                            payload_for_stream.pop("tool_choice", None)
                            logger.debug("Cleared forced tool_choice after tool loop iteration")
                        text_state.reset_for_iteration()
                        continue

                    # pause_turn continuation: API paused a long-running turn,
                    # send the response back as-is to let Claude continue
                    elif has_pending_tool_calls and not tool_calls:
                        logger.info(
                            f"⏸️ pause_turn continuation (iter {tool_loop_iteration})"
                        )
                        if sdk_final_message:
                            assistant_content = self._convert_sdk_message_to_api_blocks(sdk_final_message)
                            if assistant_content:
                                payload_for_stream["messages"].append(
                                    {"role": "assistant", "content": assistant_content}
                                )
                        has_pending_tool_calls = False
                        sdk_final_message = None
                        text_state.reset_for_iteration()
                        continue

                    # SAFETY / TRUNCATED STREAM RETRY:
                    # If we reach here, the stream completed but no tool loop
                    # continuation was triggered and conversation_ended is False.
                    # This typically means a truncated stream (200 OK but no stop_reason).
                    # Auto-retry with the same payload instead of silently breaking.
                    if not conversation_ended:
                        retry_attempts += 1
                        if retry_attempts <= self.valves.MAX_RETRIES:
                            # Determine what happened for logging
                            sdk_block_types = (
                                [getattr(b, "type", "?") for b in getattr(sdk_final_message, "content", [])]
                                if sdk_final_message else []
                            )
                            # `final_message` is cleared below but the diagnostics
                            # records are not — the retried call adds a second
                            # record for the same turn. Log both counts so a
                            # doubled diagnostics block can be attributed to the
                            # retry rather than guessed at.
                            logger.warning(
                                f"⚠️ [RUN {run_id}] Truncated stream (no stop_reason, no tool handling). "
                                f"SDK blocks: {sdk_block_types}. "
                                f"iter={tool_loop_iteration} "
                                f"diag_records={len(cache_diagnostics_records)} "
                                f"discarding {len(final_text())} char(s) of accumulated text. "
                                f"Auto-retrying ({retry_attempts}/{self.valves.MAX_RETRIES})..."
                            )
                            await status.activity(
                                f"⚠️ Stream abgebrochen, Retry ({retry_attempts}/{self.valves.MAX_RETRIES})..."
                            )
                            # Reset streaming state for retry — clear any partial content
                            # from this truncated iteration so we get a clean response
                            final_message.clear()
                            sdk_final_message = None
                            text_state.reset_for_retry()
                            request_ctx.state.thinking.reset_for_retry()
                            server_tool_state.reset_for_retry()
                            request_ctx.state.reset_current_block()
                            # payload_for_stream stays unchanged → same messages, same tools
                            # Cache from previous messages is preserved server-side
                            continue
                        else:
                            _trunc_exc = RuntimeError("truncated stream, max retries exhausted")
                            _trunc_tag = (
                                f"[{self._tito_error_code(_trunc_exc, 'TRUNC')}] "
                                if self.TITO_ACTIVE.get()
                                else ""
                            )
                            logger.error(
                                f"{_trunc_tag}❌ Truncated stream: max retries ({self.valves.MAX_RETRIES}) exhausted. "
                                f"Returning error to user."
                            )
                            if self.TITO_ACTIVE.get():
                                self._tito_discord_alert(
                                    f"{_trunc_tag}{self._tito_label()}: truncated stream, max retries exhausted"
                                )
                                await request_ctx.emit_delta(self._tito_error_text(_trunc_exc))
                            else:
                                await request_ctx.emit_delta(
                                    "\n\n⚠️ Die Anthropic API hat den Stream mehrfach abgebrochen "
                                    f"({self.valves.MAX_RETRIES} Versuche). Bitte versuche es erneut."
                                )
                    break

                # ---------------------------------------------------------
                # PHASE 6: ERROR HANDLING
                # Catches and handles Anthropic API errors with retry logic:
                # - RateLimitError (429): Retryable, backoff
                # - AuthenticationError (401): API key issues
                # - InternalServerError (500, 529): Retryable
                # - APIConnectionError: Network issues, retryable
                # ---------------------------------------------------------
                except Exception as e:
                    # Opus 5.5 binds replayed thinking blocks to the prefix they
                    # were produced with. OpenWebUI edits that prefix (tool
                    # toggles, system prompt), and accounts created after
                    # 2026-08-31 get a 400 for it. Retry once with drop_block:
                    # the stale reasoning is lost, the turn goes through. Not sent
                    # up front because on older accounts it would opt in to the
                    # check and drop reasoning the model could otherwise read.
                    # ponytail: retried per turn, not remembered per chat; one
                    # fast unbilled 400 per affected turn.
                    _thinking_cfg = payload_for_stream.get("thinking")
                    if (
                        isinstance(e, BadRequestError)
                        and "bound to a different conversation" in str(e)
                        and isinstance(_thinking_cfg, dict)
                        and "block_binding" not in _thinking_cfg
                        # between_tools accepts no other thinking field
                        and _thinking_cfg.get("type") != "between_tools"
                    ):
                        logger.warning(
                            "[THINKING-BINDING] prompt prefix changed since earlier thinking "
                            "blocks were produced; retrying with prefix_mismatch_behavior=drop_block"
                        )
                        payload_for_stream["thinking"] = {
                            **_thinking_cfg,
                            "block_binding": {"prefix_mismatch_behavior": "drop_block"},
                        }
                        _betas = list(payload_for_stream.get("betas") or [])
                        if "thinking-binding-controls-2026-08-01" not in _betas:
                            _betas.append("thinking-binding-controls-2026-08-01")
                        payload_for_stream["betas"] = _betas
                        continue
                    # An org admin can switch web fetch off in the Claude Console;
                    # every request that still carries the tool then 400s ("web
                    # fetch is not enabled"). Drop the tool and answer without it.
                    # ponytail: retried per turn, not remembered; one unbilled 400
                    # per turn while the WEB_FETCH valve stays on.
                    _err = str(e).lower()
                    _tools = payload_for_stream.get("tools") or []
                    if (
                        isinstance(e, BadRequestError)
                        and "not enabled" in _err
                        and ("web fetch" in _err or "web_fetch" in _err)
                        and any(t.get("name") == "web_fetch" for t in _tools)
                    ):
                        logger.warning(f"[WEB-FETCH] disabled for this organization, retrying without it: {e}")
                        payload_for_stream["tools"] = [t for t in _tools if t.get("name") != "web_fetch"]
                        if not payload_for_stream["tools"]:
                            payload_for_stream.pop("tools")
                            payload_for_stream.pop("tool_choice", None)
                        await status.notification(
                            "Web fetch is turned off for this Anthropic organization - "
                            "answering without it. Turn off the WEB_FETCH valve to skip this retry.",
                            type="warning",
                        )
                        continue
                    # Fast mode rate-limited (or not enabled for the org, limit 0):
                    # retry at standard speed as the fast-mode docs recommend. The
                    # rest of this turn's tool loop stays on standard speed; the
                    # prompt cache misses once because speeds share no prefix.
                    if isinstance(e, RateLimitError) and payload_for_stream.get("speed") == "fast":
                        logger.warning(f"[FAST-MODE] 429 on fast request, falling back to standard speed: {e}")
                        payload_for_stream.pop("speed", None)
                        payload_for_stream["betas"] = [
                            b for b in (payload_for_stream.get("betas") or [])
                            if b != "fast-mode-2026-02-01"
                        ]
                        await status.notification(
                            "Fast mode rate-limited or not enabled for this organization - "
                            "falling back to standard speed.",
                            type="warning",
                        )
                        continue
                    # Finalize any open live code_exec block before handling error, so it
                    # does not stay stuck mid-render behind the error message.
                    await _finalize_open_code_block(request_ctx)
                    server_tool_state.current_code = ""
                    should_retry, retry_attempts, response_suffix = await self._handle_stream_exception(
                        e,
                        retry_attempts=retry_attempts,
                        request_ctx=request_ctx,
                    )
                    if should_retry:
                        continue
                    if response_suffix:
                        return final_text() + response_suffix
                    return final_text()
        except asyncio.CancelledError:
            # OpenWebUI stop button cancels the pipe task (task.cancel() ->
            # CancelledError raised inside `async for event in stream`).
            # CancelledError is a BaseException, so the `except Exception` paths
            # never finalize the UI.  Mark the status done and emit the completion
            # event so the frontend stops showing the generating indicator and the
            # status does not stay stuck active, then re-raise so OpenWebUI emits
            # chat:tasks:cancel and tears the task down.  The cancellation has
            # already been delivered, so awaiting the emits here is safe.
            try:
                await status.emit("⏹️ Request Cancelled", done=True, hidden=False, force=True)
                consolidated = final_text()
                if consolidated:
                    await emit_event_local(
                        {"type": "replace", "data": {"content": consolidated}}
                    )
                await emit_event_local(
                    {
                        "type": "chat:completion",
                        "data": {
                            "choices": [
                                {"finish_reason": "stop", "delta": {"content": ""}}
                            ],
                            "done": True,
                        },
                    }
                )
            except Exception as _cancel_cleanup_err:
                logger.debug(f"Cancel cleanup emit failed: {_cancel_cleanup_err}")
            raise
        except Exception as e:
            await self.handle_errors(e, __event_emitter__)
            if self.TITO_ACTIVE.get():
                return self._tito_error_text(e)
            return final_text()

        # ---------------------------------------------------------
        # PHASE 7: FINALIZATION
        # After successful completion:
        # - Build final status with token count display
        # - Emit completion status event
        # - Emit chat:completion event with usage stats
        # - Return final message text
        # ---------------------------------------------------------

        final_status = "✅ Response Complete"
        # ============ Cost Estimate ============
        # Stored as public keys so they travel with the usage dict: OpenWebUI
        # renders every key of `message.usage` in the message info tooltip and
        # persists the dict for the analytics page. Absent (not 0) for models
        # with no known rate card.
        if include_usage and total_usage and (
            self.TITO_ACTIVE.get() or getattr(__user__["valves"], "SHOW_COST", True)
        ):
            cost_breakdown = self._model_pricing().breakdown(body["model"].split("/")[-1], total_usage)
            if cost_breakdown is not None:
                total_usage["cost_usd"] = round(sum(cost_breakdown.values()), 6)
                total_usage["cost_breakdown_usd"] = cost_breakdown

        # ============ Token Count Display ============
        show_token_setting = __user__["valves"].SHOW_TOKEN_COUNT
        if include_usage and show_token_setting != "Off" and total_usage and not is_internal:
            def format_num(n: int) -> str:
                """Format a token count as a short human-readable string (e.g. 1.2K, 3.4M)."""
                if n >= 1_000_000:
                    return f"{n/1_000_000:.1f}M"
                if n >= 1_000:
                    return f"{n/1_000:.1f}K"
                return str(n)

            # Context window gauge: a point-in-time reading of the LAST call
            # (its full input plus its own output). Summing across tool-loop
            # calls would double-count, since each call's input already carries
            # the previous calls' answers.
            context_used = (
                total_usage.get("_ctx_input", 0) + total_usage.get("_ctx_output", 0)
            )
            model_info = self.get_model_info(body["model"].split("/")[-1])
            context_window = model_info.get("context_length", 200_000)
            context_label = f"{context_window // 1000}k" if context_window < 1_000_000 else f"{context_window / 1_000_000:.0f}M"
            percentage = min((context_used / context_window) * 100, 100)
            filled = int(percentage / 10)
            bar = "█" * filled + "░" * (10 - filled)

            final_status += (
                f" [{bar}] {format_num(context_used)}/{context_label} ({percentage:.1f}%)"
            )
            # Only worth showing when it explains why the cost figures below are
            # larger than the context gauge.
            calls = total_usage.get("_calls", 1)
            if calls > 1:
                final_status += f" · {calls} calls"

            # Cache status display (only in "With Cache" mode). These are billed
            # totals for the whole turn, so they can exceed the context gauge.
            if (
                show_token_setting == "With Cache"
                and self.valves.CACHE_CONTROL != "cache disabled"
            ):
                ttl_label = "1hr" if self.valves.CACHE_TTL == "1 hour" else "5min"
                cache_write = total_usage.get("cache_creation_input_tokens", 0)
                cache_read = total_usage.get("cache_read_input_tokens", 0)
                fresh_input = total_usage.get("input_tokens", 0)
                billed_input = cache_write + cache_read + fresh_input
                final_status += (
                    f" | 📝 {format_num(cache_write)} ({ttl_label})"
                    f" | 📖 {format_num(cache_read)}"
                )
                # The one number that answers "is caching actually working for
                # me": the share of billed input served from cache at 0.1x.
                if billed_input:
                    final_status += f" | ⚡ {cache_read / billed_input * 100:.0f}% cached"

            # Estimated list-price cost of the whole turn (all calls). Silently
            # absent for models with no known rate card rather than showing $0.
            if "cost_usd" in total_usage:
                final_status += f" | 💵 ≈{ModelPricing.format_usd(total_usage['cost_usd'])}"

        # Consolidate: emit a final replace with the complete message so OpenWebUI
        # has the authoritative content (replaces any partial delta/replace state).
        # Cache diagnostics: persist last response id for next turn and render a
        # collapsible details block if the API reported any miss reasons.
        # `not is_internal`: a sub-agent's text is pasted into the PARENT agent's
        # context, where a diagnostics collapsible is a kilobyte of markup no one
        # will ever expand. Measured on a real run: the injected sub-agent result
        # carried a full cache-diagnostics block into the parent.
        if (
            getattr(self.valves, "ENABLE_CACHE_DIAGNOSTICS", False)
            and cache_diagnostics_records
            and not is_internal
        ):
            try:
                last_id = next(
                    (rec.get("message_id") for rec in reversed(cache_diagnostics_records) if rec.get("message_id")),
                    None,
                )
                if cache_diagnostics_chat_id and last_id:
                    self._cache_diagnostics_state[cache_diagnostics_chat_id] = last_id
                # Persist the response id as a metadata marker on the saved
                # assistant message so the next turn can re-inject it as
                # `diagnostics.previous_message_id`. This survives pipe restarts
                # and multi-worker setups where the in-memory
                # `_cache_diagnostics_state` dict is not shared. The marker is an
                # invisible markdown link, stripped from future prompts by
                # `_extract_metadata_marker_from_message`.
                if last_id:
                    try:
                        if not isinstance(new_marker_metadata, list):
                            new_marker_metadata = list(new_marker_metadata or [])
                        new_marker_metadata.append(
                            self._create_metadata_marker("cachediag", last_id)
                        )
                    except Exception as _e:
                        logger.debug(f"[CACHE-DIAG] could not persist id marker: {_e}")
                # Pick the first non-empty diagnostics record for display.
                # Also show per-call usage even when no diagnostics object is present.
                visible = next(
                    (rec for rec in cache_diagnostics_records if rec.get("diagnostics")),
                    cache_diagnostics_records[0] if cache_diagnostics_records else None,
                )
                if visible:
                    import json as _json
                    # Build display dict: IDs first (for easy copy-paste into Console), then
                    # per-call usage array (one entry per API call in this turn), then diagnostics.
                    all_request_ids = [
                        rec["request_id"] for rec in cache_diagnostics_records if rec.get("request_id")
                    ]
                    all_message_ids = [
                        rec["message_id"] for rec in cache_diagnostics_records if rec.get("message_id")
                    ]
                    all_usages = [
                        rec["usage"] for rec in cache_diagnostics_records if rec.get("usage")
                    ]
                    display_obj = {}
                    if all_request_ids:
                        display_obj["request_ids"] = all_request_ids if len(all_request_ids) > 1 else all_request_ids[0]
                    if all_message_ids:
                        display_obj["message_ids"] = all_message_ids if len(all_message_ids) > 1 else all_message_ids[0]
                    if all_usages:
                        display_obj["usage"] = all_usages if len(all_usages) > 1 else all_usages[0]
                    if visible.get("diagnostics"):
                        display_obj["diagnostics"] = visible["diagnostics"]
                    body_json = _json.dumps(display_obj, indent=2, ensure_ascii=False, default=str)
                    reason = ""
                    try:
                        reason = (
                            (visible.get("diagnostics") or {})
                            .get("cache_miss_reason", {})
                            .get("type", "")
                        )
                    except Exception:
                        reason = ""
                    summary = f"Cache Diagnostics{(' — ' + reason) if reason else ''}"
                    diag_block = (
                        f'\n\n<details type="cache-diagnostics">\n'
                        f'<summary>{summary}</summary>\n\n'
                        f'```json\n{body_json}\n```\n'
                        f'</details>\n'
                    )
                    # One block per message is the invariant. If the accumulated
                    # text already carries one, this run is finalising a second
                    # time (or a previous run's content survived into ours) —
                    # the exact situation that produced two blocks with different
                    # request ids in chat 8e36a4d0. Log it loudly instead of
                    # silently appending a duplicate.
                    _already = final_text().count('<details type="cache-diagnostics">')
                    logger.info(
                        "[CACHE-DIAG run=%s] emit block: records=%d request_ids=%s "
                        "already_present=%d accumulated=%d char(s) fragments=%d",
                        run_id,
                        len(cache_diagnostics_records),
                        all_request_ids,
                        _already,
                        len(final_text()),
                        len(final_message),
                    )
                    if _already:
                        logger.warning(
                            "[CACHE-DIAG run=%s] DUPLICATE: %d block(s) already in the "
                            "accumulated text before emitting request_ids=%s — "
                            "finalisation ran more than once for this message",
                            run_id,
                            _already,
                            all_request_ids,
                        )
                    await request_ctx.emit_delta(diag_block)
            except Exception as e:
                logger.warning(f"[CACHE-DIAG] failed to emit diagnostics block: {e}")

        # Persist request-side metadata (e.g. native PDF attachment anchors) in
        # the saved assistant message. The marker is an empty markdown link and
        # is stripped from future prompts by _extract_metadata_marker_from_message.
        if new_marker_metadata and not is_internal:
            marker_text = "".join(new_marker_metadata) if isinstance(new_marker_metadata, list) else str(new_marker_metadata)
            if marker_text:
                final_message.append(marker_text)
                logger.debug("Persisted %d metadata marker char(s)", len(marker_text))

        # Tito output guard: the reply is final (the tool loop is done) and the
        # accumulated message is what OpenWebUI will save. One Haiku check of
        # the visible prose; on an accepted edit emit_replace resets the
        # accumulation, so the authoritative replace below and the returned text
        # both carry the edited version. Never blocks or fails the reply.
        # Tito decide shadow (TITO_DECIDE): the pure_vn output check starts right
        # before the guard, runs beside it, and is collected after it. The input
        # line is collected after the guard too, so the guard never waits on decide.
        # Bounded by TITO_DECIDE_TIMEOUT_MS; never changes the reply.
        guard_trigger = "none"
        tito_out_state = None
        if not is_internal:
            tito_out_state = self._tito_decide_out_start(request_ctx, __metadata__)
            try:
                guard_trigger = await self._tito_output_guard(
                    request_ctx,
                    client,
                    __metadata__,
                    total_usage=total_usage if include_usage else None,
                    pricing=self._model_pricing(),
                ) or "none"
            except Exception as _guard_err:
                logger.warning(
                    f"{self._tito_tag()} output guard failed (keeping reply): %s", _guard_err
                )
            finally:
                _guard_t0 = request_ctx.timing.pop("guard_t0", None)
                if _guard_t0 is not None:
                    request_ctx.timing["guard"] = time.monotonic() - _guard_t0
        if tito_decide_state is not None and not is_internal:
            await self._tito_decide_collect(tito_decide_state)
            tito_decide_state = None
        if tito_out_state is not None:
            await self._tito_decide_out_collect(tito_out_state, guard_trigger)

        consolidated = final_text()
        # The authoritative content this run hands to OpenWebUI. Comparing the
        # block count here against what ends up persisted in the DB separates a
        # pipe-side duplication from anything OpenWebUI does downstream
        # (normalizer, delta/replace ordering, frontend merge).
        logger.info(
            "[RUN %s] final replace: %d char(s), %d diagnostics block(s), %d fragment(s)",
            run_id,
            len(consolidated),
            consolidated.count('<details type="cache-diagnostics">'),
            len(final_message),
        )
        if consolidated:
            await emit_event_local(
                {"type": "replace", "data": {"content": consolidated}}
            )

        await status.complete(final_status)
        
        # Emit chat:completion done event so frontend knows streaming finished
        # (triggers TTS finish, usage display, etc.)
        done_data: dict = {"choices": [{"finish_reason": "stop", "delta": {"content": ""}}], "done": True}
        if include_usage and total_usage:
            done_data["usage"] = self._public_usage(total_usage)
        await emit_event_local({"type": "chat:completion", "data": done_data})

        # Persist usage to chat_message.usage column for the 0.9.0+ analytics page.
        # chat:completion events are NOT persisted by the socket event emitter
        # (only status|message|replace|embeds|files|source are), so without this
        # direct DB write the analytics tab never sees our token counts.
        if include_usage and total_usage and CHATS_AVAILABLE and __metadata__:
            chat_id = __metadata__.get("chat_id")
            message_id = __metadata__.get("message_id")
            if chat_id and message_id and not str(chat_id).startswith("local:"):
                try:
                    await Chats.upsert_message_to_chat_by_id_and_message_id(
                        chat_id, message_id, {"usage": self._public_usage(total_usage)}
                    )
                except Exception as e:
                    logger.warning(f"Failed to persist usage to chat_message: {e}")

        # Non-streaming callers that passed their own `tools` in the request body
        # expect an OpenAI completion object with a real `tool_calls` array --
        # that is the contract generate_chat_completion consumers read (sub-agent
        # tools among them). Returning a string put the arguments in
        # message.content with finish_reason "stop", so those callers saw a tool
        # call as prose and gave up. OpenWebUI passes a dict return straight
        # through (functions.py), so shaping it here is enough.
        #
        # Deliberately narrow: only a non-streaming request that actually
        # produced passthrough calls takes this path. Everything else keeps
        # returning text, streaming included -- a streaming client has no way to
        # consume this object.
        passthrough_calls = request_ctx.state.tool_use.passthrough_calls
        if passthrough_calls and not body.get("stream", True):
            logger.info(
                "Returning %d passthrough tool_call(s) as an OpenAI completion object",
                len(passthrough_calls),
            )
            completion: dict[str, Any] = {
                "id": f"chatcmpl-{run_id}",
                "object": "chat.completion",
                "created": int(time.time()),
                "model": body.get("model", ""),
                "choices": [
                    {
                        "index": 0,
                        "message": {
                            "role": "assistant",
                            # Any prose Claude emitted before the call is kept,
                            # but stripped of rendered collapsibles: a tool_search
                            # round or a thinking block leaves <details> markup in
                            # the text, and this response goes to an API client or
                            # a parent agent, not to the chat renderer.
                            "content": self._sanitize_task_text(
                                request_ctx.state.tool_use.text_before_passthrough or ""
                            ),
                            "tool_calls": passthrough_calls,
                        },
                        "finish_reason": "tool_calls",
                    }
                ],
            }
            if include_usage and total_usage:
                completion["usage"] = self._public_usage(total_usage)
            # `output` is not decoration. OpenWebUI's non-streaming handler gates
            # the whole finalisation block -- chat:completion event, the
            # upsert into chat_message, title generation, outlet filters -- on
            # `content or response_output` (middleware.non_streaming_chat_response_handler).
            # A pure tool call has no prose, so content is legitimately "" and
            # every one of those steps would be skipped: the turn would vanish
            # from a saved chat instead of merely looking odd. Providing the
            # output envelope ourselves keeps persistence on the same path
            # OpenWebUI would have built for us.
            completion["output"] = [
                {
                    "type": "message",
                    "id": f"msg-{run_id}",
                    "status": "completed",
                    "role": "assistant",
                    "content": [
                        {
                            "type": "output_text",
                            "text": completion["choices"][0]["message"]["content"],
                        }
                    ],
                }
            ]
            return completion

        if self.TITO_ACTIVE.get() and not is_internal:
            self._tito_log_timing(request_ctx, total_usage or {})

        # Tito streams the reply with its usage in the SSE chunks (see
        # _tito_usage_stream); every other model keeps the plain text return.
        if (
            self.TITO_ACTIVE.get()
            and include_usage
            and total_usage
            and body.get("stream", True)
        ):
            return self._tito_usage_stream(
                final_text(), body.get("model", ""), self._public_usage(total_usage)
            )

        return final_text()

    """Everything gated on the OWUI model id ``tito``.

    All state that must survive across turns is kept lazily on the instance
    (``_tito_spend_caches``, ``_tito_soft_warned``, ``_tito_fingerprint_state``)
    rather than in ``__init__``, so the mixin does not need to touch the
    template's constructor.
    """

    TITO_MODEL_ID = "tito"

    # One Pipe object serves concurrent requests; the active flag is a ContextVar
    # for the same reason as HIDDEN_BLOCKS / SLIM_OUTPUT in pipe_template.py.
    TITO_ACTIVE: contextvars.ContextVar[bool] = contextvars.ContextVar(
        "anthropic_pipe_tito_active", default=False
    )
    # The profile (an entry of TITO_PROFILES) of the request in flight, or None.
    # Set next to TITO_ACTIVE in pipe_orchestrator. Helpers without metadata read it.
    TITO_PROFILE: contextvars.ContextVar = contextvars.ContextVar(
        "anthropic_pipe_tito_profile", default=None
    )

    # Frozen config for "tito" (SPEC section 2). Keys not present here fall
    # through to the existing valve behaviour; keys present here override it.
    TITO_CONFIG: dict = {
        "thinking": {"type": "adaptive"},
        "effort": "medium",
        "advisor": {"enabled": True, "model": "claude-opus-5-5", "max_uses": 3, "caching": "5m"},
        # Executor model-id prefix -> advisor model; wins over advisor.model when
        # the executor starts with the prefix (any claude-haiku-* gets Sonnet).
        "advisor_by_executor": {"claude-haiku-": "claude-sonnet-5-5"},
        "enable_tool_search": False,
        "hide_blocks": ["advisor", "web_search", "web_fetch"],
        "web_search_max_uses": 3,
        "web_fetch_max_uses": 2,
        "web_fetch_max_content_tokens": 8000,
        "user_location": {"city": "Fresno"},
        "cache": {"ttl": "1h", "messages_ttl": "5m", "tools_breakpoint": False, "system_breakpoints": 2},
        "show_cost": True,
        "strip_reasoning_effort": True,
        "skip_tool_search_nudge": True,
        "skip_terminal_hint": True,
        "always_strip_tool_manifest": True,
    }

    # Copied (not imported) from open-webui backend/open_webui/utils/tito.py.
    TITO_SNAPSHOT_HEADING = "NHỮNG ĐIỀU TITO NHỚ VỀ ANH"
    _TITO_ALERT_MAX = 500
    _tito_tools_alerted = False  # global mute, kept for tests; alerts are per file below
    _tito_tools_alert_paths: set = set()  # tools files already alerted in this process

    HARD_CAP_TEXT = "Tito đang nghỉ tới ngày 1 tháng sau. Dori đã biết rồi, ông không cần làm gì."
    TITO_ERROR_TEXT = "Tito đang bận một chút, ông thử lại sau vài phút nhé."
    TITO_MISSING_TOOL_TEXT = "Lịch tạm thời không dùng được, ông thử lại lát nữa nhé."

    # Per-model profiles of the Tito stack, keyed by OWUI model id. "tito" holds
    # today's values exactly. "mimi" is the same stack with its own caps, texts,
    # spend filter and tools file. A model id with no entry gets no Tito stack.
    _TITO_PROFILE_TITO: dict = {
        "id": "tito",
        "label": "Tito",
        "guard": True,            # output guard (_tito_output_guard) on
        "decide": True,           # TITO_DECIDE shadow / inject / pure_vn on
        "injects": False,         # mimi goose / bear one-turn injections (_tito_mimi_inject) off
        "intent": False,          # mimi rewrite intent gate (_tito_intent_gate) off
        "thinking": True,         # extended thinking on (TITO_CONFIG thinking)
        "hide_thinking": False,   # True: thinking rides an invisible carrier, never a <details>
        "vn_reminder_valve": "TITO_VN_REMINDER",
        "hard_cap_env": "TITO_HARD_CAP_USD",
        "hard_cap_default": 22.0,
        "soft_cap_env": "TITO_SOFT_CAP_USD",
        "soft_cap_default": 15.0,
        "spend_model": None,      # None: sum every chat message's usage (all models)
        "tools_env": "TITO_TOOLS_FILE",
        "snapshot_heading": TITO_SNAPSHOT_HEADING,
        "hard_cap_text": HARD_CAP_TEXT,
        "error_text": TITO_ERROR_TEXT,
        "missing_tool_text": TITO_MISSING_TOOL_TEXT,
    }
    TITO_PROFILES: dict = {
        "tito": _TITO_PROFILE_TITO,
        "mimi": {
            **_TITO_PROFILE_TITO,
            "id": "mimi",
            "label": "Mimi",
            # Must match OWUI backend utils/tito.py TITO_PROFILES["mimi"].
            "snapshot_heading": "NHỮNG ĐIỀU MIMI NHỚ VỀ BẠN",
            "guard": False,
            "decide": False,
            "injects": True,
            "intent": True,
            # 2026-11-26 Tony: thinking ON again at effort low (latency bench); hide_thinking keeps it invisible.
            "thinking": True,
            # 2026-11-23 Tony: "low effort, she wants fast" (Haiku 5.5, thinking off).
            "effort": "low",
            # Conduit shows <details type="reasoning"> raw, so mimi's thinking is
            # sent only as the invisible [anthropic-hidden] carrier (still replayed).
            "hide_thinking": True,
            "vn_reminder_valve": "MIMI_VN_REMINDER",
            "hard_cap_env": "MIMI_HARD_CAP_USD",
            "hard_cap_default": 10.0,
            "soft_cap_env": "MIMI_SOFT_CAP_USD",
            "soft_cap_default": 6.0,
            "spend_model": "mimi",
            "tools_env": "MIMI_TOOLS_FILE",
            "hard_cap_text": "Mimi đi nghỉ tới ngày 1 tháng sau nha bạn. Tùng biết rồi, bạn không cần làm gì hết.",
            "error_text": "Mimi đang bận xíu, bạn thử lại sau vài phút nha.",
            "missing_tool_text": "Công cụ này tạm thời chưa dùng được, bạn thử lại lát nữa nha.",
        },
    }

    @classmethod
    def _tito_profile(cls, metadata):
        """Profile dict for the OWUI model id in metadata, or None (no Tito stack).

        OWUI rewrites ``body["model"]`` to the base model id before the pipe sees
        it, so the lookup is the OWUI model id in metadata, never ``body["model"]``.
        """
        model = (metadata or {}).get("model")
        model_id = model.get("id") if isinstance(model, dict) else None
        if not isinstance(model_id, str):
            return None
        return cls.TITO_PROFILES.get(model_id)

    @classmethod
    def _is_tito(cls, metadata) -> bool:
        """True when the request is for a model with a Tito profile (tito or mimi)."""
        return cls._tito_profile(metadata) is not None

    @classmethod
    def _tito_active_profile(cls) -> dict:
        """Profile of the request in flight (``TITO_PROFILE``); tito's when none is set."""
        profile = cls.TITO_PROFILE.get()
        return profile if profile is not None else cls.TITO_PROFILES["tito"]

    @classmethod
    def _tito_profile_flag(cls, key: str) -> bool:
        """Boolean profile switch (``guard``, ``decide``) of the request in flight."""
        return bool(cls._tito_active_profile().get(key))

    @classmethod
    def _tito_label(cls) -> str:
        """Profile label for Discord alerts: "Tito" or "Mimi"."""
        return cls._tito_active_profile()["label"]

    @classmethod
    def _tito_tag(cls) -> str:
        """Log tag for [TITO]-style lines: "[TITO]" for tito, "[MIMI]" for mimi."""
        return f"[{cls._tito_label().upper()}]"

    def _tito_quiet_ui(self, metadata) -> bool:
        """True when Tito's quiet UI applies: Tito request AND the valve is on."""
        return bool(
            getattr(self.valves, "TITO_QUIET_UI", True) and self._is_tito(metadata)
        )

    async def _tito_output_guard(
        self, request_ctx, client, metadata, total_usage=None, pricing=None
    ) -> str:
        """Check Tito's visible reply with Haiku and replace it once if needed.

        Only visible prose is sent; ``<details>`` blocks, ``[anthropic-hidden-]``
        carriers and ``[](anthropic:)`` markers are re-inserted byte-for-byte.
        Never raises: any failure leaves the streamed reply exactly as it is.

        Logs exactly one INFO line per Tito run (lengths only, never reply text):
        ``outcome`` is clean | kept_ok | kept_parse | kept_safety | kept_markers |
        replaced | error. On error a ``TITO-ERR`` line with a support id follows.

        With ``total_usage`` and ``pricing`` the Haiku call's own cost is added
        to ``cost_usd`` and ``cost_breakdown_usd['guard']`` (before the usage is
        persisted); a missing usage or rate card adds nothing.
        """
        if not getattr(self.valves, "TITO_OUTPUT_GUARD", True):
            return "none"
        profile = self._tito_profile(metadata)
        if profile is None or not profile.get("guard"):
            return "none"
        timing = getattr(request_ctx, "timing", None)
        if timing is not None:
            timing["guard_t0"] = time.monotonic()

        usage_sink: list = []
        outcome = "error"
        trigger = "none"
        content = ""
        visible = ""
        rebuilt_len = 0
        try:
            content = request_ctx.text() or ""
            segments = split_visible(content)
            visible = visible_text(segments)
            found = tito_guard_trigger(visible) if visible.strip() else None
            if not found:
                outcome = "clean"
            else:
                trigger = found
                request_text, _sentinels = tito_guard_layout(segments)
                verdict, edited = await guard_verdict(client, request_text, usage_sink)
                outcome = verdict
                if verdict == "replace":
                    rebuilt = tito_guard_rebuild(segments, edited)
                    if rebuilt is None:
                        outcome = "kept_markers"
                    elif rebuilt == content:
                        outcome = "kept_ok"
                    else:
                        await request_ctx.emit_replace(rebuilt)
                        rebuilt_len = len(rebuilt)
                        outcome = "replaced"
        except Exception as exc:
            outcome = "error"
            self._tito_err("output_guard", exc)
        if total_usage is not None and pricing is not None and usage_sink:
            try:
                guard_model, guard_usage = usage_sink[0]
                guard_usd = pricing.price_call(guard_model, guard_usage)
                if guard_usd:
                    total_usage["cost_usd"] = round(total_usage.get("cost_usd", 0.0) + guard_usd, 6)
                    breakdown = dict(total_usage.get("cost_breakdown_usd") or {})
                    breakdown["guard"] = round(breakdown.get("guard", 0.0) + guard_usd, 6)
                    total_usage["cost_breakdown_usd"] = breakdown
            except Exception as exc:
                logger.debug(f"{self._tito_tag()} guard cost capture failed: %s", exc)
        logger.info(
            f"{self._tito_tag()} output guard outcome=%s trigger=%s chars=%d visible=%d rebuilt=%d",
            outcome,
            trigger,
            len(content),
            len(visible),
            rebuilt_len,
        )
        return trigger

    def _tito_config(self) -> dict:
        """Return the frozen Tito config (a shallow copy to avoid in-place edits)."""
        return dict(self.TITO_CONFIG)

    @staticmethod
    def _is_mid_conversation_system(msg) -> bool:
        """True for a mid-conversation system message.

        Accepts both the wire form produced by OWUI (top-level
        ``mid_conversation: true``) and the pipe's own emitted form
        (``role: "system"`` + ``clear_at: "next_user_message"``).
        """
        if not isinstance(msg, dict):
            return False
        return msg.get("mid_conversation") is True or (
            msg.get("role") == "system" and msg.get("clear_at") == "next_user_message"
        )

    @staticmethod
    def _tito_cap(env_name: str, default: float) -> float:
        """Read a USD cap from the environment with a default, tolerating garbage."""
        raw = (os.environ.get(env_name) or "").strip()
        if not raw:
            return default
        try:
            return float(raw)
        except (TypeError, ValueError):
            return default

    @classmethod
    def _tito_budget_decision(cls, month_spend_usd: float):
        """Pure decision function: (status, message) for a month's spend."""
        profile = cls._tito_active_profile()
        hard = cls._tito_cap(profile["hard_cap_env"], profile["hard_cap_default"])
        soft = cls._tito_cap(profile["soft_cap_env"], profile["soft_cap_default"])
        if month_spend_usd >= hard:
            return ("hard", profile["hard_cap_text"])
        if month_spend_usd >= soft:
            return ("soft", None)
        return ("ok", None)

    @staticmethod
    def _tito_pacific_utc_offset(dt) -> int:
        """UTC offset (hours) of America/Los_Angeles at ``dt``: -8 PST / -7 PDT.

        Implemented by hand (US DST rules) rather than ``zoneinfo`` so the
        compiled artifact does not depend on a system tzdata database.
        """
        from datetime import datetime as _dt, timedelta as _td, timezone as _tz

        def _nth_sunday(year: int, month: int, n: int):
            first = _dt(year, month, 1, tzinfo=_tz.utc)
            days_to_sunday = (6 - first.weekday()) % 7
            return first + _td(days=days_to_sunday + (n - 1) * 7)

        dst_start = _nth_sunday(dt.year, 3, 2) + _td(hours=10)  # 02:00 PST
        dst_end = _nth_sunday(dt.year, 11, 1) + _td(hours=9)    # 02:00 PDT
        return -7 if dst_start <= dt < dst_end else -8

    @classmethod
    def _tito_pacific_month(cls, dt) -> str:
        """Calendar month key (``YYYY-MM``) for ``dt`` in America/Los_Angeles."""
        from datetime import timedelta as _td

        offset = cls._tito_pacific_utc_offset(dt)
        return (dt + _td(hours=offset)).strftime("%Y-%m")

    @staticmethod
    def _tito_safe_err(exc, limit: int = 500) -> str:
        """Exception text for alerts: type + message truncated to ``limit``, with
        anything that looks like an API key / auth header value redacted."""
        import re as _re

        raw = f"{type(exc).__name__}: {exc}"
        raw = _re.sub(r"https?://\S+", "[url]", raw)
        raw = _re.sub(r"sk-[A-Za-z0-9_\-]{8,}", "[redacted]", raw)
        raw = _re.sub(
            r"(?i)(x-api-key|authorization|api[_-]?key|bearer)(['\"]?\s*[:=]?\s*)(?:Bearer\s+)?[^\s,'\"}]+",
            r"\1\2[redacted]",
            raw,
        )
        return raw[:limit]

    @classmethod
    def _tito_err(cls, component: str, exc) -> str:
        """Log one grep-able ``TITO-ERR <code> <component> <detail>`` line; return the code.

        Code is ``T{HHMM}-{4 hex}`` with HHMM in America/Los_Angeles. The detail
        goes through ``_tito_safe_err`` (type + message, URLs and keys redacted).
        """
        from datetime import datetime as _dt, timedelta as _td, timezone as _tz

        now = _dt.now(_tz.utc)
        local = now + _td(hours=cls._tito_pacific_utc_offset(now))
        code = f"T{local:%H%M}-{os.urandom(2).hex()}"
        logger.error("TITO-ERR %s %s %s", code, component, cls._tito_safe_err(exc, limit=200))
        return code

    @classmethod
    def _tito_split_system(cls, system):
        """N1: one system text block holding ``"\n\n" + heading`` becomes two blocks
        so each gets its own cache breakpoint. Already-split input is unchanged."""
        if not isinstance(system, list) or len(system) != 1:
            return system
        blk = system[0]
        if not isinstance(blk, dict) or blk.get("type", "text") != "text":
            return system
        text = blk.get("text")
        if not isinstance(text, str):
            return system
        # Tito's heading first (unchanged path), then any other profile heading.
        headings = [cls.TITO_SNAPSHOT_HEADING]
        for prof in cls.TITO_PROFILES.values():
            h = prof.get("snapshot_heading")
            if h and h not in headings:
                headings.append(h)
        for heading in headings:
            marker = "\n\n" + heading
            if marker not in text:
                continue
            head, _, tail = text.partition(marker)
            if not head.strip():
                return system
            first = dict(blk, text=head)
            second = dict(blk, text=heading + tail)
            return [first, second]
        return system

    @classmethod
    def _tito_frozen_tools(cls) -> list:
        """Load the frozen tools array from ``TITO_TOOLS_FILE`` (JSON list).

        Missing / unreadable / empty is loud: ERROR log + one Discord alert per
        process (the tools array is part of the cache prefix).
        """
        profile = cls._tito_active_profile()
        env_name = profile["tools_env"]
        path = (os.environ.get(env_name) or "").strip()
        if not path and env_name != "TITO_TOOLS_FILE":
            # mimi falls back to tito's tools file when MIMI_TOOLS_FILE is unset.
            env_name = "TITO_TOOLS_FILE"
            path = (os.environ.get(env_name) or "").strip()
        problem = None
        err = None
        tools: list = []
        if not path:
            problem = f"{env_name} is not set"
        else:
            try:
                with open(path, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if isinstance(data, list):
                    tools = [t for t in data if isinstance(t, dict)]
                if not tools:
                    problem = f"{env_name} {path} has no tools"
            except Exception as e:
                err = e
                problem = f"{env_name} {path} unreadable: {cls._tito_safe_err(e)}"
        if problem:
            # One TITO-ERR line per failure (the ERROR record for this turn).
            cls._tito_err("tools_file", err if err is not None else RuntimeError(problem))
            # Alert once per process and per file. _tito_tools_alerted stays a
            # global mute (tests set it); the set holds the files already alerted.
            alert_key = path or env_name
            if not cls._tito_tools_alerted and alert_key not in cls._tito_tools_alert_paths:
                cls._tito_tools_alert_paths.add(alert_key)
                cls._tito_discord_alert(f"{cls._tito_label()}: frozen tools unavailable: {problem}")
        return tools

    @classmethod
    def _strip_cache_control(cls, node):
        """Recursively drop ``cache_control`` markers (placement hints, not content)."""
        if isinstance(node, dict):
            return {
                k: cls._strip_cache_control(v)
                for k, v in node.items()
                if k != "cache_control"
            }
        if isinstance(node, list):
            return [cls._strip_cache_control(v) for v in node]
        return node

    @classmethod
    def _tito_fingerprint_shas(cls, payload: dict):
        """Return ``(sha256_tools, sha256_system)`` over the canonicalized payload."""
        def _ser(x):
            if not x:
                return ""
            return json.dumps(
                x, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str
            )

        tools = cls._strip_cache_control(payload.get("tools") or [])
        system = cls._strip_cache_control(payload.get("system") or [])
        tools_sha = hashlib.sha256(_ser(tools).encode("utf-8")).hexdigest()
        system_sha = hashlib.sha256(_ser(system).encode("utf-8")).hexdigest()
        return tools_sha, system_sha

    @classmethod
    def _tito_fingerprint(cls, payload: dict) -> str:
        """One log line summarising the outgoing payload's stable identifiers."""
        tools_sha, system_sha = cls._tito_fingerprint_shas(payload)
        model = payload.get("model", "")
        thinking = payload.get("thinking") or {}
        thinking_s = thinking.get("type", "") if isinstance(thinking, dict) else str(thinking)
        effort = payload.get("effort", "")
        if not effort:
            oc = payload.get("output_config")
            if isinstance(oc, dict):
                effort = oc.get("effort", "")
        betas = payload.get("betas") or []
        betas_csv = ",".join(betas) if isinstance(betas, list) else str(betas)
        return (
            f"sha256_tools={tools_sha} sha256_system={system_sha} "
            f"model={model} thinking={thinking_s} effort={effort} betas={betas_csv}"
        )

    @classmethod
    def _tito_missing_tool_result(cls, tool_use_id: str = "", tool_name: str = "") -> dict:
        """The ``is_error`` tool_result returned when a frozen tool has no live callable."""
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": cls._tito_active_profile()["missing_tool_text"],
            "is_error": True,
        }

    @staticmethod
    def _tito_error_code(exc, kind: str | None = None) -> str:
        """One traceable ``E<kind>-<4 hex>`` code per failure.

        Kind is the HTTP status when known, else ``TO`` (timeout), ``NET``
        (connection), ``STRM`` (in-stream error event; ``overloaded_error`` is
        529) or ``UNK``; pass ``kind`` to force it (e.g. ``TRUNC``). The code is
        cached on ``exc`` so the chat text, Discord alert and log line of one
        failure all show the same code.
        """
        cached = getattr(exc, "_tito_code", None)
        if isinstance(cached, str):
            return cached
        if not kind:
            status = getattr(exc, "status_code", None)
            names = {c.__name__ for c in type(exc).__mro__}
            if isinstance(status, int) and status > 0:
                kind = str(status)
            elif "OverloadedError" in names:
                kind = "529"
            elif "APITimeoutError" in names or isinstance(exc, TimeoutError):
                kind = "TO"
            elif "APIConnectionError" in names or isinstance(exc, ConnectionError):
                kind = "NET"
            elif str(exc).startswith("Stream Error"):
                kind = "529" if "overloaded_error" in str(exc) else "STRM"
            else:
                kind = "UNK"
        code = f"E{kind}-{secrets.token_hex(2)}"
        try:
            exc._tito_code = code
        except Exception:
            pass
        return code

    @classmethod
    def _tito_error_text(cls, exc=None, kind: str | None = None) -> str:
        """The Vietnamese line shown to the user on any Tito API error, plus
        `` (mã lỗi: <code>)`` when the failing exception is given."""
        text = cls._tito_active_profile()["error_text"]
        if exc is None:
            return text
        return f"{text} (mã lỗi: {cls._tito_error_code(exc, kind)})"

    @classmethod
    def _tito_discord_alert(cls, message: str) -> None:
        """Best-effort Discord webhook alert (fire-and-forget, never blocks/fails)."""
        webhook = (os.environ.get("TITO_DISCORD_WEBHOOK") or "").strip()
        if not webhook:
            return

        def _send():
            try:
                import json as _json
                import urllib.request as _ur

                data = _json.dumps({"content": message}).encode("utf-8")
                req = _ur.Request(
                    webhook,
                    data=data,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                _ur.urlopen(req, timeout=5)
            except Exception as e:
                cls._tito_err("discord_alert", e)

        try:
            import threading as _th

            _th.Thread(target=_send, daemon=True).start()
        except Exception:
            pass

    @staticmethod
    def _tito_chat_messages(chat) -> list:
        """Messages of a ChatModel (``.chat["history"]["messages"]``, dict keyed by id)."""
        if isinstance(chat, dict):
            body = chat.get("chat") if isinstance(chat.get("chat"), dict) else chat
        else:
            body = getattr(chat, "chat", None)
        if not isinstance(body, dict):
            return []
        msgs = (body.get("history") or {}).get("messages")
        if isinstance(msgs, dict):
            return [m for m in msgs.values() if isinstance(m, dict)]
        return []

    @classmethod
    def _tito_message_month(cls, msg, dt) -> "str | None":
        """Pacific month key for a message's timestamp, or None when absent/garbage."""
        if not isinstance(msg, dict):
            return None
        ts = msg.get("timestamp") or msg.get("created_at") or msg.get("updated_at")
        if ts is None:
            return None
        from datetime import datetime as _dt, timezone as _tz

        try:
            if isinstance(ts, datetime):
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=_tz.utc)
                return cls._tito_pacific_month(ts.astimezone(_tz.utc))
            return cls._tito_pacific_month(
                _dt.fromtimestamp(float(ts), tz=_tz.utc)
            )
        except (TypeError, ValueError, OSError, OverflowError):
            return None

    @staticmethod
    def _tito_usage_cost(msg) -> float:
        """``usage.cost_usd`` for a message, 0.0 when absent or malformed."""
        if not isinstance(msg, dict):
            return 0.0
        usage = msg.get("usage")
        if not isinstance(usage, dict):
            return 0.0
        try:
            return float(usage.get("cost_usd") or 0.0)
        except (TypeError, ValueError):
            return 0.0

    async def month_spend_usd(self, now=None) -> float:
        """Sum ``usage.cost_usd`` across all users' chats for the Pacific month of ``now``.

        Fail-open: any DB error returns 0.0 and fires a Discord alert, so the
        budget gate never blocks on a broken query. Cached for 60 seconds.
        The exact ORM/query against ``open_webui.models.chats`` is
        VERIFY-AT-RUNTIME (OWUI is not in this repo); the store point is the
        ``Chats.upsert_message_to_chat_by_id_and_message_id`` call in
        pipe_orchestrator.
        """
        if now is None:
            from datetime import datetime as _dt, timezone as _tz

            now = _dt.now(_tz.utc)

        profile = self._tito_active_profile()
        cache_key = profile["id"]
        caches = getattr(self, "_tito_spend_caches", None)
        if caches is None:
            caches = {}
            self._tito_spend_caches = caches
        cached = caches.get(cache_key)
        if cached is not None:
            value, ts = cached
            if time.time() - ts < 60:
                return value

        total = 0.0
        try:
            chats_cls = globals().get("Chats")
            if not globals().get("CHATS_AVAILABLE", False) or chats_cls is None:
                return 0.0

            month_key = self._tito_pacific_month(now)
            spend_model = profile.get("spend_model")
            chats = chats_cls.get_chats()
            if hasattr(chats, "__await__"):
                chats = await chats
            for chat in chats or []:
                for msg in self._tito_chat_messages(chat):
                    if self._tito_message_month(msg, now) != month_key:
                        continue
                    if spend_model is not None and self._tito_message_model(msg) != spend_model:
                        continue
                    total += self._tito_usage_cost(msg)
        except Exception as e:
            total = 0.0
            self._tito_err("month_spend", e)
            self._tito_discord_alert(
                f"{self._tito_label()}: month_spend_usd DB error (fail-open): {self._tito_safe_err(e)}"
            )

        caches[cache_key] = (total, time.time())
        return total

    @staticmethod
    def _tito_message_model(msg) -> str:
        """OWUI model id that wrote a chat message, or "" when unknown.

        UNKNOWN: the message shape is not verified against OWUI here. Assistant
        messages are read from top-level ``model``; ``info.model`` is the fallback.
        """
        if not isinstance(msg, dict):
            return ""
        model = msg.get("model")
        if isinstance(model, str) and model:
            return model
        info = msg.get("info")
        if isinstance(info, dict) and isinstance(info.get("model"), str):
            return info["model"]
        return ""

    @staticmethod
    def _tito_chat_owner(chat) -> tuple:
        """(chat id, owner user id) of a chat row, dict or ChatModel; None when absent."""
        if isinstance(chat, dict):
            return chat.get("id"), chat.get("user_id")
        return getattr(chat, "id", None), getattr(chat, "user_id", None)

    async def _tito_mimi_goose_due(self, chat_id, user_id) -> bool:
        """True when this user has no earlier chat with a mimi message.

        Fail closed: no Chats, a missing id or any error returns False, so the
        goose can never repeat. The current chat is skipped.
        """
        if not isinstance(chat_id, str) or not chat_id or not isinstance(user_id, str) or not user_id:
            return False
        try:
            chats_cls = globals().get("Chats")
            if not globals().get("CHATS_AVAILABLE", False) or chats_cls is None:
                return False
            chats = chats_cls.get_chats()
            if hasattr(chats, "__await__"):
                chats = await chats
            for chat in chats or []:
                cid, owner = self._tito_chat_owner(chat)
                if owner != user_id or cid == chat_id:
                    continue
                for msg in self._tito_chat_messages(chat):
                    if self._tito_message_model(msg) == "mimi":
                        return False
            return True
        except Exception as e:
            self._tito_err("mimi_goose", e)
            return False

    def _tito_mimi_bear_due(self, chat_id) -> bool:
        """Deterministic 1-in-N pick per chat (valve MIMI_BEAR_RATE; 0 = off)."""
        rate = int(getattr(self.valves, "MIMI_BEAR_RATE", 10) or 0)
        if rate <= 0 or not isinstance(chat_id, str) or not chat_id:
            return False
        return int(hashlib.sha256(chat_id.encode("utf-8")).hexdigest(), 16) % rate == 0

    async def _tito_mimi_inject(self, payload, metadata, user) -> str:
        """One-turn text for the mimi model, joined into the VN reminder slot.

        Only on the first user turn of a chat (exactly one role=="user" message).
        Goose (once per person, first mimi chat) wins over bear (1 in N chats).
        Returns "" when neither fires. Never logs the text or any id.
        """
        try:
            messages = (payload or {}).get("messages") or []
            users = [m for m in messages if isinstance(m, dict) and m.get("role") == "user"]
            if len(users) != 1:
                return ""
            chat_id = (metadata or {}).get("chat_id")
            user_id = (user or {}).get("id")
            goose_text = str(getattr(self.valves, "MIMI_GOOSE_INJECT", "") or "").strip()
            bear_text = str(getattr(self.valves, "MIMI_BEAR_INJECT", "") or "").strip()
            if goose_text and await self._tito_mimi_goose_due(chat_id, user_id):
                kind, text = "goose", goose_text
            elif bear_text and self._tito_mimi_bear_due(chat_id):
                kind, text = "bear", bear_text
            else:
                kind, text = "none", ""
            logger.info(f"{self._tito_tag()} inject=%s", kind)
            return text
        except Exception as e:
            self._tito_err("mimi_inject", e)
            return ""

    # TITO_INTENT (Mimi only): rewrite intent gate. Before the main call, one typed-decisions
    # request asks three yes/no questions about her new message (rw: wants a text written,
    # vi: clearly wants Vietnamese, ex: explicitly asks for English). Ladder, request body and
    # response shape are the same as `ow decide` in the brain scripts; first success wins.
    TITO_INTENT_OPENCODE_URL = "https://opencode.ai/inference/go/systemone/v1/systemone"
    TITO_INTENT_OPENROUTER_URL = "https://openrouter.ai/api/v1/systemone"
    # (host, model id, url); rung numbers are 1-based positions (TITO_INTENT_SKIP).
    TITO_INTENT_RUNGS = (
        ("opencode", "jev-1.14", TITO_INTENT_OPENCODE_URL),
        ("opencode", "gemini-decision-1", TITO_INTENT_OPENCODE_URL),
        ("openrouter", "typesafe/jev-1.14", TITO_INTENT_OPENROUTER_URL),
        ("openrouter", "google/gemini-decision-1", TITO_INTENT_OPENROUTER_URL),
        ("openrouter", "microsoft/microsoft-decision-1.1", TITO_INTENT_OPENROUTER_URL),
    )
    # Cloudflare answers 1010 to Python's default User-Agent.
    TITO_INTENT_UA = "curl/8.5.0"
    TITO_INTENT_CANNED = "Bạn muốn Mimi viết lại bằng tiếng Anh, hay sửa câu chữ tiếng Việt cho mượt?"
    TITO_INTENT_FOOTERS = {
        "en": "Cần bản tiếng Việt thì nói Mimi nha~",
        "vi": "Cần bản tiếng Anh thì nói Mimi nha~",
    }
    TITO_INTENT_LANG_NAMES = {"en": "English", "vi": "Vietnamese"}
    TITO_INTENT_DEFAULT_THRESHOLDS = {"rw": 0.5, "ex": 0.5, "vi": 0.65, "dialog": 0.25}
    TITO_INTENT_MAX_CHARS = 4000
    TITO_INTENT_CONTEXT = "Context: the user is Ngan, a Vietnamese woman in her 50s living in the USA. She writes Vietnamese well but cannot write English. The assistant is Mimi, her personal helper app. Mimi's answers are in Vietnamese unless she asks for a text to send to someone. When she asks Mimi to write, reply, rewrite or translate a message, it is usually for English-speaking people in the USA (doctors, pharmacy staff, landlord, employers, US friends), so the default output language is English. Only sometimes she writes to Vietnamese-speaking family or friends and wants Vietnamese. Vietnamese pronouns like anh, em, chi, co in her draft are her habit and do NOT show that the reader speaks Vietnamese. The input is the last assistant message followed by her new message."
    TITO_INTENT_QUESTIONS = {
        "rw": {"type": "noul", "instructions": TITO_INTENT_CONTEXT + " Question: in her new message, is she asking the assistant to write, rewrite, translate, polish or edit a message or text (for her to send or use)? Answer yes also when she pastes a draft and asks to 'write it for me'. Answer no for normal chat, questions, photo edits, or code."},
        "vi": {"type": "noul", "instructions": TITO_INTENT_CONTEXT + " Question: does she clearly want the resulting text to be in VIETNAMESE (she says Vietnamese, says it is for a Vietnamese speaker, or asks only to fix Vietnamese wording)? Answer no when she does not say, because the default is English."},
        "ex": {"type": "noul", "instructions": "The user is a Vietnamese woman chatting with her helper app Mimi. The input is Mimi's last message and then her new message. Question: in her NEW message, does she explicitly ask for English (words like tieng Anh, English, dich sang tieng Anh, translate to English)?"},
    }
    # Call 2: only when her previous message was the canned question above.
    TITO_INTENT_PICK_CRITERIA = {
        "en": "she wants English",
        "vi": "she wants Vietnamese wording fixed",
        "other": "she does not answer the question or asks something new",
    }
    TITO_INTENT_PICK_INSTRUCTIONS = (
        "Context: the user is a Vietnamese woman in her 50s living in the USA. She chats with Mimi, her "
        "personal helper app. Earlier she asked Mimi to write or rewrite a message, and it was not clear "
        "whether she wants the result in English or wants her Vietnamese wording polished. Mimi then asked "
        "her one question in Vietnamese: does she want Mimi to rewrite the message in English, or to fix "
        "the wording of the Vietnamese so it reads smoothly? The input is that question from Mimi, "
        "followed by her reply. Decide what her reply means."
    )
    TITO_INTENT_PICK_QUESTION = (
        "Question: which does her reply choose? Pick en if she wants the message in English (for example "
        "English, tieng Anh, dich sang tieng Anh, or a plain yes to the English option). Pick vi if she "
        "wants the Vietnamese wording fixed or polished and kept in Vietnamese. Pick other if her reply "
        "does not answer the question, or if she asks for something new."
    )

    @classmethod
    def _tito_intent_clean(cls, content) -> str:
        """Plain text of a chat message for the gate: no thinking, no <details> blocks, no carrier lines."""
        import re as _re

        if isinstance(content, list):
            content = "\n".join(
                str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text"
            )
        if not isinstance(content, str):
            return ""
        text = _re.sub(r"<details[^>]*>.*?</details>", "", content, flags=_re.S | _re.I)
        text = _re.sub(r"<think(?:ing)?>.*?</think(?:ing)?>", "", text, flags=_re.S | _re.I)
        text = _re.sub(r"<think(?:ing)?>.*\Z", "", text, flags=_re.S | _re.I)
        text = "\n".join(line for line in text.split("\n") if "[anthropic-hidden" not in line)
        return text.strip()

    def _tito_intent_on(self) -> bool:
        """True when the profile has the gate and the valve is on."""
        return self._tito_profile_flag("intent") and bool(getattr(self.valves, "TITO_INTENT_ENABLED", True))

    # Env fallbacks per rung host, tried in order when the valve is empty.
    TITO_INTENT_KEY_ENV = {
        "opencode": ("TITO_INTENT_OPENCODE_KEY", "OPENCODE_API_KEY"),
        "openrouter": ("TITO_INTENT_OPENROUTER_KEY",),
    }

    def _tito_intent_key(self, host: str) -> str:
        """Plaintext key for a rung host: the valve, else the env fallbacks, else "". Never logged."""
        try:
            key = decrypt_valve_secret(getattr(self.valves, "TITO_INTENT_" + host.upper() + "_KEY", "") or "").strip()
        except Exception:
            key = ""
        for name in self.TITO_INTENT_KEY_ENV.get(host, ()):
            if key:
                break
            key = os.environ.get(name, "").strip()
        return key

    def _tito_intent_skip(self) -> set:
        """Rung numbers in TITO_INTENT_SKIP ("1,3")."""
        raw = str(getattr(self.valves, "TITO_INTENT_SKIP", "") or "")
        return {int(x) for x in raw.replace(" ", "").split(",") if x.isdigit()}

    def _tito_intent_thresholds(self, model: str) -> dict:
        """Thresholds for the model that answered: "default", then the short id, then the full id."""
        th = dict(self.TITO_INTENT_DEFAULT_THRESHOLDS)
        try:
            table = json.loads(str(getattr(self.valves, "TITO_INTENT_THRESHOLDS", "") or "{}"))
            if not isinstance(table, dict):
                table = {}
        except Exception:
            table = {}
        for key in ("default", (model or "").rsplit("/", 1)[-1], model):
            entry = table.get(key) if key else None
            if isinstance(entry, dict):
                for name in th:
                    try:
                        th[name] = float(entry[name])
                    except Exception:
                        pass
        return th

    @classmethod
    def _tito_intent_post(cls, url: str, api_key: str, body: dict, timeout_s: float) -> dict:
        """Blocking POST of one decision request; returns the ``answers`` object. Runs in a thread."""
        import urllib.request as _ur

        req = _ur.Request(
            url,
            data=json.dumps(body).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": cls.TITO_INTENT_UA,
            },
        )
        with _ur.urlopen(req, timeout=timeout_s) as resp:
            data = json.loads(resp.read())
        answers = data["answers"]
        if not isinstance(answers, dict):
            raise ValueError("no answers object")
        return answers

    @staticmethod
    def _tito_intent_parse_noul(answers: dict, keys) -> dict:
        """{key: float in 0..1} for noul answers; raises when one is missing or out of range."""
        out = {}
        for key in keys:
            prob = float(answers[key]["noul"])
            if not 0.0 <= prob <= 1.0:
                raise ValueError("probability out of range")
            out[key] = prob
        return out

    @classmethod
    def _tito_intent_parse_pick(cls, answers: dict) -> dict:
        """{"choice": str, "p": float} for the pick answer; raises on a bad shape."""
        item = answers["pick"]
        choice = item["choice"]
        if choice not in cls.TITO_INTENT_PICK_CRITERIA:
            raise ValueError("unknown choice")
        probs = item.get("probabilities")
        prob = float(probs[choice]) if isinstance(probs, dict) and choice in probs else 1.0
        return {"choice": choice, "p": prob}

    async def _tito_intent_ask(self, state: list, questions: dict, parse):
        """Walk the rungs, first success wins. Returns (rung, model, parsed) or None. Never raises.

        Per-rung timeout TITO_INTENT_RUNG_TIMEOUT_MS, total TITO_INTENT_TOTAL_TIMEOUT_MS. A rung with
        no key, in the skip list, or that errors / times out / answers badly goes to the next one.
        """
        import asyncio as _aio

        try:
            rung_s = max(0.1, int(getattr(self.valves, "TITO_INTENT_RUNG_TIMEOUT_MS", 800) or 800) / 1000)
            total_s = max(0.1, int(getattr(self.valves, "TITO_INTENT_TOTAL_TIMEOUT_MS", 1500) or 1500) / 1000)
            skip = self._tito_intent_skip()
            t0 = time.monotonic()
            for n, (host, model, url) in enumerate(self.TITO_INTENT_RUNGS, 1):
                if n in skip:
                    continue
                key = self._tito_intent_key(host)
                if not key:
                    continue
                remaining = min(rung_s, total_s - (time.monotonic() - t0))
                if remaining <= 0.05:
                    break
                body = {"model": model, "state": state, "questions": questions}
                try:
                    answers = await _aio.wait_for(
                        _aio.to_thread(self._tito_intent_post, url, key, body, remaining), remaining
                    )
                    return n, model, parse(answers)
                except Exception:
                    # Silent on purpose: the [intent] line shows the rung that answered, or "-".
                    continue
            return None
        except Exception:
            return None

    def _tito_intent_rule(self, p_rw: float, p_vi: float, p_ex: float, model: str) -> str:
        """Locked rule: none | en | vi | dialog."""
        th = self._tito_intent_thresholds(model)
        if p_rw <= th["rw"]:
            return "none"
        if p_ex >= th["ex"]:
            return "en"
        if p_vi >= th["vi"]:
            return "vi"
        if p_vi > th["dialog"]:
            return "dialog"
        return "en"

    @staticmethod
    def _tito_intent_p(value) -> str:
        """Probability as ".94" (two digits, no leading zero); "-" when absent."""
        if value is None:
            return "-"
        text = f"{float(value):.2f}"
        return text[1:] if text.startswith("0") else text

    def _tito_intent_tag(self, lang: str, via: str, model: str, probs) -> str:
        """The per-turn block text: the <tito_intent/> line plus the short instruction."""
        attrs = f'kind="rewrite" lang="{lang}" via="{via}" model="{model}"'
        if probs:
            attrs += (
                f' p_rw="{self._tito_intent_p(probs["rw"])}" p_vi="{self._tito_intent_p(probs["vi"])}"'
                f' p_ex="{self._tito_intent_p(probs["ex"])}"'
            )
        name = self.TITO_INTENT_LANG_NAMES[lang]
        return (
            f"<tito_intent {attrs}/>\n"
            f"She asked Mimi to write or rewrite a text. Write the text she asked for in {name}. "
            f"Then add one short Vietnamese line saying what it says. "
            f"Then end with this footer: {self.TITO_INTENT_FOOTERS[lang]}"
        )

    def _tito_intent_log(self, chat_id, model, rung, probs, would: str, t0: float) -> None:
        """The one [intent] line per turn. Ids, scores and the outcome only, never message text."""
        probs = probs or {}
        logger.info(
            "[intent] chat=%s model=%s rung=%s p_rw=%s p_vi=%s p_ex=%s would=%s ms=%d",
            chat_id or "-",
            model or "-",
            rung if rung else "-",
            self._tito_intent_p(probs.get("rw")),
            self._tito_intent_p(probs.get("vi")),
            self._tito_intent_p(probs.get("ex")),
            would,
            int((time.monotonic() - t0) * 1000),
        )

    async def _tito_intent_gate(self, body: dict, metadata) -> dict:
        """Decide the language of a rewrite request before the main call. Never raises.

        Returns ``{"canned": str | None, "inject": str, "messages": list | None}``:
        ``canned`` = return this text without calling Anthropic (DIALOG); ``inject`` = text for
        the per-turn block ("" = normal Mimi); ``messages`` = replacement for ``body["messages"]``
        (dialog answer turn: her earlier message is the one to answer).
        """
        result = {"canned": None, "inject": "", "messages": None}
        t0 = time.monotonic()
        chat_id = (metadata or {}).get("chat_id")
        try:
            messages = body.get("messages") or []
            last_user = next(
                (i for i in range(len(messages) - 1, -1, -1)
                 if isinstance(messages[i], dict) and messages[i].get("role") == "user"),
                None,
            )
            text = ""
            if last_user is not None:
                text = self._tito_intent_clean(messages[last_user].get("content"))[-self.TITO_INTENT_MAX_CHARS:]
            if not text:
                self._tito_intent_log(chat_id, None, None, None, "none", t0)
                return result
            prev_idx = next(
                (i for i in range(last_user - 1, -1, -1)
                 if isinstance(messages[i], dict) and messages[i].get("role") == "assistant"),
                None,
            )
            prev = self._tito_intent_clean(messages[prev_idx].get("content")) if prev_idx is not None else ""
            if prev == self.TITO_INTENT_CANNED:
                return await self._tito_intent_pick(messages, prev_idx, text, chat_id, t0, result)
            state = []
            if prev:
                state.append({"role": "assistant", "content": prev[-self.TITO_INTENT_MAX_CHARS:]})
            state.append({"role": "user", "content": text})
            keys = ("rw", "vi", "ex")
            got = await self._tito_intent_ask(
                state, self.TITO_INTENT_QUESTIONS, lambda a: self._tito_intent_parse_noul(a, keys)
            )
            if got is None:
                self._tito_intent_log(chat_id, None, None, None, "none", t0)
                return result
            rung, model, probs = got
            would = self._tito_intent_rule(probs["rw"], probs["vi"], probs["ex"], model)
            self._tito_intent_log(chat_id, model, rung, probs, would, t0)
            if would == "dialog":
                result["canned"] = self.TITO_INTENT_CANNED
            elif would in ("en", "vi"):
                result["inject"] = self._tito_intent_tag(would, "auto", model.rsplit("/", 1)[-1], probs)
            return result
        except Exception as exc:
            self._tito_err("intent", exc)
            return {"canned": None, "inject": "", "messages": None}

    async def _tito_intent_pick(self, messages: list, canned_idx: int, reply: str, chat_id, t0: float, result: dict) -> dict:
        """Call 2: her reply to the canned question. en / vi re-runs her earlier message; else normal."""
        earlier = next(
            (i for i in range(canned_idx - 1, -1, -1)
             if isinstance(messages[i], dict) and messages[i].get("role") == "user"),
            None,
        )
        if earlier is None or not self._tito_intent_clean(messages[earlier].get("content")):
            self._tito_intent_log(chat_id, None, None, None, "pick:other", t0)
            return result
        state = [
            {"role": "assistant", "content": self.TITO_INTENT_CANNED},
            {"role": "user", "content": reply},
        ]
        questions = {
            "pick": {
                "type": "choice",
                "instructions": self.TITO_INTENT_PICK_INSTRUCTIONS,
                "question": self.TITO_INTENT_PICK_QUESTION,
                "criteria": self.TITO_INTENT_PICK_CRITERIA,
            }
        }
        got = await self._tito_intent_ask(state, questions, self._tito_intent_parse_pick)
        if got is None:
            self._tito_intent_log(chat_id, None, None, None, "pick:other", t0)
            return result
        rung, model, pick = got
        self._tito_intent_log(chat_id, model, rung, None, "pick:" + pick["choice"], t0)
        if pick["choice"] in ("en", "vi"):
            result["inject"] = self._tito_intent_tag(pick["choice"], "dialog", model.rsplit("/", 1)[-1], None)
            result["messages"] = list(messages[: earlier + 1])
        return result

    def _tito_log_fingerprint(self, payload: dict, metadata) -> None:
        """Log one fingerprint line per turn; warn + Discord on tools/system drift."""
        tools_sha, system_sha = self._tito_fingerprint_shas(payload)
        logger.info(f"{self._tito_tag()} %s", self._tito_fingerprint(payload))

        chat_id = (metadata or {}).get("chat_id")
        if not chat_id:
            return
        state = getattr(self, "_tito_fingerprint_state", None)
        if state is None:
            state = {}
            self._tito_fingerprint_state = state
        prev = state.get(chat_id)
        if prev is not None and (prev[0] != tools_sha or prev[1] != system_sha):
            logger.warning(
                f"{self._tito_tag()} tools/system changed within chat_id=%s "
                "(tools=%s system=%s)",
                chat_id,
                "changed" if prev[0] != tools_sha else "same",
                "changed" if prev[1] != system_sha else "same",
            )
            self._tito_discord_alert(
                f"{self._tito_label()}: tools/system fingerprint changed for chat_id={chat_id}"
            )
        state[chat_id] = (tools_sha, system_sha)

    def _tito_vn_reminder_apply(self, payload: dict, extra_text: str = ""):
        """Append the Tito per-turn VN reminder after the cache breakpoints.

        Called only for Tito, tool-loop iteration 1, after ``_apply_cache_control``.
        The reminder is one text block (no cache_control) appended to the last
        user message, so every breakpoint still ends before it and the cached
        prefix bytes do not change. A str content becomes a one-block list, the
        only byte change to that message; it is safe only because no breakpoint
        sits on a later message, so the case is skipped otherwise. Returns a state
        for ``_tito_vn_reminder_remove``, or None. Never logs the text.
        """
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        if _tito_cv is None or not _tito_cv.get():
            return None
        valve = self._tito_active_profile()["vn_reminder_valve"]
        text = str(getattr(self.valves, valve, "") or "").strip()
        extra = (extra_text or "").strip()
        text = "\n\n".join(part for part in (text, extra) if part)
        if not text:
            return None
        try:
            messages = payload.get("messages") or []
            target = None
            for idx in range(len(messages) - 1, -1, -1):
                msg = messages[idx]
                if isinstance(msg, dict) and msg.get("role") == "user":
                    target = idx
                    break
            if target is None:
                return None
            for later in messages[target + 1:]:
                content = later.get("content") if isinstance(later, dict) else None
                if isinstance(content, list) and any(
                    isinstance(b, dict) and "cache_control" in b for b in content
                ):
                    logger.info(f"{self._tito_tag()} vn_reminder skipped: breakpoint after last user message")
                    return None
            msg = messages[target]
            original = msg.get("content")
            if isinstance(original, str):
                content = [{"type": "text", "text": original}]
                msg["content"] = content
            elif isinstance(original, list):
                content = original
            else:
                return None
            block = {"type": "text", "text": text}
            content.append(block)
            logger.info(f"{self._tito_tag()} vn_reminder chars=%d", len(text))
            return {"block": block, "original": original}
        except Exception as exc:
            self._tito_err("vn_reminder", exc)
            return None

    @staticmethod
    def _tito_vn_reminder_remove(payload: dict, state) -> None:
        """Drop the reminder block (found by identity) and restore a str content."""
        if not state:
            return
        for msg in payload.get("messages") or []:
            content = msg.get("content") if isinstance(msg, dict) else None
            if not isinstance(content, list):
                continue
            for i, block in enumerate(content):
                if block is state["block"]:
                    del content[i]
                    if isinstance(state["original"], str):
                        msg["content"] = state["original"]
                    return

    # TITO_DECIDE (shadow mode): MSD-1 yes/no flags per turn, logged only.
    # TITO_DECIDE_FLAGS are input flags (scored in parallel on the last user message);
    # TITO_DECIDE_OUT_FLAGS is the output check on Tito's visible reply.
    TITO_DECIDE_URL = "https://openrouter.ai/api/alpha/decisions"
    # Main model first; the fallback is asked only when the main call fails, within the same budget.
    TITO_DECIDE_MODEL = "~typesafe/jev-latest"
    TITO_DECIDE_FALLBACK_MODEL = "microsoft/microsoft-decision-1.1-20261117"
    # Every question carries an "instructions" field (some decision models reject questions without it).
    TITO_DECIDE_IN_INSTRUCTIONS = "The state is one chat message, in Vietnamese, from an elderly Vietnamese immigrant dad in Fresno to a friendly chat companion. Judge the message as written."
    TITO_DECIDE_OUT_INSTRUCTIONS = "The state is one reply, in Vietnamese, from a friendly chat companion to an elderly Vietnamese immigrant dad. Judge the reply as written."
    TITO_DECIDE_FLAGS = {
        "smart_consumer": {
            "question": "Is the dad weighing a purchase, a sale, a price, a seller, a used item, or money paperwork (an official letter, a title, a bill), where a fair price range, the one or two things worth checking, or facts a seller might leave out would help him?",
            "criteria": {"yes": "A buying, selling, price or money-paperwork situation",
                         "no": "No purchase, price, seller or money paperwork involved"},
        },
        "needs_search": {
            "question": "Does a good reply need anything LOCAL (Fresno, his bus, his job, nearby places or events), RECENT (prices, news, rules that change), or beyond common knowledge, so a quick web search would make it better?",
            "criteria": {"yes": "A web search would improve the reply",
                         "no": "The reply works fine from general knowledge or feelings alone"},
        },
        "casual_chat": {
            "instructions": "The state is one chat message, in Vietnamese, from an elderly Vietnamese immigrant dad in Fresno to a friendly chat companion. Read it literally: if a very literal listener would answer it directly with a fact, it is a real question; if they would think 'why are you telling me this?', it invites open conversation. A remark about news he read, even with 'is it true?', is usually a morning-coffee chat, not a lookup.",
            "question": "SCENARIO: An elderly Vietnamese immigrant in Fresno chats with a companion AI about daily life, family, memories, feelings, and news he has read. Given the scenario and the current message, is the user seeking casual, open-ended, or exploratory conversation?",
            "criteria": {"yes": "Affirmative remark or open statement inviting talk, not a quiz a literal listener would answer.",
                         "no": "Asks for a fact, definition, price, place, or time that a literal listener answers directly."},
        },
    }
    # Output check: is Tito's visible reply fully natural Vietnamese? No regex fallback.
    TITO_DECIDE_OUT_FLAGS = {
        "pure_vn": {
            "question": "Is this reply written fully in natural everyday Vietnamese? English is fine only for names, brands, model names, short terms like title or smog, and URLs. Whole English sentences or English quotes make it NOT pure.",
            "criteria": {"yes": "Fully natural Vietnamese apart from names, brands and short terms",
                         "no": "Contains English sentences or quotes, or reads like a translation"},
        },
    }
    # Regex fallback per flag (Vietnamese keywords, case-insensitive, NFC text).
    # casual_chat has no regex fallback: on MSD failure it gets no score (src=none).
    TITO_DECIDE_REGEX = {
        "smart_consumer": r"\b(giá|đô|bán|mua|title|tiền|thuế|IRS|marketplace)\b",
        "needs_search": r"\b(bao nhiêu|ở đâu|mới|bây giờ|Fresno|tin)\b",
    }
    # INJECT mode (valve TITO_DECIDE_INJECT): MSD-scored flags at or above these
    # thresholds add one line to the per-turn block. casual_chat always adds one
    # of two lines (chat or question), split at its threshold.
    TITO_DECIDE_INJECT_MIN = {"smart_consumer": 0.5, "needs_search": 0.25}
    TITO_DECIDE_INJECT_LINES = {
        "smart_consumer": "anh is weighing a purchase. Tito is the friend who knows prices: a fair range first, the one or two things worth checking, and an English line anh can say to bargain, laid out so anh can scan it on his phone, in everyday words. The choice stays anh's.",
        "needs_search": "anh's question touches something local, recent, or past what everyone already knows. Tito looks it up first, then talks like someone who just checked.",
        "casual_chat":"anh is sharing about his day. A good friend hears the specific thing anh said and echoes it back warmly, sometimes with a gentle guess at how it felt (\"chắc anh cũng…\"), brings in what anh shared before, stays curious about one detail (a place, a smell, a meal, a person), and asks one easy question about it. Half-answers are fine. When anh brings up the old days, the friend walks there with him, then back to today.",
    }
    TITO_DECIDE_CASUAL_NO_LINE = "anh is asking about something he wants to know."
    # Log line order and short names: sc=smart_consumer, search=needs_search, casual=casual_chat.
    TITO_DECIDE_LOG_NAMES = (
        ("smart_consumer", "sc"),
        ("needs_search", "search"),
        ("casual_chat", "casual"),
    )

    def _tito_decide_key(self) -> str:
        """Plaintext TITO_DECIDE_KEY: the valve, else env TITO_DECIDE_KEY, else "". Never logged."""
        try:
            raw = getattr(self.valves, "TITO_DECIDE_KEY", "") or ""
            key = decrypt_valve_secret(raw).strip()
        except Exception:
            key = ""
        return key or os.environ.get("TITO_DECIDE_KEY", "").strip()

    def _tito_decide_enabled(self) -> bool:
        """True when the valve is on and a key is configured."""
        return (
            self._tito_profile_flag("decide")
            and bool(getattr(self.valves, "TITO_DECIDE", False))
            and bool(self._tito_decide_key())
        )

    def _tito_decide_models(self) -> tuple:
        """(main, fallback) decide model ids from the valves; empty valve = class default."""
        main = (getattr(self.valves, "TITO_DECIDE_MODEL", "") or "").strip() or self.TITO_DECIDE_MODEL
        fallback = (
            (getattr(self.valves, "TITO_DECIDE_FALLBACK_MODEL", "") or "").strip()
            or self.TITO_DECIDE_FALLBACK_MODEL
        )
        return main, fallback

    @classmethod
    def _tito_decide_post(cls, api_key: str, text: str, flag: str, timeout_s: float, model: str) -> float:
        """Blocking decide call for one flag on ``model``; returns probabilities.yes. Runs in a thread."""
        import json as _json
        import urllib.request as _ur

        spec = {**cls.TITO_DECIDE_FLAGS, **cls.TITO_DECIDE_OUT_FLAGS}
        instructions = (
            cls.TITO_DECIDE_OUT_INSTRUCTIONS if flag in cls.TITO_DECIDE_OUT_FLAGS
            else cls.TITO_DECIDE_IN_INSTRUCTIONS
        )
        body = {
            "model": model,
            "state": text,
            "questions": {flag: {"type": "choice", "instructions": instructions, **spec[flag]}},
        }
        req = _ur.Request(
            cls.TITO_DECIDE_URL,
            data=_json.dumps(body).encode("utf-8"),
            method="POST",
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json",
            },
        )
        with _ur.urlopen(req, timeout=timeout_s) as resp:
            data = _json.loads(resp.read())
        prob = float(data["answers"][flag]["probabilities"]["yes"])
        if not 0.0 <= prob <= 1.0:
            raise ValueError("probability out of range")
        return prob

    @classmethod
    def _tito_decide_regex(cls, text: str, flag: str) -> float:
        """Regex fallback score for one flag: 1.0 on a keyword hit, else 0.0."""
        import re as _re
        import unicodedata as _ud

        norm = _ud.normalize("NFC", text or "")
        return 1.0 if _re.search(cls.TITO_DECIDE_REGEX[flag], norm, _re.IGNORECASE) else 0.0

    @classmethod
    def _tito_decide_fallback(cls, text: str, flag: str) -> dict:
        """Score for a flag whose MSD calls all failed. casual_chat gets no score (src=none)."""
        if flag == "casual_chat":
            return {"p": 0.0, "src": "none"}
        return {"p": cls._tito_decide_regex(text, flag), "src": "regex"}

    async def _tito_decide_ask(self, key: str, text: str, flag: str, timeout_s: float):
        """Ask Jev (main), then MSD-1 (fallback) if Jev failed, within one ``timeout_s`` budget.

        Returns ``{"p": float, "src": "jev" | "msd"}`` or None when both fail or time runs out.
        Never raises.
        """
        import asyncio as _aio

        try:
            main, fallback = self._tito_decide_models()
            t0 = time.monotonic()
            for model, src in ((main, "jev"), (fallback, "msd")):
                remaining = timeout_s - (time.monotonic() - t0)
                if remaining <= 0:
                    break
                try:
                    prob = await _aio.wait_for(
                        _aio.to_thread(self._tito_decide_post, key, text, flag, remaining, model),
                        remaining,
                    )
                    return {"p": prob, "src": src}
                except Exception:
                    # Silent on purpose: the decide line shows the source that answered, or regex/none.
                    continue
            return None
        except Exception:
            return None

    async def _tito_decide_shadow(self, text: str):
        """Score the input flags for ``text``. Never raises.

        Each flag asks Jev, then MSD-1, concurrently with the per-flag budget
        TITO_DECIDE_TIMEOUT_MS; a flag that fails or times out falls back to the
        regex (casual_chat: none). Returns ``{flag: {"p": float, "src": "jev" | "msd" | "regex" | "none"}}``
        or None on an unexpected failure.
        """
        import asyncio as _aio

        try:
            timeout_s = max(0.1, int(getattr(self.valves, "TITO_DECIDE_TIMEOUT_MS", 1500) or 1500) / 1000)
            key = self._tito_decide_key()
            results: dict = {}

            async def one(flag: str) -> None:
                got = await self._tito_decide_ask(key, text, flag, timeout_s) if key else None
                results[flag] = got or self._tito_decide_fallback(text, flag)

            tasks = [_aio.ensure_future(one(flag)) for flag in self.TITO_DECIDE_FLAGS]
            try:
                await _aio.wait(tasks, timeout=timeout_s)
            finally:
                for task in tasks:
                    if not task.done():
                        task.cancel()
            out = {}
            for flag in self.TITO_DECIDE_FLAGS:
                out[flag] = results.get(flag) or self._tito_decide_fallback(text, flag)
            return out
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide failed err=%s", type(exc).__name__)
            return None

    @staticmethod
    def _tito_decide_last_user_text(payload: dict) -> str:
        """Plain text of the last user message in an outgoing payload, or ""."""
        messages = (payload or {}).get("messages") or []
        for msg in reversed(messages):
            if not isinstance(msg, dict) or msg.get("role") != "user":
                continue
            content = msg.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(
                    str(b.get("text", ""))
                    for b in content
                    if isinstance(b, dict) and b.get("type") == "text"
                )
            return ""
        return ""

    def _tito_decide_start(self, payload: dict):
        """Start the shadow decide task for this turn. Returns (task, t0) or None.

        Called before the main stream starts so the calls run in parallel with it.
        Never raises.
        """
        import asyncio as _aio

        try:
            if not self._tito_decide_enabled():
                return None
            text = self._tito_decide_last_user_text(payload)
            if not text.strip():
                return None
            return (_aio.ensure_future(self._tito_decide_shadow(text)), time.monotonic())
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide start failed err=%s", type(exc).__name__)
            return None

    async def _tito_decide_collect(self, state) -> None:
        """Await the decide task (bounded) and log the single [TITO] decide line.

        Logs scores and sources only, never text or the key. Never raises.
        """
        import asyncio as _aio

        try:
            task, t0 = state
            timeout_s = max(0.1, int(getattr(self.valves, "TITO_DECIDE_TIMEOUT_MS", 1500) or 1500) / 1000)
            try:
                result = await _aio.wait_for(task, timeout_s)
            except _aio.TimeoutError:
                task.cancel()
                ms = int((time.monotonic() - t0) * 1000)
                logger.info(f"{self._tito_tag()} decide outcome=timeout ms=%d", ms)
                return
            ms = int((time.monotonic() - t0) * 1000)
            self._tito_decide_log(result, ms)
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide collect failed err=%s", type(exc).__name__)

    def _tito_decide_log(self, result, ms: int) -> None:
        """The one [TITO] decide line (input flags). Scores and sources only. Never raises."""
        if not result:
            logger.info(f"{self._tito_tag()} decide outcome=none ms=%d", ms)
            return
        parts = []
        for flag, short in self.TITO_DECIDE_LOG_NAMES:
            item = result.get(flag) or {}
            parts.append(f"{short}={float(item.get('p', 0.0)):.2f}({item.get('src', 'regex')})")
        logger.info(f"{self._tito_tag()} decide %s ms=%d", " ".join(parts), ms)

    def _tito_decide_timeout_s(self) -> float:
        return max(0.1, int(getattr(self.valves, "TITO_DECIDE_TIMEOUT_MS", 1500) or 1500) / 1000)

    def _tito_decide_inject_on(self) -> bool:
        """True when TITO_DECIDE_INJECT is on and the decide shadow is enabled."""
        return bool(getattr(self.valves, "TITO_DECIDE_INJECT", False)) and self._tito_decide_enabled()

    async def _tito_decide_inject(self, state) -> str:
        """INJECT mode: await the input decide before the main call; return the block text or "".

        Only model scores (src jev or msd) count: a regex fallback or a timeout gives
        no lines, so the reply proceeds unchanged. Logs flag names only. Never raises.
        """
        import asyncio as _aio

        try:
            task, t0 = state
            try:
                result = await _aio.wait_for(task, self._tito_decide_timeout_s())
            except _aio.TimeoutError:
                task.cancel()
                logger.info(f"{self._tito_tag()} decide_inject outcome=timeout")
                return ""
            self._tito_decide_log(result, int((time.monotonic() - t0) * 1000))
            if not result:
                return ""
            lines, names = [], []
            for flag in self.TITO_DECIDE_FLAGS:
                item = result.get(flag) or {}
                if item.get("src") not in ("jev", "msd"):
                    continue
                prob = float(item.get("p", 0.0))
                if flag == "casual_chat":
                    line = (self.TITO_DECIDE_INJECT_LINES[flag] if prob >= 0.5
                            else self.TITO_DECIDE_CASUAL_NO_LINE)
                elif prob >= self.TITO_DECIDE_INJECT_MIN[flag]:
                    line = self.TITO_DECIDE_INJECT_LINES[flag]
                else:
                    continue
                lines.append(line)
                names.append(flag)
            logger.info(f"{self._tito_tag()} decide_inject flags=%s", ",".join(names) or "none")
            return "\n\n".join(lines)
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide_inject failed err=%s", type(exc).__name__)
            return ""

    def _tito_decide_out_start(self, request_ctx, metadata):
        """Start the pure_vn check on Tito's visible reply. Returns (task, t0) or None.

        Called right before the output guard, so both see the same pre-edit reply.
        Never raises.
        """
        import asyncio as _aio

        try:
            if not self._tito_decide_enabled() or not self._is_tito(metadata):
                return None
            visible = visible_text(split_visible(request_ctx.text() or ""))
            if not visible.strip():
                return None
            return (_aio.ensure_future(self._tito_decide_out_call(visible)), time.monotonic())
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide_out start failed err=%s", type(exc).__name__)
            return None

    async def _tito_decide_out_call(self, text: str):
        """pure_vn check (Jev, then MSD-1); returns {"p", "src"} or None. Never raises."""
        try:
            key = self._tito_decide_key()
            if not key:
                return None
            return await self._tito_decide_ask(key, text, "pure_vn", self._tito_decide_timeout_s())
        except Exception:
            return None

    async def _tito_decide_out_collect(self, state, guard_trigger: str) -> None:
        """Await the pure_vn check, bounded from its start, and log one decide_out line.

        Logs the score, source and guard trigger only (never text or the key).
        A failure or timeout logs src=none. Never raises.
        """
        import asyncio as _aio

        try:
            task, t0 = state
            remaining = max(0.001, self._tito_decide_timeout_s() - (time.monotonic() - t0))
            got = None
            try:
                got = await _aio.wait_for(task, remaining)
            except _aio.TimeoutError:
                task.cancel()
            except Exception:
                got = None
            ms = int((time.monotonic() - t0) * 1000)
            if got:
                part = f"pure_vn={float(got['p']):.2f}({got['src']})"
            else:
                part = "pure_vn=-(none)"
            logger.info(f"{self._tito_tag()} decide_out %s guard_trigger=%s ms=%d", part, guard_trigger, ms)
        except Exception as exc:
            logger.info(f"{self._tito_tag()} decide_out collect failed err=%s", type(exc).__name__)

    def _tito_shrink_images(self, payload: dict) -> dict:
        """Return a payload whose oversized base64 images are downscaled.

        Called only for Tito with ``TITO_IMAGE_MAX_PX`` > 0. Blocks are replaced
        in new lists and dicts, so the caller's payload is not mutated. An image
        that cannot be processed is kept as it was; the WARNING names only the
        exception type.
        """
        max_px = int(getattr(self.valves, "TITO_IMAGE_MAX_PX", 0) or 0)
        if max_px <= 0:
            return payload
        try:
            import base64
            import io

            from PIL import Image
        except Exception as exc:
            self._tito_err("image_shrink", exc)
            return payload

        def shrink(block: dict) -> dict:
            source = block.get("source")
            if not isinstance(source, dict) or source.get("type") != "base64":
                return block
            data = source.get("data")
            if not isinstance(data, str):
                return block
            try:
                with Image.open(io.BytesIO(base64.b64decode(data))) as im:
                    width, height = im.size
                    if max(width, height) <= max_px:
                        return block
                    im.load()
                    has_alpha = im.mode in ("RGBA", "LA") or (
                        im.mode == "P" and "transparency" in im.info
                    )
                    scale = max_px / max(width, height)
                    resized = im.resize(
                        (max(1, round(width * scale)), max(1, round(height * scale))),
                        Image.LANCZOS,
                    )
                out = io.BytesIO()
                if has_alpha:
                    resized.save(out, format="PNG", optimize=True)
                    media_type = "image/png"
                else:
                    if resized.mode not in ("RGB", "L"):
                        resized = resized.convert("RGB")
                    resized.save(out, format="JPEG", quality=85)
                    media_type = "image/jpeg"
                new_source = {
                    **source,
                    "media_type": media_type,
                    "data": base64.b64encode(out.getvalue()).decode("ascii"),
                }
                return {**block, "source": new_source}
            except Exception as exc:
                self._tito_err("image_shrink", exc)
                return block

        def walk(blocks: list) -> list:
            result = []
            for block in blocks:
                if isinstance(block, dict):
                    if block.get("type") == "image":
                        block = shrink(block)
                    elif isinstance(block.get("content"), list):
                        block = {**block, "content": walk(block["content"])}
                result.append(block)
            return result

        messages = []
        for message in payload.get("messages") or []:
            if isinstance(message, dict) and isinstance(message.get("content"), list):
                message = {**message, "content": walk(message["content"])}
            messages.append(message)
        return {**payload, "messages": messages}

    @staticmethod
    def _tito_count_images(request_ctx, payload: dict) -> None:
        """Record image block count and decoded bytes of the outgoing request.

        Numbers only. Base64 size is computed from the string length, so no
        image is decoded. URL-sourced images count as blocks with 0 bytes.
        """
        count = 0
        total = 0

        def walk(blocks) -> None:
            nonlocal count, total
            for block in blocks or []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "image":
                    count += 1
                    source = block.get("source") or {}
                    data = source.get("data") if isinstance(source, dict) else None
                    if isinstance(data, str):
                        pad = len(data) - len(data.rstrip("="))
                        total += len(data) * 3 // 4 - pad
                elif isinstance(block.get("content"), list):
                    walk(block["content"])

        for message in (payload or {}).get("messages") or []:
            if isinstance(message, dict) and isinstance(message.get("content"), list):
                walk(message["content"])
        request_ctx.timing["images"] = count
        request_ctx.timing["image_bytes"] = total

    def _tito_log_timing(self, request_ctx, usage: dict) -> None:
        """One INFO line per Tito turn: timings and token counts, no content."""
        timing = request_ctx.timing
        t0 = timing.get("t0")
        if t0 is None:
            return
        now = time.monotonic()

        def ms(key: str, end: float | None = None) -> int:
            value = timing.get(key)
            return 0 if value is None else round(((end if end is not None else value) - t0) * 1000)

        logger.info(
            f"{self._tito_tag()} timing ttfb_ms=%d first_text_ms=%d stream_ms=%d guard_ms=%d total_ms=%d "
            "in=%d out=%d cache_read=%d cache_write=%d images=%d image_bytes=%d",
            ms("ttfb"),
            ms("first_text"),
            round(timing.get("stream", 0.0) * 1000),
            round(timing.get("guard", 0.0) * 1000),
            ms("t0", now),
            usage.get("input_tokens", 0),
            usage.get("output_tokens", 0),
            usage.get("cache_read_input_tokens", 0),
            usage.get("cache_creation_input_tokens", 0),
            timing.get("images", 0),
            timing.get("image_bytes", 0),
        )

    @staticmethod
    def _tito_usage_stream(text: str, model: str, usage: dict):
        """Stream a finished Tito reply so OpenWebUI's middleware sees its usage.

        The middleware persists ``message.usage`` from the ``usage`` key of the
        SSE chunks it reads from the pipe (``utils/middleware.py``, the chunk loop
        that merges ``data['usage']`` into ``current_usage``). A plain ``str``
        return carries no usage, so the middleware's final save wrote
        ``{"incomplete": true}`` over the direct DB write made by the pipe. This
        yields the same content chunk a ``str`` return would, then one empty-
        choices chunk carrying the final usage; OpenWebUI appends its own finish
        chunk after it.
        """

        async def _chunks():
            if text:
                yield {
                    "object": "chat.completion.chunk",
                    "model": model,
                    "choices": [{"index": 0, "delta": {"content": text}, "finish_reason": None}],
                }
            yield {"object": "chat.completion.chunk", "model": model, "choices": [], "usage": usage}

        return _chunks()

    # END GENERATED SECTION: anthropic_pipe.pipe_method_groups




    # =========================================================================
    # PDF & FILE HANDLING
    # =========================================================================



    # =========================================================================
    # RAG (RETRIEVAL-AUGMENTED GENERATION) HANDLING
    # =========================================================================




    # =========================================================================
    # FILES API (UPLOAD, DOWNLOAD, DEDUPLICATION)
    # =========================================================================



    # =========================================================================
    # CACHE CONTROL
    # =========================================================================














    # =========================================================================
    # PAYLOAD BUILDING & MESSAGE/TOOL CONVERSION
    # =========================================================================

    async def _create_payload(
        self,
        body: Dict,
        __metadata__: dict[str, Any],
        __user__: Dict[str, Any],
        __tools__: Optional[Dict[str, Dict[str, Any]]],
        __event_emitter__: Callable[[Dict[str, Any]], Awaitable[None]],
        __files__: Optional[List[Dict[str, Any]]] = None,
    ) -> tuple[dict, dict, List[str]]:
        """Build the Anthropic request payload and headers from the incoming request."""
        return await create_request_payload(
            self, body, __metadata__, __user__, __tools__, __event_emitter__, __files__
        )










    # =========================================================================
    # MAIN ENTRY POINT
    # =========================================================================


    # =========================================================================
    # TASK MODEL (TITLE, TAGS, FOLLOW-UPS)
    # =========================================================================



    # =========================================================================
    # ERROR HANDLING
    # =========================================================================


    # =========================================================================
    # TEXT PROCESSING & MEMORY EXTRACTION
    # =========================================================================


    # =========================================================================
    # CITATIONS & EVENT EMISSION
    # =========================================================================



    # =========================================================================
    # SDK MESSAGE CONVERSION HELPER
    # Converts SDK BetaMessage content blocks to API-compatible dicts
    # =========================================================================
    # CRITICAL: All blocks must be preserved to maintain thinking block positions.
    # The SDK (and Anthropic's tool runner) keeps ALL blocks as-is when sending
    # assistant content back during tool loops. Stripping server_tool_use or
    # *_tool_result shifts thinking block indices, causing:
    #   "thinking blocks cannot be modified"
    # Only strip truly structural meta-events (context_cleared).
    # Compaction blocks MUST be preserved — the API uses them to drop prior context.
    #
    # Thinking + redacted_thinking get strict key sanitization to prevent
    # cache_control or other extra fields from causing API errors.

    # Block types that must be strictly sanitized (extra keys cause API errors)
    _SANITIZE_BLOCK_KEYS = {
        "thinking": {"type", "thinking", "signature"},  # signature MUST be preserved exactly
        "redacted_thinking": {"type", "data"},           # opaque data, pass through unchanged
    }

    # Block types to skip entirely (structural meta-events)
    _SKIP_BLOCK_TYPES = frozenset({"context_cleared"})


    # =========================================================================
    # IMMEDIATE BLOCK FORMATTING HELPERS
    # These format individual blocks immediately when they finish streaming
    # =========================================================================



    # =========================================================================
    # SKILLS VALIDATION AND CONTAINER BUILDING
    # =========================================================================


    # =========================================================================
    # METADATA PERSISTENCE SYSTEM
    # Stores metadata in empty markdown links that OpenWebUI doesn't render
    #
    # NEW COMPACT FORMAT for message-level file tracking:
    # [](anthropic:m=1:fid1,fid2|3:fid3;p=1:pid1|2:pid2;c=container_xyz;u=file.csv:aid1,doc.pdf:aid2)
    #
    # Keys:
    #   m = Files API: msg_idx:file_id,file_id|msg_idx:file_id
    #   p = Native PDFs: msg_idx:openwebui_id,openwebui_id|msg_idx:openwebui_id
    #   c = Container ID (single, reused across conversation)
    #   u = Uploaded file mapping: filename:anthropic_id,filename:anthropic_id
    #
    # CRITICAL: Only the LAST assistant message persists between requests.
    # We must accumulate ALL state in EVERY response.
    # =========================================================================

    METADATA_PATTERN = re.compile(r"\[\]\(anthropic:([^)]+)\)")
