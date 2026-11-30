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

logging.getLogger("anthropic").setLevel(logging.INFO)

PATTERN_USER_CONTEXT = re.compile(r"\nUser Context:\n(.*)$", flags=re.DOTALL)

PATTERN_MEMORY_CONTEXT = re.compile(
    r"<memory_context>(.*?)</memory_context>", flags=re.DOTALL
)

MEMORY_CONTEXT_APPENDIX_HEADER = (
    "\n\n---\n**IMPORTANT:** The following is NOT part of the user's message, "
    "but context from a memory system to help answer the user's questions:\n\n"
)

PATTERN_EMPTY_CONTEXT = re.compile(r"<context>\s*</context>", flags=re.DOTALL)

PATTERN_SOURCE_TAGS = re.compile(r"<source[^>]*>.*?</source>", flags=re.DOTALL)

PATTERN_RAG_MESSAGE = re.compile(r"### Task:.*?<context>.*?</context>", re.DOTALL)

PATTERN_TOOL_CALLS_DETAILS = re.compile(
    r'\n?<details type="tool_calls"(?![^>]*data-payload-b64=)[^>]*>.*?</details>\n?',
    flags=re.DOTALL,
)

PATTERN_TOOL_CALLS_BLOCK = re.compile(
    r'\n?<details type="tool_calls"(?![^>]*data-payload-b64=)([^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)
PATTERN_TOOL_CALLS_ATTRS = re.compile(r'(\w+)="([^"]*)"')

PATTERN_REASONING_BLOCK = re.compile(
    r'\n?<details type="reasoning"([^>]*)>\s*<summary>[^<]*</summary>\s*(.*?)\s*</details>\n?',
    flags=re.DOTALL,
)

PATTERN_REASONING_QUOTED_LINE = re.compile(r'^>\s?', flags=re.MULTILINE)

PATTERN_SERVER_TOOL_USE_BLOCK = re.compile(
    r'\n?<details type="tool_calls"([^>]*?data-block-kind="server_tool_use"[^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)
PATTERN_SERVER_TOOL_RESULT_BLOCK = re.compile(
    r'\n?<details type="tool_calls"([^>]*?data-block-kind="server_tool_result"[^>]*)>.*?</details>\n?',
    flags=re.DOTALL,
)

PATTERN_DATA_ATTR = re.compile(r'data-([\w-]+)="([^"]*)"')

PATTERN_HIDDEN_BLOCK = re.compile(
    r"^[ ]{0,3}\[anthropic-hidden[^\]]*\]:[ ]*#([A-Za-z0-9+/=]+)[ ]*$\n?",
    flags=re.MULTILINE,
)

HIDDEN_BLOCKS: contextvars.ContextVar[frozenset] = contextvars.ContextVar(
    "anthropic_pipe_hidden_blocks", default=frozenset()
)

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

    "kb_exec",
    "display_file", "get_process_status", "glob_search", "grep_search",
    "kill_process", "list_files", "list_processes", "read_file",
    "replace_file_content", "run_command", "send_process_input",
    "write_file",
]

DEFAULT_TOOL_SEARCH_EXCLUDE_TOOLS = (
    ANTHROPIC_SERVER_TOOL_NAMES + OPENWEBUI_BUILTIN_TOOL_NAMES
)

OWUI_SEARCH_TOOL_NAME = "search_tools"
OWUI_CALL_TOOL_NAME = "call_tool"
OWUI_TOOL_MANIFEST_RE = re.compile(r"\n?<available_tools>\n.*?</available_tools>", re.DOTALL)

def normalize_tool_name_list(value: Any) -> set[str]:
    if value is None:
        return set()
    items = value if isinstance(value, (list, tuple, set)) else [value]
    return {
        name.strip()
        for item in items
        for name in str(item).split(",")
        if name.strip()
    }

SLIM_OUTPUT: contextvars.ContextVar[bool] = contextvars.ContextVar(
    "anthropic_pipe_slim_output", default=False
)

TOOL_APPROVAL: contextvars.ContextVar[tuple] = contextvars.ContextVar(
    "anthropic_pipe_tool_approval", default=("full", None)
)

PATTERN_CODE_INTERPRETER_DETAILS = re.compile(
    r'\n?<details type="code_interpreter"[^>]*>.*?</details>\n?',
    flags=re.DOTALL,
)

PATTERN_CACHE_TRACE_DETAILS = re.compile(
    r'\n*<details type="cache-trace"[^>]*>.*?</details>\n*',
    flags=re.DOTALL,
)

PATTERN_COMPACTION_DETAILS = re.compile(
    r'<details type="compaction"[^>]*>\s*<summary>[^<]*</summary>\s*(.*?)\s*</details>',
    flags=re.DOTALL,
)

PATTERN_TOOL_RESULT_DATA_IMAGE = re.compile(
    r"data:image/(?P<mime>jpeg|png|gif|webp);base64,(?P<data>[A-Za-z0-9+/]+=*)"
)

PATTERN_ANY_DETAILS = re.compile(r"\n?<details[^>]*>.*?</details>\n?", flags=re.DOTALL)
PATTERN_INLINE_METADATA_MARKER = re.compile(r"[ ]?\[\]\(anthropic:[^)]*\)[ ]?")

PATTERN_TRAILING_SPACES = re.compile(r"[ \t]+$", flags=re.MULTILINE)
PATTERN_EXCESS_BLANK_LINES = re.compile(r"\n{3,}")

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
    try:
        parts = tuple(int(p) for p in str(OPENWEBUI_VERSION).split("-")[0].split(".")[:3])
    except ValueError:
        return False
    return parts < target

try:
    from open_webui.models.models import Models, ModelForm

    MODELS_AVAILABLE = True
except ImportError:
    Models = None
    ModelForm = None
    MODELS_AVAILABLE = False

try:
    from open_webui.env import ENABLE_VALVE_ENCRYPTION as OPENWEBUI_ENCRYPTS_VALVES
except Exception:
    OPENWEBUI_ENCRYPTS_VALVES = False

def _valve_encryption_key() -> Optional[bytes]:
    if not VALVE_ENCRYPTION_AVAILABLE:
        return None
    secret = os.environ.get("WEBUI_SECRET_KEY", "").strip()
    if not secret:
        return None

    if len(secret) == 44:
        try:
            Fernet(secret.encode())
            return secret.encode()
        except Exception:
            pass
    return base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())

def encrypt_valve_secret(value: str) -> str:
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

    @classmethod
    def _validate(cls, value: Any) -> "EncryptedStr":
        return cls(encrypt_valve_secret(str(value or "")))

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        return core_schema.no_info_after_validator_function(
            cls._validate, core_schema.str_schema()
        )

try:
    from open_webui.utils.tools import get_builtin_tools

    BUILTIN_TOOLS_AVAILABLE = True
except ImportError:
    get_builtin_tools = None
    BUILTIN_TOOLS_AVAILABLE = False

try:
    from open_webui.utils.middleware import process_tool_result

    PROCESS_TOOL_RESULT_AVAILABLE = True
except ImportError:
    process_tool_result = None
    PROCESS_TOOL_RESULT_AVAILABLE = False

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

try:
    from open_webui.models.chats import Chats

    CHATS_AVAILABLE = True
except ImportError:
    Chats = None
    CHATS_AVAILABLE = False

try:
    from PIL import Image as PILImage

    PIL_AVAILABLE = True
except Exception:
    PILImage = None
    PIL_AVAILABLE = False

@dataclass
class PipeRenderStrategy:

    stream_reasoning_live: bool = True
    stream_code_execution_live: bool = False
    stream_tool_results_live: bool = False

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

    passthrough_calls: list[dict[str, Any]] = field(default_factory=list)

    text_before_passthrough: Optional[str] = None

    def reset_for_iteration(self) -> None:
        self.running_tasks = []
        self.progress_blocks = {}
        self.api_passthrough = False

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

@dataclass
class PipeRequestContext:

    pipe: Any
    event_emitter: Callable[[Dict[str, Any]], Awaitable[None]]
    render_strategy: PipeRenderStrategy = field(default_factory=PipeRenderStrategy)
    final_message: list[str] = field(default_factory=list)
    state: StreamState = field(default_factory=StreamState)

    run_id: str = field(default_factory=lambda: os.urandom(4).hex())

    timing: dict = field(default_factory=dict)

    status: Any = None
    user: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    tools: Optional[Dict[str, Any]] = None
    builtin_tools: Dict[str, Any] = field(default_factory=dict)
    api_tool_names: List[str] = field(default_factory=list)
    api_key: str = ""

    async def emit_event(self, event: dict) -> None:
        await self.pipe.emit_event(event, self.event_emitter)

    async def emit_delta(self, content: str) -> None:
        if content and "first_text" not in self.timing:
            self.timing["first_text"] = time.monotonic()
        await self.emit_event({"type": "message", "data": {"content": content}})
        self.final_message.append(content)

    async def emit_block(self, block: str) -> None:
        if (
            block
            and self.final_message
            and not self.text().endswith(("\n", "\r"))
            and not block.startswith(("\n", "\r"))
        ):
            block = "\n" + block
        await self.emit_delta(block)

    async def emit_replace(self, content: str) -> None:
        await self.emit_event({"type": "replace", "data": {"content": content}})
        self.final_message.clear()
        self.final_message.append(content)

    async def update_content_block(self, old_block: str, new_block: str) -> None:
        if not old_block and not new_block:

            return
        if old_block:
            text = self.text()
            idx = text.find(old_block)
            if idx != -1:
                text = text[:idx] + new_block + text[idx + len(old_block):]
                await self.emit_replace(text)
                return

        text = self.pipe._append_block_to_text(self.text(), new_block)
        await self.emit_replace(text)

    def text(self) -> str:
        return "".join(self.final_message)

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

    _is_tito_fn = getattr(pipe, "_is_tito", None)
    is_tito = bool(_is_tito_fn is not None and _is_tito_fn(__metadata__))
    _tito_cfg = {}
    if is_tito:
        _tito_cfg_fn = getattr(pipe, "_tito_config", None)
        _tito_cfg = _tito_cfg_fn() if callable(_tito_cfg_fn) else (_tito_cfg_fn or {})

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

    if pipe.valves.DATA_RESIDENCY == "us":
        payload["inference_geo"] = "us"

    fast_requested = pipe.valves.ENABLE_FAST_MODE or (__metadata__ or {}).get(
        "anthropic_fast", False
    )
    if fast_requested and model_info.get("supports_fast_mode", False):
        payload["speed"] = "fast"
        logger.debug("Fast Mode enabled for this request")

    effort_config = None
    effective_effort = None

    if model_info["supports_effort"]:

        def _clamp_effort(value: str) -> str:
            if value == "xhigh" and not model_info.get("supports_effort_xhigh"):
                return "high"
            if value == "max" and not model_info.get("supports_effort_max"):
                return "high"
            return value

        body_effort = body.get("reasoning_effort")
        if is_tito:

            _pf = getattr(pipe, "_tito_profile", None)
            _pe = ((_pf(__metadata__) if callable(_pf) else None) or {}).get("effort")
            effective_effort = str(_pe or _tito_cfg.get("effort") or "medium")
        elif body_effort in ("low", "medium", "high", "xhigh", "max"):
            effective_effort = _clamp_effort(body_effort)
        else:
            effective_effort = _clamp_effort(__user__["valves"].EFFORT)

        effort_config = {"effort": effective_effort}
        logger.debug(f"Effort level set to: {effective_effort}")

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

        if effort_config is not None:
            logger.debug(
                f"Thinking can't be disabled on {actual_model_name}: "
                f"effort '{effective_effort}' -> 'low'"
            )
            effective_effort = "low"
            effort_config = {"effort": "low"}
        enable_thinking = True
    if enable_thinking and model_info["supports_thinking"]:

        if is_tito:
            thinking_config = dict(_tito_cfg.get("thinking") or {"type": "adaptive"})

        elif model_info["supports_adaptive_thinking"]:
            thinking_config = {"type": "adaptive"}
        else:
            user_budget = __user__["valves"].THINKING_BUDGET_TOKENS
            max_tokens = min(
                body.get("max_tokens", model_info["max_tokens"]),
                model_info["max_tokens"],
            )
            context_limit = model_info.get("context_length", 200000)

            if model_info.get("supports_thinking") and model_info.get(
                "supports_programmatic_calling"
            ):
                thinking_budget = min(user_budget, context_limit)
            else:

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

        payload["thinking"] = thinking_config
    elif model_info.get("thinking_on_by_default"):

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

    previous_container_id = None
    for metadata_entry in previous_marker_metadata:

        parts = metadata_entry.split(":", 2)
        if len(parts) >= 3 and parts[1] == "container_id":
            previous_container_id = unquote(parts[2])
            logger.debug(f"📦 Restored container_id from marker: {previous_container_id}")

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

    has_prior_pdf_markers = any(
        len(e.split(":", 2)) >= 3 and e.split(":", 2)[1] == "pdf"
        for e in (previous_marker_metadata or [])
    )

    if __files__ and use_files_api and FILES_AVAILABLE:

        blocks_by_user_msg, uploaded_filenames = await pipe._process_files_api_data(
            __files__, __event_emitter__, processed_messages
        )
        if blocks_by_user_msg:
            has_files_api_uploads = True

            user_msg_num = 0
            for i, msg in enumerate(processed_messages):
                if msg["role"] == "user" and user_msg_num in blocks_by_user_msg:

                    if isinstance(msg["content"], str):
                        msg["content"] = [{"type": "text", "text": msg["content"]}]
                    msg["content"] = blocks_by_user_msg[user_msg_num] + msg["content"]
                if msg["role"] == "user":
                    user_msg_num += 1

            if uploaded_filenames:
                logger.debug(f"📋 RAG: Removing {len(uploaded_filenames)} file source(s) from RAG")
                pipe._remove_specific_sources_from_rag_message(processed_messages, uploaded_filenames)

    elif __user__["valves"].USE_PDF_NATIVE_UPLOAD and (__files__ or has_prior_pdf_markers):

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

        if native_pdf_filenames:
            logger.debug(
                f"📋 RAG: Removing {len(native_pdf_filenames)} native PDF source(s) from RAG"
            )
            pipe._remove_specific_sources_from_rag_message(
                processed_messages, native_pdf_filenames
            )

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

    tools_list, api_tool_names = pipe._convert_tools_to_claude_format(
        __tools__, body, actual_model_name, __user__, __metadata__
    )

    activate_code_execution = __metadata__.get(
        "activate_code_execution_tool", False
    )

    if getattr((__user__ or {}).get("valves"), "ENABLE_CODE_EXECUTION", False):
        activate_code_execution = True

    if has_files_api_uploads:
        activate_code_execution = True

    if (
        pipe.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING
        and model_info.get("supports_programmatic_calling", False)
        and tools_list
    ):
        activate_code_execution = True

    has_dynamic_filtering_tools = any(
        t.get("type", "").endswith("_20260209") for t in tools_list
    )
    has_code_execution = any(
        t.get("name") == "code_execution" for t in tools_list
    )

    has_native_terminal_tools = any(
        t.get("name") in ("bash", "str_replace_based_edit_tool") for t in tools_list
    )

    use_programmatic_code_exec = (
        pipe.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING
        and model_info.get("supports_programmatic_calling", False)
    )

    if activate_code_execution and not model_info.get("supports_code_execution_tool", True):
        logger.warning(f"Code execution skipped: /v1/models reports no code execution tool for {actual_model_name}")
    elif activate_code_execution and not has_code_execution and not has_native_terminal_tools:
        if use_programmatic_code_exec:

            code_exec_type = "code_execution_20260120"
            tools_list.insert(0, {"type": code_exec_type, "name": "code_execution"})
            has_code_execution = True
        elif not has_dynamic_filtering_tools:

            code_exec_type = "code_execution_20250825"
            tools_list.insert(0, {"type": code_exec_type, "name": "code_execution"})
            has_code_execution = True

    if requested_skills and not has_code_execution:
        await status.activity("Skills require Anthropic code_execution")
        await status.notification(
            "Anthropic API Skills require Anthropic code_execution. Enable the Code Execution Toggle, "
            "or attach the Companion Filter so OpenWebUI code_interpreter requests set activate_code_execution_tool."
        )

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

    if has_files_api_uploads and "files-api-2025-04-14" not in beta_headers:
        beta_headers.append("files-api-2025-04-14")

    if requested_skills and has_code_execution:
        if "skills-2025-10-02" not in beta_headers:
            beta_headers.append("skills-2025-10-02")
        if "files-api-2025-04-14" not in beta_headers:
            beta_headers.append("files-api-2025-04-14")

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

        payload["container"] = previous_container_id
        logger.info(f"📦 Reusing container from previous turn: {previous_container_id}")

    if is_tito or __user__["valves"].ENABLE_ADVISOR_TOOL:
        beta_headers.append("advisor-tool-2026-03-01")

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

    owui_compacted = any(
        isinstance(_b, dict) and "[CONVERSATION SUMMARY]" in str(_b.get("text", ""))
        for _b in (system_messages or [])
    )
    if owui_compacted and __user__["valves"].ENABLE_COMPACTION:
        logger.info("OpenWebUI context compaction detected - skipping API-side compaction for this request")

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

    if payload.get("speed") == "fast" and model_info.get("fast_mode_beta"):
        beta_headers.append("fast-mode-2026-02-01")

    if (payload.get("thinking") or {}).get("display") == "updates":
        beta_headers.append("thinking-display-updates-2026-08-18")

    fallback_mode = getattr(pipe.valves, "REFUSAL_FALLBACK", "off")
    if (
        fallback_mode != "off"
        and pipe.valves.ANTHROPIC_BASE_URL.rstrip("/") == pipe._DEFAULT_API_BASE
        and model_info.get("supports_refusal_fallback", True)
    ):
        beta_headers.append("server-side-fallback-2026-07-01")

        _fallbacks = (
            "default" if fallback_mode == "default" else [{"model": fallback_mode}]
        )
        payload.setdefault("extra_body", {})["fallbacks"] = _fallbacks
        logger.debug(f"Server-side refusal fallback: {_fallbacks}")

    if (
        getattr(pipe.valves, "ENABLE_CACHE_DIAGNOSTICS", False)
        and pipe.valves.CACHE_CONTROL != "cache disabled"
    ):
        beta_headers.append("cache-diagnosis-2026-04-07")
        chat_id_for_diag = __metadata__.get("chat_id") if __metadata__ else None

        previous_message_id = None
        for _entry in previous_marker_metadata:
            _parts = _entry.split(":", 2)
            if len(_parts) >= 3 and _parts[1] == "cachediag":
                previous_message_id = unquote(_parts[2])
        if previous_message_id is None and chat_id_for_diag:
            previous_message_id = pipe._cache_diagnostics_state.get(chat_id_for_diag)

        payload.setdefault("extra_body", {})["diagnostics"] = {
            "previous_message_id": previous_message_id
        }
        logger.debug(
            f"[CACHE-DIAG] previous_message_id={previous_message_id} chat_id={chat_id_for_diag}"
        )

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

        payload["betas"] = beta_headers

    if __metadata__.get("web_search_enforced"):

        has_web_search = any(t.get("name") == "web_search" for t in tools_list)
        if has_web_search:
            if "thinking" not in payload and not model_info.get("supports_forced_tool_choice", True):
                payload["tool_choice"] = {"type": "auto"}
                logger.info(
                    f"{actual_model_name} rejects forced tool_choice - web_search added but not enforced (tool_choice=auto)"
                )
            elif "thinking" not in payload:

                payload["tool_choice"] = {"type": "tool", "name": "web_search"}
                logger.debug("Enforcing web_search via tool_choice")
            else:

                payload["tool_choice"] = {"type": "auto"}
                logger.debug(
                    "Thinking active - web_search added but not enforced (tool_choice=auto)"
                )
        else:

            payload["tool_choice"] = {"type": "auto"}

    if "tool_choice" not in payload and body.get("tool_choice"):
        api_tc = body["tool_choice"]
        if isinstance(api_tc, dict) and "function" in api_tc:

            payload["tool_choice"] = {
                "type": "tool",
                "name": api_tc["function"]["name"],
            }
        elif isinstance(api_tc, str):

            mapping = {"auto": "auto", "none": "none", "required": "any"}
            payload["tool_choice"] = {"type": mapping.get(api_tc, api_tc)}
        else:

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

    if is_tito and system_messages:
        _split = getattr(pipe, "_tito_split_system", None)
        if callable(_split):
            system_messages = _split(system_messages)
    if system_messages and len(system_messages) > 0:
        payload["system"] = system_messages

    payload["messages"] = processed_messages

    payload["messages"] = pipe._canonicalize_block(payload["messages"])
    if payload.get("system") is not None:
        payload["system"] = pipe._canonicalize_block(payload["system"])

    return payload, headers, new_marker_metadata, api_tool_names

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

        await ctx.emit_delta(text.chunk)
        text.chunk = ""
        text.chunk_count = 0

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

def _filter_tool_args(tool_entry: Any, args: dict) -> dict:
    if not isinstance(args, dict) or not args:
        return args if isinstance(args, dict) else {}
    spec = (tool_entry or {}).get("spec") if isinstance(tool_entry, dict) else None
    if not isinstance(spec, dict):
        return args
    params = spec.get("parameters")
    if not isinstance(params, dict) or not isinstance(params.get("properties"), dict):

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

        if server_tool.in_code_execution:
            server_tool.had_web_tools = True

    elif tool_name == "code_execution":
        await ctx.status.running_code()
        await _finalize_open_code_block(ctx)

        server_tool.in_code_execution = True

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

    try:
        parsed = json.loads(server_tool.input_buffer)
    except (json.JSONDecodeError, ValueError):
        return

    if tool_name == "web_search":
        query = parsed.get("query")
        if query:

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

        after_client = bool(ctx.state.tool_use.progress_blocks)
        persisted_block = ctx.pipe._format_server_tool_use_block(
            tool_name=server_tool.active_name,
            tool_use_id=server_tool.active_id,
            tool_input=tool_input,
            after_client=after_client,
        )
        await ctx.emit_block(persisted_block)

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

TITO_GUARD_MODEL = "claude-haiku-5-5"

MAX_SENTENCES = 3
MAX_SENTENCE_WORDS = 25
MAX_UNIT_WORDS = 45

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

_HIDDEN_PATTERNS = (

    re.compile(r"\n?<details\b[^>]*>.*?</details>\n?", re.DOTALL),

    re.compile(r"^[ ]{0,3}\[anthropic-hidden[^\]]*\]:[^\n]*(?:\n|$)", re.MULTILINE),

    re.compile(r"[ ]?\[\]\(anthropic:[^)]*\)[ ]?"),
)

_TITO_GUARD_SENTINEL = "\n\n[[TITO-KEEP-{n}]]\n\n"

_FORBIDDEN_WORDS_RE = re.compile(
    r"công cụ|dữ liệu|hệ thống|bịa|nói bậy|trí tuệ nhân tạo|đi ngủ|để mai",
    re.IGNORECASE,
)

_AI_ACRONYM_RE = re.compile(r"\bAI\b")

_SENTENCE_END_RE = re.compile(r'[.!?]["”]?(?=\s)')

_NUMBER_RE = re.compile(r"\d+(?:[.,:/-]\d+)*")
_URL_RE = re.compile(r"https?://[^\s<>\"']+")
_DIGIT_TOKEN_RE = re.compile(r"\S*\d\S*")

_SHORT_QUOTE_WORDS = 12
_ENGLISH_RUN_WORDS = 5
_QUOTE_RE = re.compile(r'"([^"\n]*)"|“([^”\n]*)”')
_NON_ASCII_LATIN_RE = re.compile(r"[À-ỹ]")
_CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
_MD_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\([^)\n]*\)")
_ENGLISH_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_WORD_EDGE_CHARS = "*_~#>-+.,!?;:()[]{}\"'“”‘’`"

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

_VI_PLAIN_TOKENS = frozenset(
    "anh chi cho nha hay ra xe xem coi tin ban ba ma la co con em ong nay tito".split()
)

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

class ModelPricing:

    RATES = {

        "claude-fable-5-1": {"input": 10.0, "output": 50.0, "cache_read": 0.25},
        "claude-mythos-5-1": {"input": 10.0, "output": 50.0, "cache_read": 0.25},
        "claude-fable-5": {"input": 10.0, "output": 50.0},
        "claude-mythos-5": {"input": 10.0, "output": 50.0},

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

        "claude-opus-4-1": {"input": 15.0, "output": 75.0},
        "claude-opus-4": {"input": 15.0, "output": 75.0},
        "claude-sonnet-4": {"input": 3.0, "output": 15.0},
        "claude-haiku-3-5": {"input": 0.8, "output": 4.0},
        "claude-3-5-haiku": {"input": 0.8, "output": 4.0},
    }

    CACHE_WRITE_5M_MULTIPLIER = 1.25
    CACHE_WRITE_1H_MULTIPLIER = 2.0
    CACHE_READ_MULTIPLIER = 0.1

    US_RESIDENCY_MULTIPLIER = 1.1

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

class Pipe:
    API_VERSION = "2026-10-21"
    _DEFAULT_API_BASE = "https://api.anthropic.com"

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

    MODEL_CAPABILITY_OVERRIDES = {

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

         "claude-mythos-5": {
            "supports_dynamic_filtering": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },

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

            "thinking_always_on": True,

            "supports_forced_tool_choice": False,
        },
        "claude-opus-5": {
            "supports_dynamic_filtering": True,
            "supports_fast_mode": True,

            "fast_mode_beta": True,
            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,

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

            "thinking_off_type": "between_tools",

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

            "thinking_on_by_default": True,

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

            "supports_compaction": True,
            "supports_adaptive_thinking": True,
            "supports_structured_outputs": True,
        },
        "claude-opus-4-6": {
            "supports_dynamic_filtering": True,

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

    _api_capabilities_cache: Dict[str, dict] = {}
    _api_capabilities_cache_ts: float = 0.0

    _api_capabilities_cache_sig: str = ""

    TOOL_CALL_TIMEOUT = 120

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
        self.type = "manifold"
        self.id = "anthropic"
        self.valves = self.Valves()
        self.logger = logger
        self._validated_skills_cache: Dict[str, Dict[str, Optional[Dict[str, Any]]]] = (
            {}
        )

        self._cache_diff_state: Dict[str, List[Tuple[str, str, str]]] = {}

        self._cache_diagnostics_state: Dict[str, str] = {}

    def _cache_control_marker(self, scope: str = "messages") -> dict:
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
        def _walk(n):
            if isinstance(n, dict):
                items = sorted(n.items(), key=lambda kv: (kv[0] != "type", kv[0]))
                return {k: (v if k == "input" else _walk(v)) for k, v in items}
            if isinstance(n, list):
                return [_walk(v) for v in n]
            return n

        return _walk(node)

    _LOG_STRUCTURAL_KEYS = frozenset({
        "type", "role", "id", "tool_use_id", "name", "media_type", "file_id",
        "ttl", "container_id",
    })

    _LOG_SALT = os.urandom(16)

    @classmethod
    def _log_redact(cls, value) -> str:
        s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
        digest = hashlib.sha1(cls._LOG_SALT + s.encode("utf-8", "replace")).hexdigest()[:8]
        return f"‹{len(s)}c#{digest}›"

    def _strip_payload(self, payload: dict) -> dict:
        def _walk(node, key=None):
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
        if not chat_id:
            return
        try:
            msgs = payload.get("messages", []) or []

            def _strip_cache_control(obj):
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
                redacted = json.dumps(self._strip_payload({"messages": [m]})["messages"][0],
                                      ensure_ascii=False, separators=(",", ":"), default=str)
                return redacted if len(redacted) <= limit else f"{redacted[:limit]}...(truncated {len(redacted)}c)"

            def _hash_msg(m: dict) -> tuple[str, str, str]:
                import hashlib
                stripped = _strip_cache_control(m)
                try:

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

                ins_first_diff = None
                for i in range(overlap):
                    if prev_ins[i] != ins_hashes[i]:
                        ins_first_diff = i
                        break

                sort_first_diff = None
                for i in range(overlap):
                    if prev_sort[i] != sort_hashes[i]:
                        sort_first_diff = i
                        break

                first_diff = ins_first_diff if ins_first_diff is not None else sort_first_diff
                if first_diff is None or prev_bp is None:
                    harmful = False
                elif first_diff < prev_bp:

                    harmful = True
                elif first_diff > prev_bp:
                    harmful = False
                else:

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

            if len(self._cache_diff_state) > 20:

                oldest = next(iter(self._cache_diff_state))
                if oldest != chat_id:
                    self._cache_diff_state.pop(oldest, None)
        except Exception as e:
            logger.debug(f"_log_message_hash_diff failed: {e}")

    TOOL_LOOP_VOLATILE_CACHE_MIN_ITERATION = 4

    def _apply_cache_control(
        self, payload: dict, is_tool_loop: bool = False, iteration: int = 1
    ) -> None:
        cache_level = self.valves.CACHE_CONTROL
        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        tito_active = bool(_tito_cv is not None and _tito_cv.get())
        if tito_active:

            cache_level = "cache tools array, system prompt and messages"
        if cache_level == "cache disabled":
            return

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

        cache_marker = self._cache_control_marker("tools_system")

        tools = payload.get("tools", [])
        if tools and not tito_active:

            placed = False
            for i in range(len(tools) - 1, -1, -1):
                if not tools[i].get("defer_loading", False):
                    tools[i]["cache_control"] = cache_marker
                    placed = True
                    break
            if not placed:

                tools[-1]["cache_control"] = cache_marker

        if cache_level == "cache tools array only":
            return

        system = payload.get("system", [])
        if system:
            if tito_active:

                for block in system:
                    if isinstance(block, dict):
                        block["cache_control"] = self._cache_control_marker("tools_system")
            else:

                for i in range(len(system) - 1, -1, -1):
                    block = system[i]
                    if block.get("type") == "text" and block.get("text", "").strip():
                        block["cache_control"] = cache_marker
                        break

        if cache_level == "cache tools array and system prompt":
            return

        messages = payload.get("messages", [])
        if not messages:
            return

        if is_tool_loop:

            volatile_msg, volatile_at = None, None
            for msg in reversed(messages):
                idx = self._first_volatile_block_index(msg)
                if idx is not None:
                    volatile_msg, volatile_at = msg, idx
                    break

            if volatile_msg is None:

                place_in_turn = True
            else:

                if volatile_at > 0:
                    self._place_cache_on_last_cacheable_block(
                        volatile_msg.get("content", [])[:volatile_at]
                    )

                place_in_turn = (
                    iteration >= self.TOOL_LOOP_VOLATILE_CACHE_MIN_ITERATION
                    and self._count_message_breakpoints(messages) < 2
                )

            if not place_in_turn:
                pass
            elif self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:

                for msg in reversed(messages):
                    if msg.get("role") == "assistant":
                        self._place_cache_on_last_cacheable_block(msg.get("content", []))
                        break
            else:

                for msg in reversed(messages):
                    if msg.get("role") == "user":
                        content = msg.get("content", [])
                        if content:

                            content[-1]["cache_control"] = self._cache_control_marker()
                        break
        else:

            self._cache_last_stable_message(messages)

    def _place_cache_on_last_cacheable_block(self, content_blocks: list) -> None:
        if not content_blocks:
            return
        for i in range(len(content_blocks) - 1, -1, -1):
            block = content_blocks[i]
            if isinstance(block, dict):
                btype = block.get("type")
                if btype in ("thinking", "redacted_thinking"):
                    continue

                if btype == "tool_use" and block.get("caller"):
                    continue
                block["cache_control"] = self._cache_control_marker()
                return

    @staticmethod
    def _message_carries_volatile_context(msg: dict) -> bool:
        return Pipe._first_volatile_block_index(msg) is not None

    @staticmethod
    def _count_message_breakpoints(messages: list) -> int:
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

            content = last.get("content", [])
            self._place_cache_on_last_cacheable_block(content[:volatile_at])
            return

        if len(messages) < 2:

            return

        self._place_cache_on_last_cacheable_block(messages[-2].get("content", []))

    def _convert_messages_to_claude_format(
        self, raw_messages
    ) -> tuple[list[dict], list[dict], list[str]]:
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

                    cleaned_text, extracted_memories = (
                        self._extract_and_remove_memories(text)
                    )

                    if extracted_memories:
                        logger.debug(
                            f"✓ Extracted User Context: {len(extracted_memories)}c, "
                            f"system prompt now {len(cleaned_text)}c"
                        )

                    block["text"] = cleaned_text

                    if block["text"].strip():
                        system_messages.append(block)
            else:

                wrapped_msg = {"role": role, "content": claude_message}
                extracted_metadata = self._extract_metadata_marker_from_message(
                    wrapped_msg
                )
                if extracted_metadata:
                    previous_marker_metadata.extend(extracted_metadata)

                processed_messages.append(wrapped_msg)

                if i == len(raw_messages) - 1 and role == "user":

                    self._split_rag_into_trailing_block(processed_messages[-1])

                    if extracted_memories:
                        processed_messages[-1]["content"].append(
                            {
                                "type": "text",
                                "text": f"{MEMORY_CONTEXT_APPENDIX_HEADER}{extracted_memories}",
                            }
                        )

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
        if content is None:
            return []

        if isinstance(content, str):

            if role == "assistant":
                content = PATTERN_TOOL_CALLS_DETAILS.sub("", content)
                content = PATTERN_CODE_INTERPRETER_DETAILS.sub("", content)
                content = PATTERN_CACHE_TRACE_DETAILS.sub("", content)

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

                        elif kind == "server_tool_use":
                            attrs_str = match.group(1)
                            attrs = dict(PATTERN_DATA_ATTR.findall(attrs_str))
                            payload_b64 = attrs.get("payload-b64", "")
                            decoded = self._decode_block_payload(payload_b64) if payload_b64 else None
                            if isinstance(decoded, dict) and decoded.get("type") == "server_tool_use":
                                blocks.append(decoded)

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

                        elif kind == "server_tool_result":
                            attrs_str = match.group(1)
                            attrs = dict(PATTERN_DATA_ATTR.findall(attrs_str))
                            payload_b64 = attrs.get("payload-b64", "")
                            decoded = self._decode_block_payload(payload_b64) if payload_b64 else None
                            if isinstance(decoded, dict) and decoded.get("type", "").endswith("_tool_result"):

                                if decoded.get("tool_use_id") not in consumed_results:
                                    blocks.append(decoded)

                        elif kind == "hidden":

                            decoded = self._decode_block_payload(match.group(1))
                            if isinstance(decoded, list):
                                blocks.extend(
                                    b for b in decoded if isinstance(b, dict) and b.get("type")
                                )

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

            if content.strip():
                return [{"type": "text", "text": content}]
            else:
                return []

        processed_content = []
        for item in content:
            if item.get("type") == "text":
                text_content = item.get("text", "")

                if text_content.strip():
                    processed_content.append({"type": "text", "text": text_content})

            elif item.get("type") == "image_url":
                image_url = item.get("image_url", {}).get("url", "")

                if image_url.startswith("data:image"):

                    try:
                        header, encoded = image_url.split(",", 1)
                        mime_type = header.split(":")[1].split(";")[0]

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

                        MAX_IMAGE_SIZE = 25 * 1024 * 1024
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

    ANTHROPIC_IMAGE_TYPES = ("image/jpeg", "image/png", "image/gif", "image/webp")

    _HEIF_BRANDS = frozenset({
        b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"hevm", b"hevs",
        b"mif1", b"msf1",
    })
    _AVIF_BRANDS = frozenset({b"avif", b"avis"})

    @classmethod
    def _sniff_image_media_type(cls, raw: bytes) -> Optional[str]:
        if raw.startswith(b"\xff\xd8\xff"):
            return "image/jpeg"
        if raw.startswith(b"\x89PNG\r\n\x1a\n"):
            return "image/png"
        if raw[:6] in (b"GIF87a", b"GIF89a"):
            return "image/gif"
        if raw[:4] == b"RIFF" and raw[8:12] == b"WEBP":
            return "image/webp"

        if raw[4:8] == b"ftyp":
            brand = raw[8:12]
            if brand in cls._AVIF_BRANDS:
                return "image/avif"
            if brand in cls._HEIF_BRANDS:
                return "image/heic"
        return None

    @staticmethod
    def _transcode_image_to_jpeg(raw: bytes, media_type: str) -> Optional[bytes]:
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
        sniffed = cls._sniff_image_media_type(raw)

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

            block["text"] = (text[: match.start()] + text[match.end():]).strip()

        if not extracted:
            return False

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
            if current_assistant:
                messages.append({"role": "assistant", "content": list(current_assistant)})
                current_assistant.clear()
            if pending_results:
                messages.append({"role": "user", "content": list(pending_results)})
                pending_results.clear()

        for kind, data in segments:
            if kind == "text":

                if not data.strip():
                    continue

                blocks = self._convert_content_to_claude_format(data, role="assistant")
                if not blocks:
                    continue

                if pending_results and any(
                    isinstance(b, dict) and b.get("type") == "text" for b in blocks
                ):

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
            else:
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
        try:
            parsed = json.loads(text)
        except (ValueError, TypeError):
            return text
        if isinstance(parsed, str):
            return parsed
        return json.dumps(parsed, ensure_ascii=False)

    def _convert_tool_result_content(self, result_str, user=None):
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
        media_type = f"image/{mime_type}"
        MAX_IMAGE_SIZE = 25 * 1024 * 1024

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

        _is_tito = getattr(self, "_is_tito", None)
        if _is_tito is not None and _is_tito(__metadata__):
            return self._convert_tito_tools(actual_model_name, __user__, __metadata__)

        claude_tools = []
        tool_names_seen = set()
        api_tool_names = set()
        forced_tool_name = None
        requested_tool_choice = body.get("tool_choice")
        if isinstance(requested_tool_choice, dict):
            if requested_tool_choice.get("type") == "function":
                forced_tool_name = (requested_tool_choice.get("function") or {}).get("name")
            elif requested_tool_choice.get("type") == "tool":
                forced_tool_name = requested_tool_choice.get("name")

        anthropic_server_tool_names = {"web_search", "web_fetch"}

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

        has_run_command = bool(__tools__ and "run_command" in __tools__ and __tools__["run_command"].get("callable"))
        has_write_file = bool(__tools__ and "write_file" in __tools__ and __tools__["write_file"].get("callable"))
        has_replace_file = bool(__tools__ and "replace_file_content" in __tools__ and __tools__["replace_file_content"].get("callable"))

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

        body_user_tools: List[dict] = []
        user_tools: List[dict] = []

        body_tools = body.get("tools", [])
        if body_tools:
            logger.debug(f"Found {len(body_tools)} built-in tools in body.tools")
            for tool_entry in body_tools:
                if tool_entry.get("type") == "function":
                    func = tool_entry.get("function", {})
                    name = func.get("name")

                    if not name or name in tool_names_seen or name.startswith("_"):
                        continue

                    if name in anthropic_server_tool_names:
                        logger.info(f"Skipping body tool '{name}' — handled by Anthropic server tool")
                        continue

                    if name in terminal_hidden_names:
                        logger.info(f"Skipping body tool '{name}' — bridged to native Claude tool")
                        continue

                    claude_tool = {
                        "name": name,
                        "description": func.get("description", f"Tool: {name}"),
                        "input_schema": func.get(
                            "parameters", {"type": "object", "properties": {}}
                        ),
                    }
                    body_user_tools.append(claude_tool)
                    tool_names_seen.add(name)

                    if name != OWUI_CALL_TOOL_NAME and not (
                        __tools__ and name in __tools__ and __tools__[name].get("callable")
                    ):
                        api_tool_names.add(name)

            claude_tools.extend(sorted(body_user_tools, key=lambda t: t["name"]))

        if __tools__ and logger.isEnabledFor(logging.DEBUG):

            try:
                logger.debug(
                    f"Converting {len(__tools__)} user tools: {json.dumps(__tools__, indent=2)}"
                )
            except (TypeError, ValueError):

                tool_names = list(__tools__.keys())[:10]
                logger.debug(
                    f"Converting {len(__tools__)} user tools (names): {tool_names}{'...' if len(__tools__) > 10 else ''}"
                )
        elif not __tools__:
            logger.debug("No user tools to convert")

        web_search_enabled = self.valves.WEB_SEARCH or __metadata__.get(
            "web_search_enforced", False
        )
        if web_search_enabled and not self.get_model_info(actual_model_name).get(
            "supports_web_search_tool", True
        ):
            logger.warning(f"Web search skipped: /v1/models reports no web search tool for {actual_model_name}")
            web_search_enabled = False
        if web_search_enabled:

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

            if web_search_type == "web_search_20250305":
                web_search_tool["max_uses"] = __user__["valves"].WEB_SEARCH_MAX_USES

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

            if web_fetch_type == "web_fetch_20250910":
                web_fetch_tool["max_uses"] = __user__["valves"].WEB_FETCH_MAX_USES
            claude_tools.append(web_fetch_tool)
            tool_names_seen.add("web_fetch")
            logger.debug(f"Added web_fetch tool: {web_fetch_type}")

        normalized_model_name = self._normalize_model_name(actual_model_name)
        if __user__["valves"].ENABLE_ADVISOR_TOOL and normalized_model_name == "claude-opus-5-5":
            logger.warning("Advisor tool skipped: no valid advisor pair for claude-opus-5-5")
        elif __user__["valves"].ENABLE_ADVISOR_TOOL:
            executor_model = normalized_model_name
            advisor_model = __user__["valves"].ADVISOR_MODEL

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

        if bash_active:
            claude_tools.append({"type": "bash_20250124", "name": "bash"})
            tool_names_seen.add("bash")
            logger.debug("Added native bash tool (bridged to run_command)")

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

        if __tools__ and len(__tools__) > 0:
            for tool_name, tool_data in __tools__.items():
                if not isinstance(tool_data, dict) or "spec" not in tool_data:
                    logger.debug(f"Skipping invalid tool: {tool_name} - missing spec")
                    continue

                spec = tool_data["spec"]

                name = spec.get("name", tool_name)

                if name in tool_names_seen:
                    continue

                if name in anthropic_server_tool_names:
                    continue

                if name in owui_held_back:
                    continue

                if name.startswith("_"):
                    logger.debug(f"Skipping private tool: {name}")
                    continue

                if name in terminal_hidden_names:
                    logger.debug(f"Skipping bridged Open Terminal tool: {name}")
                    continue

                description = spec.get("description", f"Tool: {name}")
                parameters = spec.get("parameters", {})

                input_schema = {
                    "type": "object",
                    "properties": parameters.get("properties", {}),
                }

                if "required" in parameters:
                    input_schema["required"] = parameters["required"]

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

            if (
                native_tool_search
                and claude_tool.get("name") in owui_deferred
                and claude_tool["name"] != forced_tool_name
            ):
                claude_tool["defer_loading"] = True
            elif native_tool_search:

                name = claude_tool["name"]
                if (
                    name not in api_tool_names
                    and name != forced_tool_name
                    and name not in user_excludes
                ):

                    tool_json = json.dumps(claude_tool)
                    tool_len = len(tool_json)
                    if len(tool_json) > __user__["valves"].TOOL_SEARCH_MAX_DESCRIPTION_LENGTH:
                        claude_tool["defer_loading"] = True
                    else:
                        logger.debug(f"Tool '{name}' will be loaded normally")

            if self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
                model_info = self.get_model_info(actual_model_name)
                if model_info.get("supports_programmatic_calling", False):

                    if "type" not in claude_tool:
                        claude_tool["allowed_callers"] = ["code_execution_20260120"]

            if "type" not in claude_tool:
                claude_tool["eager_input_streaming"] = True

        if any(tool.get("defer_loading", False) for tool in claude_tools):
            if __user__["valves"].TOOL_SEARCH_TYPE == "regex":
                tool_search_tool = {
                    "type": "tool_search_tool_regex_20251119",
                    "name": "tool_search_tool_regex",
                }
            else:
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

        advisor_cfg = tito_cfg.get("advisor") or {}
        if advisor_cfg.get("enabled", True):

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
        if not __user__["valves"].ENABLE_TOOL_SEARCH:
            return False
        if self.valves.ENABLE_PROGRAMMATIC_TOOL_CALLING:
            return not self.get_model_info(actual_model_name).get("supports_programmatic_calling", False)
        return True

    async def _get_pdf_base64_from_file_id(self, file_id: str) -> Optional[tuple[str, str]]:
        if not FILES_AVAILABLE:
            logger.warning("Files/Storage modules not available for PDF native upload")
            return None

        try:
            file = await Files.get_file_by_id(file_id)
            if not file:
                logger.warning(f"File not found: {file_id}")
                return None

            content_type = file.meta.get("content_type", "")
            filename = file.meta.get("name", file.filename)

            if content_type != "application/pdf" and not filename.lower().endswith(
                ".pdf"
            ):
                logger.debug(f"File {file_id} is not a PDF: {content_type}")
                return None

            file_path = Storage.get_file(file.path)
            file_path = Path(file_path)

            if not file_path.is_file():
                logger.warning(f"PDF file not found on disk: {file_id}")
                return None

            with open(file_path, "rb") as pdf_file:
                pdf_data = pdf_file.read()
                encoded_data = base64.b64encode(pdf_data).decode("utf-8")

            MAX_PDF_SIZE = 25 * 1024 * 1024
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
        try:
            import hashlib
            import io
            import uuid

            client = self._build_anthropic_client(api_key)

            file_meta = await client.beta.files.retrieve_metadata(file_id=file_id)
            filename = getattr(file_meta, "filename", file_id) or file_id

            response = await client.beta.files.download(file_id=file_id)
            content = await response.read()

            owui_file_id = str(uuid.uuid4())
            storage_filename = f"code_exec_{owui_file_id}_{filename}"
            _, file_path = Storage.upload_file(io.BytesIO(content), storage_filename, {})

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
        blocks_by_user_msg: Dict[int, List[Dict[str, Any]]] = {}
        processed_filenames: List[str] = []
        status = StatusEmitter(__event_emitter__)

        async def emit_status(description: str, *, done: bool = False) -> None:
            if done:
                await status.complete(description)
            else:
                await status.activity(description)

        async def emit_notification(content: str, *, type: str = "warning") -> None:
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

        user_msg_count = sum(1 for m in processed_messages if m["role"] == "user")
        current_user_msg_num = max(0, user_msg_count - 1)

        client = self._build_anthropic_client(self.valves.ANTHROPIC_API_KEY)

        for file in __files__:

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

            content_type = file.get("content_type", "")
            if not content_type:

                file_record_check = await Files.get_file_by_id(file_id_owui)
                if file_record_check and file_record_check.meta:
                    content_type = file_record_check.meta.get("content_type", "")
            if content_type and content_type.startswith("image/"):
                logger.debug(f"Skipping image file for Files API: {file_id_owui} ({content_type})")
                continue

            file_record = await Files.get_file_by_id(file_id_owui)
            if not file_record:
                logger.warning(f"File not found in DB: {file_id_owui}")
                continue

            meta = file_record.meta or {}
            anthropic_file_id = meta.get("anthropic_file_id")
            msg_num = meta.get("anthropic_file_msg_idx")

            if anthropic_file_id:

                if msg_num is None:
                    msg_num = current_user_msg_num
                logger.debug(f"♻️ Reusing cached file {file_id_owui} → {anthropic_file_id} (msg {msg_num})")
            else:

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
        if not skill_names:
            return []

        status = StatusEmitter(__event_emitter__) if __event_emitter__ else None

        async def emit_status(description: str, *, done: bool = False, hidden: bool | None = None) -> None:
            if status:
                await status.emit(description, done=done, hidden=hidden)

        async def emit_notification(content: str, *, type: str = "warning") -> None:
            if status:
                await status.notification(content, type=type)

        if api_key not in self._validated_skills_cache:
            self._validated_skills_cache[api_key] = {}

        cache = self._validated_skills_cache[api_key]

        skills_to_validate = [s for s in skill_names if s not in cache]

        if skills_to_validate:
            logger.debug(
                f"🔧 Validating {len(skills_to_validate)} skills via API: {skills_to_validate}"
            )

            await emit_status("🔧 Validating Skills...", hidden=True)

            try:
                client = self._build_anthropic_client(api_key)

                available_skills = {}

                def index_skill(info: dict[str, Any]) -> None:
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

                try:
                    anthropic_skills = await client.beta.skills.list(
                        source="anthropic", betas=["skills-2025-10-02"]
                    )
                    for skill in anthropic_skills.data:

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

                for skill_name in skills_to_validate:
                    skill_lower = skill_name.lower().strip()

                    if skill_name in available_skills:
                        cache[skill_name] = available_skills[skill_name]
                        logger.debug(f"✓ Validated skill '{skill_name}' (exact match)")

                    elif skill_lower in available_skills:
                        cache[skill_name] = available_skills[skill_lower]
                        logger.debug(
                            f"✓ Validated skill '{skill_name}' (case-insensitive match)"
                        )
                    else:

                        cache[skill_name] = None
                        logger.warning(
                            f"✗ Invalid skill '{skill_name}' - not found in available skills"
                        )

            except Exception as e:
                logger.error(f"Failed to validate skills: {e}")

                for skill_name in skills_to_validate:
                    cache[skill_name] = None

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
        if not filenames_to_remove:
            return rag_content

        modified = rag_content
        for filename in filenames_to_remove:

            pattern = re.compile(
                rf'<source[^>]*name="{re.escape(filename)}"[^>]*>.*?</source>\s*',
                re.DOTALL,
            )
            modified = pattern.sub("", modified)

        if PATTERN_EMPTY_CONTEXT.search(modified) or not PATTERN_SOURCE_TAGS.search(
            modified
        ):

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
        if not filenames_to_remove:
            return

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

                rag_content = match.group(0)
                modified_rag = self._remove_sources_from_rag(
                    rag_content, filenames_to_remove
                )

                start, end = match.span()
                if not modified_rag:

                    new_text = text[:start] + text[end:]
                    logger.debug(
                        f"📋 RAG: Removed entire RAG block (all sources matched)"
                    )
                else:

                    new_text = text[:start] + modified_rag + text[end:]
                    logger.debug(
                        f"📋 RAG: Kept partial RAG content (some sources remain)"
                    )

                new_text = new_text.strip()
                if new_text:
                    new_block = dict(block)
                    new_block["text"] = new_text
                    new_content.append(new_block)

                modified = True

            if modified:
                processed_messages[i]["content"] = new_content
                return

    def _extract_and_remove_memories(self, text: str) -> tuple[str, Optional[str]]:

        if "<memory_context>" not in text and "User Context:" not in text:
            return text.strip(), None

        extracted_parts: list[str] = []

        def _take_memory_context(match) -> str:
            content = match.group(1).strip()
            if content:
                extracted_parts.append(content)
            return ""

        cleaned_text = PATTERN_MEMORY_CONTEXT.sub(_take_memory_context, text)

        match = PATTERN_USER_CONTEXT.search(cleaned_text)
        if match:
            context_content = match.group(1).strip()
            if context_content:
                extracted_parts.append(f"User Context:\n{context_content}")

            cleaned_text = cleaned_text[: match.start()]

        extracted_context = "\n\n".join(extracted_parts) if extracted_parts else None
        return cleaned_text.strip(), extracted_context

    def _create_metadata_marker(self, id: str, value: str, messagenum: int = 0) -> str:

        encoded_value = quote(value, safe="")
        return f" [](anthropic:{messagenum}:{id}:{encoded_value}) "

    def _extract_metadata_marker_from_message(self, message) -> List[str]:
        metadata: List[str] = []
        if not isinstance(message, dict):
            return metadata
        if message.get("role") == "assistant":
            text = None
            content = message.get("content")
            if isinstance(content, list):

                for block in content:
                    if isinstance(block, dict) and block.get("type") == "text":
                        block_text = block.get("text", "")
                        matches = self.METADATA_PATTERN.findall(block_text)
                        for match in matches:
                            metadata.append(match)

                        cleaned_text = self.METADATA_PATTERN.sub("", block_text)
                        block["text"] = cleaned_text
            elif isinstance(content, str):
                matches = self.METADATA_PATTERN.findall(content)
                for match in matches:
                    metadata.append(match)

                message["content"] = self.METADATA_PATTERN.sub("", content)
        return metadata

    @staticmethod
    def _encode_block_payload(payload: Any) -> str:
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        return base64.b64encode(raw.encode("utf-8")).decode("ascii")

    @staticmethod
    def _decode_block_payload(payload_b64: str) -> Optional[Any]:
        try:
            return json.loads(base64.b64decode(payload_b64).decode("utf-8"))
        except Exception:
            return None

    @staticmethod
    def _block_visibility_key(name: str) -> str:
        key = name[: -len("_tool_result")] if name.endswith("_tool_result") else name
        if key.startswith("tool_search"):
            return "tool_search"

        if key.endswith("code_execution"):
            return "code_execution"
        return key

    def _is_block_hidden(self, name: str) -> bool:
        if SLIM_OUTPUT.get():
            return True
        hidden = HIDDEN_BLOCKS.get()
        if not hidden:
            return False
        return self._block_visibility_key(name) in hidden

    @staticmethod
    def _parse_hidden_blocks(raw: Any) -> frozenset:
        if isinstance(raw, str):
            raw = raw.split(",")
        if not raw:
            return frozenset()
        return frozenset(str(part).strip() for part in raw if str(part).strip())

    def _format_hidden_block(self, payloads: list, label_id: str = "") -> str:
        if SLIM_OUTPUT.get():

            return ""
        suffix = f"-{re.sub(r'[^A-Za-z0-9_]', '', label_id)}" if label_id else ""
        return f"\n\n[anthropic-hidden{suffix}]: #{self._encode_block_payload(payloads)}\n"

    @staticmethod
    def _stringify_terminal_result(result: Any) -> str:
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

        if not isinstance(data, dict) or "id" not in data:
            return self._stringify_terminal_result(raw)
        status = data.get("status")
        if status and status != "running":
            return self._format_bash_process_result(data)

        process_id = data["id"]
        poll_cb = __tools__.get("get_process_status", {}).get("callable")
        if not poll_cb:

            return self._stringify_terminal_result(raw)

        delay = 0.25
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

                if use_wait:
                    use_wait = False
                    continue
                poll_raw = await poll_cb(process_id=process_id)
            poll_data = self._parse_terminal_payload(poll_raw)
            if not isinstance(poll_data, dict):
                last_status = {"id": process_id, "status": "unknown"}
                break
            if "status" not in poll_data and "output" not in poll_data:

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

                        "tool_call": {
                            "id": tool_call_data.get("id"),
                            "name": name,
                            "arguments": tool_call_data.get("input") or {},
                        },
                    },
                }
            )
        except Exception as e:

            logger.warning("Tool approval prompt failed for '%s': %s", name, e)
            answer = False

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
        if timeout_s is None:
            timeout_s = getattr(self.valves, "TOOL_CALL_TIMEOUT", self.TOOL_CALL_TIMEOUT)

        approved, denial = await self._await_tool_approval(tool_call_data)
        if not approved:
            if hasattr(awaitable, "close"):
                awaitable.close()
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
        try:
            command = tool_input.get("command", "")
            path = tool_input.get("path", "")
            run_cmd = __tools__.get("run_command", {}).get("callable")

            if command == "view":

                if not run_cmd:
                    return "Error: run_command callable required for `view`."
                view_range = tool_input.get("view_range")

                safe_path = path.replace("'", "'\\''")
                if view_range and isinstance(view_range, list) and len(view_range) == 2:
                    start, end = view_range
                    if end == -1:
                        shell = f"sed -n '{int(start)},$p' '{safe_path}' | nl -ba -s': ' -w1"
                    else:
                        shell = f"sed -n '{int(start)},{int(end)}p' '{safe_path}' | nl -ba -s': ' -v{int(start)} -w1"
                else:

                    shell = (
                        f"if [ -d '{safe_path}' ]; then ls -la '{safe_path}'; "
                        f"else cat -n '{safe_path}'; fi"
                    )
                text = await self._run_terminal_command(__tools__, shell)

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

                if not run_cmd:
                    return "Error: run_command callable required for `insert`."
                insert_line = int(tool_input.get("insert_line", 0))
                insert_text = tool_input.get("insert_text", "")
                payload = json.dumps({
                    "path": path,
                    "line": insert_line,
                    "text": insert_text,
                }, ensure_ascii=False)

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

            blocks = [payload] + ([result_payload_dict] if result_payload_dict else [])
            return self._format_hidden_block(blocks, tool_use_id)

        if result_payload_dict is not None:
            result_payload_b64 = self._encode_block_payload(result_payload_dict)

            result_attrs = (
                f' data-result-kind="{html.escape(result_block_type)}"'
                f' data-result-payload-b64="{result_payload_b64}"'
            )
            summary_text = result_summary or default_summary
            body_src = result_display_body or display_body
        else:
            summary_text = default_summary
            body_src = display_body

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
        payload = {
            "type": block_type,
            "tool_use_id": tool_use_id,
            "content": content_payload,
        }
        if self._is_block_hidden(block_type):
            return self._format_hidden_block([payload], tool_use_id)
        payload_b64 = self._encode_block_payload(payload)
        summary = summary_text or block_type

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
        if SLIM_OUTPUT.get():

            return ""

        _prof_cv = getattr(self, "TITO_PROFILE", None)
        _prof = _prof_cv.get() if _prof_cv is not None else None
        if isinstance(_prof, dict) and _prof.get("hide_thinking"):
            if duration is None or not signature:
                return ""
            return self._format_hidden_block(
                [{"type": "thinking", "thinking": content, "signature": signature}]
            )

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
        if SLIM_OUTPUT.get():

            return ""

        escaped_args = (
            html.escape(json.dumps(tool_input, ensure_ascii=False))
            if tool_input
            else ""
        )

        done_str = "true" if done else "false"
        summary = "Tool Executed" if done else "Executing..."
        error_attr = ' error="true"' if is_error and done else ""

        if done:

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
        if self._is_block_hidden("code_execution"):

            return ""

        done_str = "true" if done else "false"
        summary = "Analyzed" if done else "Analyzing…"

        display = f"```{language}\n{code}\n```" if code else ""

        output_data = {}
        if stdout:
            output_data["stdout"] = stdout
        if stderr:
            output_data["stderr"] = stderr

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

        attrs = f'type="code_interpreter" done="{done_str}"'
        if duration is not None and done:
            attrs += f' duration="{duration:.1f}"'
        if output_data:
            output_json = json.dumps(output_data, ensure_ascii=False)
            attrs += f' output="{html.escape(output_json)}"'

        return f"<details {attrs}>\n<summary>{summary}</summary>\n{display}\n</details>\n"

    @staticmethod
    def _try_parse_partial_json(buffer: str):
        if not buffer or not buffer.strip():
            return None

        for suffix in ("", "}", '"}', '"}}', "]}"):
            try:
                return json.loads(buffer + suffix)
            except (json.JSONDecodeError, ValueError):
                continue
        return None

    _anthropic_clients: Dict[tuple, Any] = {}

    @classmethod
    def _parse_api_capabilities(cls, model) -> dict:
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

            "supports_web_search_tool": _sup(getattr(server_tools, "web_search", None)) if server_tools else True,
            "supports_code_execution_tool": _sup(getattr(server_tools, "code_execution", None)) if server_tools else True,

            "supports_memory": True,

            "supports_dynamic_filtering": False,
            "supports_fast_mode": False,
            "thinking_on_by_default": False,

            "supports_forced_tool_choice": True,

            "supports_refusal_fallback": True,
        }

        if (
            thinking_types
            and _sup(getattr(thinking_types, "between_tools", None))
            and not _sup(getattr(thinking_types, "disabled", None))
        ):
            info["thinking_off_type"] = "between_tools"

        model_id = model.id if hasattr(model, "id") else ""
        overrides = cls.MODEL_CAPABILITY_OVERRIDES.get(model_id, {})
        info.update(overrides)

        return info

    @staticmethod
    def _normalize_model_name(model_name: str) -> str:
        return re.sub(r"-\d{8}$", "", model_name)

    @classmethod
    def get_model_info(cls, model_name: str) -> dict:
        if model_name in cls._api_capabilities_cache:
            return cls._api_capabilities_cache[model_name]

        normalized = cls._normalize_model_name(model_name)
        if normalized != model_name and normalized in cls._api_capabilities_cache:
            return cls._api_capabilities_cache[normalized]

        info = {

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
        return ModelPricing(getattr(self.valves, "MODEL_PRICING_OVERRIDES", "") or "")

    def _model_cache_signature(self) -> str:
        parts = [
            (self.valves.ANTHROPIC_API_KEY or "").strip(),
            (self.valves.ANTHROPIC_BASE_URL or "").strip(),
            (getattr(self.valves, "ANTHROPIC_WORKSPACE_ID", "") or "").strip(),
            (getattr(self.valves, "ENABLED_MODELS", "") or "").strip(),
        ]
        return hashlib.sha1("\x1f".join(parts).encode("utf-8")).hexdigest()

    async def get_anthropic_models(self) -> List[dict]:

        enabled_raw = getattr(self.valves, "ENABLED_MODELS", "") or ""
        if enabled_raw.strip():
            enabled_list = [m.strip() for m in enabled_raw.split(",") if m.strip()]
            return [
                self._build_openwebui_model_entry(name, self.get_model_info(name))
                for name in enabled_list
            ]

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

                info = self._parse_api_capabilities(m)
                info["_display_name"] = display_name
                new_cache[name] = info

                entry = self._build_openwebui_model_entry(name, info, display_name)
                models.append(entry)

            if not models:
                logger.warning("Model listing returned no models; using static fallback")
                return self._static_fallback_models()

            Pipe._api_capabilities_cache = new_cache
            Pipe._api_capabilities_cache_ts = time.time()
            Pipe._api_capabilities_cache_sig = cache_sig
            logger.info(f"Cached capabilities for {len(new_cache)} models from API")
            return models
        except Exception as e:
            logging.warning(
                f"Could not fetch models from SDK/API: {e}"
            )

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

            logging.warning("No capability cache; using static fallback model list")
            return self._static_fallback_models()

    @staticmethod
    def _build_openwebui_model_entry(
        name: str, info: dict, display_name: str = ""
    ) -> dict:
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

        api_key = decrypt_valve_secret(api_key)
        base_url = self.valves.ANTHROPIC_BASE_URL.strip() or None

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
        return [
            self._build_openwebui_model_entry(name, self.get_model_info(name))
            for name in self.MODEL_CAPABILITY_OVERRIDES
        ]

    async def pipes(self) -> List[dict]:
        return await self.get_anthropic_models()

    MEMORY_REVIEW_TASK = "memory_review"

    TASK_MAX_TOKENS_CAP = 8192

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
        try:

            actual_model_name = self._resolve_task_model(body, task)
            messages = body.get("messages", [])
            model_info = self.get_model_info(actual_model_name)

            task_payload = {
                "model": actual_model_name,

                "max_tokens": min(
                    body.get("max_tokens") or model_info.get("max_tokens", 4096),
                    self.TASK_MAX_TOKENS_CAP,
                ),
                "messages": self._process_messages_for_task(messages),
                "stream": False,
            }

            response_schema = (
                self.TASK_RESPONSE_SCHEMAS.get(task) if isinstance(task, str) else None
            )
            if response_schema and model_info.get("supports_structured_outputs"):
                task_payload["output_config"] = {
                    "format": {"type": "json_schema", "schema": response_schema}
                }
                logger.debug(f"Structured output enabled for task {task}")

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

            api_key = self.valves.ANTHROPIC_API_KEY
            client = self._build_anthropic_client(api_key)

            try:
                response = await client.messages.create(**task_payload)
            except Exception as struct_err:

                if "output_config" not in task_payload:
                    raise
                logger.warning(
                    f"Task {task} rejected with structured outputs, retrying "
                    f"without: {struct_err}"
                )
                task_payload.pop("output_config", None)
                response = await client.messages.create(**task_payload)

            text_parts = []
            for content_block in response.content:
                if content_block.type == "text":
                    text_parts.append(content_block.text)

            result = "".join(text_parts).strip()

            logger.debug(f"Task response: {len(result)}c")

            return result

        except Exception as e:

            logger.warning(f"Task model error ({task}): {e}")
            return ""

    def _process_messages_for_task(self, messages: List[dict]) -> List[dict]:
        processed = []
        for msg in messages:
            role = msg.get("role")
            if role == "system":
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

            text = self._sanitize_task_text(text)

            if not text:
                continue

            if processed and processed[-1]["role"] == role:
                processed[-1]["content"] = f"{processed[-1]['content']}\n\n{text}"
            else:
                processed.append({"role": role, "content": text})

        return processed

    def _resolve_task_model(self, body: dict, task: Optional[str]) -> str:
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
        if not text or ("<" not in text and "[" not in text):
            return text

        cleaned = PATTERN_ANY_DETAILS.sub("\n", text)
        cleaned = PATTERN_HIDDEN_BLOCK.sub("", cleaned)
        cleaned = PATTERN_INLINE_METADATA_MARKER.sub(" ", cleaned)
        cleaned = PATTERN_TRAILING_SPACES.sub("", cleaned)
        return PATTERN_EXCESS_BLANK_LINES.sub("\n\n", cleaned).strip()

    @classmethod
    def _extract_task_system(cls, messages: List[dict]) -> str:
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

        message = getattr(event, "message", None)
        if not message:
            return stream_output_tokens

        request_id = getattr(message, "id", None)
        logger.debug(f" Message started with ID: {request_id}")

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

            total_usage["cache_creation_input_tokens"] += cache_creation_input_tokens
            total_usage["cache_read_input_tokens"] += cache_read_input_tokens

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

        total_usage["_ctx_input"] = (
            input_tokens + cache_creation_input_tokens + cache_read_input_tokens
        )
        total_usage["_ctx_output"] = current_output_tokens

        total_usage["total_tokens"] = (
            total_usage.get("input_tokens", 0) + total_usage.get("output_tokens", 0)
        )
        logger.debug(f" Accumulated usage: {total_usage}")

        return stream_output_tokens

    @staticmethod
    def _public_usage(total_usage: dict[str, int]) -> dict[str, int]:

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

        max_retries = self.valves.MAX_RETRIES
        status = StatusEmitter(request_ctx.emit_event)

        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        tito_active = bool(_tito_cv is not None and _tito_cv.get())

        def _final_suffix(default: str) -> str:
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

        return conversation_ended, has_pending_tool_calls, tool_calls

    async def handle_errors(
        self,
        exception,
        __event_emitter__: Optional[Callable[[Dict[str, Any]], Awaitable[None]]] = None,
    ):

        _tito_cv = getattr(self, "TITO_ACTIVE", None)
        if _tito_cv is not None and _tito_cv.get():
            await self._tito_handle_error(exception, __event_emitter__)
            return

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

        if isinstance(exception, APIStatusError) and hasattr(exception, "response"):
            try:
                request_id = exception.response.headers.get("request-id")
                if request_id:
                    logger.info(f"Request ID: %s", request_id)
            except Exception:
                pass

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
        try:
            logger.debug(
                f" Processing citation event type: {getattr(event, 'type', 'unknown')}"
            )

            delta = getattr(event, "delta", None)
            citation = None

            if delta and hasattr(delta, "citation"):
                citation = delta.citation
            elif hasattr(event, "citation"):

                citation = event.citation

            if not citation:
                logger.debug(f"No citation data found in event")
                return

            logger.debug(f" Citation data found: {getattr(citation, 'type', None) or (citation.get('type') if isinstance(citation, dict) else '?')}")

            citation_type = getattr(citation, "type", "")
            if citation_type != "web_search_result_location":
                logger.debug(f" Skipping non-web-search citation type: {citation_type}")
                return

            url = getattr(citation, "url", "")
            title = getattr(citation, "title", "Unknown Source")
            cited_text = getattr(citation, "cited_text", "")

            metadata = {
                "source": f"{url}#{citation_counter}",
                "date_accessed": datetime.now().isoformat(),
                "name": f"[{citation_counter}]",
            }

            source_data = {
                "source": {
                    "name": title,
                    "url": url,
                    "id": f"{citation_counter}",
                },
                "document": [cited_text],
                "metadata": [metadata],
            }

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
        if __event_emitter__ is None:
            return

        if _should_drop_event(event):
            return
        try:
            await __event_emitter__(event)
        except Exception as e:
            logger.warning(f"Event emitter failed: {e}")

    def _convert_sdk_message_to_api_blocks(self, message) -> list:
        blocks = []
        for block in message.content:
            block_dict = block.model_dump(exclude_none=True)
            block_type = block_dict.get("type", "")

            if block_type in self._SKIP_BLOCK_TYPES:
                continue

            if block_type == "compaction":
                content = block_dict.get("content", "")
                if content:
                    blocks.append({"type": "compaction", "content": content})
                continue

            sanitize_keys = self._SANITIZE_BLOCK_KEYS.get(block_type)
            if sanitize_keys is not None:
                blocks.append({k: v for k, v in block_dict.items() if k in sanitize_keys})
                continue

            if block_type == "text":
                block_dict.pop("citations", None)
                blocks.append(block_dict)
                continue

            if block_type == "tool_use":
                caller = block_dict.get("caller")
                if caller and caller.get("type") == "direct":
                    block_dict.pop("caller", None)
                blocks.append(block_dict)
                continue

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

        self.TITO_ACTIVE.set(bool(self._is_tito(__metadata__)))

        self.TITO_PROFILE.set(self._tito_profile(__metadata__))

        handler_registry = HandlerRegistry(default_handlers())

        is_internal = False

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

            if logger.isEnabledFor(logging.DEBUG):

                logger.debug(f"OpenWebUI version: {OPENWEBUI_VERSION}")
                logger.debug(f"Valves: {self.valves.model_dump(exclude={'ANTHROPIC_API_KEY'})}")
                user_valves = __user__.get("valves")
                if user_valves and hasattr(user_valves, "model_dump"):
                    logger.debug(f"UserValves: {user_valves.model_dump(exclude={'ANTHROPIC_API_KEY'})}")

            user_valves = __user__.get("valves")
            user_api_key = getattr(user_valves, "ANTHROPIC_API_KEY", "") if user_valves else ""
            api_key = user_api_key.strip() if user_api_key and user_api_key.strip() else self.valves.ANTHROPIC_API_KEY

            resolved_api_key = decrypt_valve_secret(api_key).strip()
            if not resolved_api_key or resolved_api_key == "Your API Key Here":
                error_msg = "Error: No API key configured. Set it in admin Valves or your personal UserValves."
                logger.error(f"{error_msg}")
                await status.complete("No API Key Set!")
                return error_msg

            if self.TITO_ACTIVE.get():
                HIDDEN_BLOCKS.set(
                    frozenset(self._tito_config().get("hide_blocks", []))
                )
            else:
                HIDDEN_BLOCKS.set(
                    self._parse_hidden_blocks(getattr(user_valves, "HIDE_BLOCKS", None))
                )

            TOOL_APPROVAL.set(
                (
                    (__metadata__ or {}).get("params", {}).get("tool_approval_mode", "full"),
                    __event_call__,
                )
            )

            is_internal = bool(
                __request__ is not None
                and getattr(getattr(__request__, "state", None), "internal", False) is True
            )
            SLIM_OUTPUT.set(is_internal)
            if is_internal:
                logger.debug("Internal (sub-agent) run: emitting slim prose output")

            if __task__:
                return await self._run_task_model_request(body, task=__task__)

            if self.TITO_ACTIVE.get():
                from datetime import timezone as _tz

                _now = datetime.now(_tz.utc)
                _spend = await self.month_spend_usd(_now)
                _decision, _hard_text = self._tito_budget_decision(_spend)
                if _decision == "hard":
                    logger.warning("%s hard budget cap reached: spend=%s", self._tito_label(), _spend)

                    return _hard_text
                if _decision == "soft":
                    _month_key = self._tito_pacific_month(_now)
                    _warned = getattr(self, "_tito_soft_warned", None)
                    if _warned is None:
                        _warned = set()
                        self._tito_soft_warned = _warned

                    _warn_key = (self._tito_active_profile()["id"], _month_key)
                    if _warn_key not in _warned:
                        _warned.add(_warn_key)
                        self._tito_discord_alert(
                            f"{self._tito_label()}: soft budget cap reached (${_spend:.2f} USD) for {_month_key}"
                        )

            intent_inject_text = ""
            if self.TITO_ACTIVE.get() and not is_internal and self._tito_intent_on():
                _intent = await self._tito_intent_gate(body, __metadata__)
                if _intent["canned"]:
                    return _intent["canned"]
                intent_inject_text = _intent["inject"]
                if _intent["messages"] is not None:
                    body["messages"] = _intent["messages"]

            if inspect.isawaitable(__tools__):
                __tools__ = await __tools__

            builtin_tools = {}
            if BUILTIN_TOOLS_AVAILABLE and __request__:
                try:

                    memory_enabled = (
                        __user__.get("settings", {}).get("ui", {}).get("memory", False)
                        if __user__
                        else False
                    )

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

            if __tools__ and MODELS_AVAILABLE and _owui_version_below((0, 10, 0)):
                openwebui_model_id = (__metadata__ or {}).get("model_id") or body.get("model")
                try:
                    model = Models.get_model_by_id(openwebui_model_id) if openwebui_model_id else None
                    if inspect.isawaitable(model):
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

            if __metadata__ is not None:
                __metadata__.setdefault("params", {})["reasoning_tags"] = False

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

            api_key = headers.get("x-api-key", self.valves.ANTHROPIC_API_KEY)

            if user_api_key and user_api_key.strip():
                api_key = user_api_key.strip()
                logger.debug("Using user-provided API key from UserValves")
            request_timeout = self.valves.REQUEST_TIMEOUT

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

            cache_diagnostics_records: list[dict[str, Any]] = []
            cache_diagnostics_chat_id: Optional[str] = (
                __metadata__.get("chat_id") if __metadata__ else None
            )

            max_function_calls = self.valves.MAX_TOOL_CALLS

            sdk_final_message = None

            tool_use_state = request_ctx.state.tool_use
            has_pending_tool_calls = False
            tool_calls = []

            server_tool_state = request_ctx.state.server_tool

            payload_tools = payload.get("tools", [])
            has_explicit_code_execution = any(
                t.get("name") == "code_execution" for t in payload_tools
            )
            server_tool_state.has_explicit_code_execution = has_explicit_code_execution

            text_state = request_ctx.state.text

            conversation_ended = False
            retry_attempts = 0
            current_function_calls = 0

            await status.waiting()

            tool_loop_iteration = 0
            vn_reminder_state = None
            tito_decide_state = None
            tito_inject_text = ""
            while (
                current_function_calls < max_function_calls
                and not conversation_ended
                and retry_attempts <= self.valves.MAX_RETRIES
            ):
                tool_loop_iteration += 1

                stream_output_tokens = 0
                stream_web_search_requests = 0
                stream_advisor_snapshot: dict = {}

                try:
                    stream_event_counts = {}

                    if vn_reminder_state is not None:
                        self._tito_vn_reminder_remove(payload_for_stream, vn_reminder_state)
                        vn_reminder_state = None

                    self._apply_cache_control(
                        payload_for_stream,
                        is_tool_loop=(tool_loop_iteration > 1),
                        iteration=tool_loop_iteration,
                    )

                    if self.TITO_ACTIVE.get() and int(getattr(self.valves, "TITO_IMAGE_MAX_PX", 0) or 0) > 0:
                        payload_for_stream["messages"] = self._tito_shrink_images(payload_for_stream)["messages"]

                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1:
                        self._tito_log_fingerprint(payload_for_stream, __metadata__)

                    _diff_chat_id = __metadata__.get("chat_id") if __metadata__ else None
                    self._log_message_hash_diff(_diff_chat_id, payload_for_stream)

                    if (
                        self.TITO_ACTIVE.get()
                        and tool_loop_iteration == 1
                        and not is_internal
                        and tito_decide_state is None
                    ):
                        tito_decide_state = self._tito_decide_start(payload_for_stream)
                        if tito_decide_state is not None and self._tito_decide_inject_on():

                            tito_inject_text = await self._tito_decide_inject(tito_decide_state)
                            tito_decide_state = None

                    if (
                        self.TITO_ACTIVE.get()
                        and tool_loop_iteration == 1
                        and not is_internal
                        and self._tito_active_profile().get("injects")
                    ):
                        _mimi_inject = await self._tito_mimi_inject(payload_for_stream, __metadata__, __user__)
                        tito_inject_text = "\n\n".join(part for part in (tito_inject_text, _mimi_inject) if part)

                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1 and intent_inject_text:
                        tito_inject_text = "\n\n".join(part for part in (tito_inject_text, intent_inject_text) if part)
                    if self.TITO_ACTIVE.get() and tool_loop_iteration == 1:
                        vn_reminder_state =self._tito_vn_reminder_apply(payload_for_stream, tito_inject_text)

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

                                stream_output_tokens = self._handle_message_start_usage(
                                    event,
                                    include_usage=include_usage,
                                    total_usage=total_usage if include_usage else None,
                                    stream_output_tokens=stream_output_tokens,
                                )
                                if getattr(self.valves, "ENABLE_CACHE_DIAGNOSTICS", False):
                                    msg = getattr(event, "message", None)
                                    msg_id = getattr(msg, "id", None) if msg else None

                                    http_request_id = None
                                    try:
                                        http_request_id = stream.response.headers.get("request-id")
                                    except Exception:
                                        pass

                                    diag_obj = getattr(msg, "diagnostics", None) if msg else None
                                    if diag_obj is None and isinstance(msg, dict):
                                        diag_obj = msg.get("diagnostics")
                                    diag_dump = self._dump_sdk_obj(diag_obj) if diag_obj else None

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

                            elif event_type == "content_block_start":
                                content_block = getattr(event, "content_block", None)
                                content_type = getattr(content_block, "type", None)
                                if not content_block:
                                    continue

                                await handler_registry.handle_start(event, request_ctx)

                            elif event_type == "content_block_delta":
                                await handler_registry.handle_delta(event, request_ctx)

                            elif event_type == "content_block_stop":
                                await handler_registry.handle_stop(event, request_ctx)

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

                                        total_usage["_ctx_output"] = current_output_tokens

                                        total_usage["total_tokens"] = (
                                            total_usage.get("input_tokens", 0)
                                            + total_usage.get("output_tokens", 0)
                                        )

                                        server_tool_use = getattr(usage, "server_tool_use", None)
                                        current_searches = (
                                            getattr(server_tool_use, "web_search_requests", 0) or 0
                                        ) if server_tool_use else 0
                                        total_usage["_web_search_requests"] = (
                                            total_usage.get("_web_search_requests", 0)
                                            + (current_searches - stream_web_search_requests)
                                        )
                                        stream_web_search_requests = current_searches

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

                                    if text_state.chunk:
                                        if not text_state.chunk.endswith("\n"):
                                            text_state.chunk += "\n"
                                        await emit_message_delta(text_state.chunk)
                                        text_state.chunk = ""
                                        text_state.chunk_count = 0

                                    if tool_use_state.api_passthrough and not tool_use_state.running_tasks:
                                        logger.info(
                                            "🔄 API tool passthrough complete — skipping tool loop"
                                        )
                                        conversation_ended = True
                                        break

                                    if tool_use_state.running_tasks:
                                        logger.debug(
                                            f"⏳ Waiting for %d tool tasks to complete...",
                                            len(tool_use_state.running_tasks),
                                        )

                                        try:
                                            completed_results = 0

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

                                                if tool_result_files and __event_emitter__:
                                                    await __event_emitter__(
                                                        {
                                                            "type": "files",
                                                            "data": {"files": tool_result_files},
                                                        }
                                                    )

                                                is_error = tito_missing_tool or (
                                                    isinstance(tool_result, str)
                                                    and (
                                                        tool_result.startswith("Error:")
                                                        or tool_result.startswith(
                                                            "Error executing tool"
                                                        )
                                                    )
                                                )

                                                if isinstance(tool_result, str):
                                                    result_str = tool_result
                                                else:
                                                    try:
                                                        result_str = json.dumps(tool_result, ensure_ascii=False)
                                                    except (TypeError, ValueError):
                                                        result_str = str(tool_result)

                                                result_str = self._canonical_tool_result_text(result_str)

                                                result_block = {
                                                    "type": "tool_result",
                                                    "tool_use_id": tool_use_id,
                                                    "content": self._convert_tool_result_content(result_str, __user__),
                                                }
                                                if is_error:
                                                    result_block["is_error"] = True
                                                tool_calls.append(result_block)

                                                if server_tool_state.in_code_execution:

                                                    server_tool_state.tool_calls_info.append({
                                                        "name": tool_name,
                                                        "input": tool_input,
                                                        "result": result_str,
                                                        "is_error": is_error,
                                                    })
                                                else:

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

                                    tool_use_state.reset_for_iteration()
                                    has_pending_tool_calls = True
                                elif stop_reason == "max_tokens":

                                    _cap = payload_for_stream.get("max_tokens")
                                    text_state.chunk += (
                                        "\n\n⚠️ Response cut off: the model hit its output limit"
                                        + (f" (max_tokens = {_cap:,})" if _cap else "")
                                        + ". This is not the context window — raise max_tokens for this model."
                                    )

                                    conversation_ended = True
                                elif stop_reason == "end_turn":
                                    conversation_ended = True
                                elif stop_reason == "pause_turn":

                                    has_pending_tool_calls = True

                                    await status.activity("⏳ Long-running turn paused, continuing...")
                                elif stop_reason == "refusal":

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

                                    has_pending_tool_calls = True
                                    logger.info("Compaction stop_reason — will auto-continue")

                            elif event_type == "message_stop":
                                pass

                            elif event_type == "message_error":
                                error = getattr(event, "error", None)
                                if error:

                                    error_details = f"Stream Error: {getattr(error, 'message', str(error))}"
                                    if hasattr(error, "type"):
                                        error_details = f"Stream Error ({error.type}): {getattr(error, 'message', str(error))}"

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

                        sdk_final_message = stream.current_message_snapshot
                        request_ctx.timing["stream"] = request_ctx.timing.get("stream", 0.0) + (
                            time.monotonic() - _stream_open
                        )

                    logger.debug(f"📊 Stream events: {stream_event_counts}")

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

                    if has_pending_tool_calls and tool_calls:

                        tool_names = [tc.get("name", tc.get("tool_use_id", "?")) for tc in tool_calls]
                        sdk_block_types = [getattr(b, "type", "?") for b in sdk_final_message.content] if sdk_final_message else []
                        logger.info(
                            f"🔧 Tool loop iter {tool_loop_iteration} complete | "
                            f"{len(tool_calls)} tool results: {tool_names} | "
                            f"SDK blocks: {sdk_block_types}"
                        )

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

                        if sdk_final_message:
                            assistant_content = self._convert_sdk_message_to_api_blocks(sdk_final_message)
                            logger.debug(
                                f"Built assistant_content from SDK message: "
                                f"{[b.get('type') for b in assistant_content]}"
                            )
                        else:

                            assistant_content = []
                            final_message_snapshot = final_text()
                            if final_message_snapshot.strip():
                                assistant_content.append({"type": "text", "text": final_message_snapshot})
                            logger.warning("No SDK message available, using text fallback")

                        if assistant_content:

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

                        user_content = tool_calls.copy()
                        if user_content:

                            payload_for_stream["messages"].append(
                                {"role": "user", "content": user_content}
                            )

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

                        if not assistant_content and not user_content:
                            logger.debug(
                                f"🔧 No valid content to add, ending conversation"
                            )
                            break

                        remaining = max_function_calls - current_function_calls
                        if remaining <= 0:

                            break
                        elif remaining == 1:

                            await status.activity(
                                f"⚠️ Final tool call available ({current_function_calls}/{max_function_calls} used)"
                            )
                            await asyncio.sleep(0.05)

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

                            await status.activity(
                                f"⚠️ {remaining} tool call(s) remaining ({current_function_calls}/{max_function_calls} used)"
                            )
                            await asyncio.sleep(0.05)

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
                        sdk_final_message = None
                        current_tool_choice = payload_for_stream.get("tool_choice")
                        if (
                            isinstance(current_tool_choice, dict)
                            and current_tool_choice.get("type") in {"tool", "any"}
                        ):
                            payload_for_stream.pop("tool_choice", None)
                            logger.debug("Cleared forced tool_choice after tool loop iteration")
                        text_state.reset_for_iteration()
                        continue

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

                    if not conversation_ended:
                        retry_attempts += 1
                        if retry_attempts <= self.valves.MAX_RETRIES:

                            sdk_block_types = (
                                [getattr(b, "type", "?") for b in getattr(sdk_final_message, "content", [])]
                                if sdk_final_message else []
                            )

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

                            final_message.clear()
                            sdk_final_message = None
                            text_state.reset_for_retry()
                            request_ctx.state.thinking.reset_for_retry()
                            server_tool_state.reset_for_retry()
                            request_ctx.state.reset_current_block()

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

                except Exception as e:

                    _thinking_cfg = payload_for_stream.get("thinking")
                    if (
                        isinstance(e, BadRequestError)
                        and "bound to a different conversation" in str(e)
                        and isinstance(_thinking_cfg, dict)
                        and "block_binding" not in _thinking_cfg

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

        final_status = "✅ Response Complete"

        if include_usage and total_usage and (
            self.TITO_ACTIVE.get() or getattr(__user__["valves"], "SHOW_COST", True)
        ):
            cost_breakdown = self._model_pricing().breakdown(body["model"].split("/")[-1], total_usage)
            if cost_breakdown is not None:
                total_usage["cost_usd"] = round(sum(cost_breakdown.values()), 6)
                total_usage["cost_breakdown_usd"] = cost_breakdown

        show_token_setting = __user__["valves"].SHOW_TOKEN_COUNT
        if include_usage and show_token_setting != "Off" and total_usage and not is_internal:
            def format_num(n: int) -> str:
                if n >= 1_000_000:
                    return f"{n/1_000_000:.1f}M"
                if n >= 1_000:
                    return f"{n/1_000:.1f}K"
                return str(n)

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

            calls = total_usage.get("_calls", 1)
            if calls > 1:
                final_status += f" · {calls} calls"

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

                if billed_input:
                    final_status += f" | ⚡ {cache_read / billed_input * 100:.0f}% cached"

            if "cost_usd" in total_usage:
                final_status += f" | 💵 ≈{ModelPricing.format_usd(total_usage['cost_usd'])}"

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

                if last_id:
                    try:
                        if not isinstance(new_marker_metadata, list):
                            new_marker_metadata = list(new_marker_metadata or [])
                        new_marker_metadata.append(
                            self._create_metadata_marker("cachediag", last_id)
                        )
                    except Exception as _e:
                        logger.debug(f"[CACHE-DIAG] could not persist id marker: {_e}")

                visible = next(
                    (rec for rec in cache_diagnostics_records if rec.get("diagnostics")),
                    cache_diagnostics_records[0] if cache_diagnostics_records else None,
                )
                if visible:
                    import json as _json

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

        if new_marker_metadata and not is_internal:
            marker_text = "".join(new_marker_metadata) if isinstance(new_marker_metadata, list) else str(new_marker_metadata)
            if marker_text:
                final_message.append(marker_text)
                logger.debug("Persisted %d metadata marker char(s)", len(marker_text))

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

        done_data: dict = {"choices": [{"finish_reason": "stop", "delta": {"content": ""}}], "done": True}
        if include_usage and total_usage:
            done_data["usage"] = self._public_usage(total_usage)
        await emit_event_local({"type": "chat:completion", "data": done_data})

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

    TITO_ACTIVE: contextvars.ContextVar[bool] = contextvars.ContextVar(
        "anthropic_pipe_tito_active", default=False
    )

    TITO_PROFILE: contextvars.ContextVar = contextvars.ContextVar(
        "anthropic_pipe_tito_profile", default=None
    )

    TITO_CONFIG: dict = {
        "thinking": {"type": "adaptive"},
        "effort": "medium",
        "advisor": {"enabled": True, "model": "claude-opus-5-5", "max_uses": 3, "caching": "5m"},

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

    TITO_SNAPSHOT_HEADING = "NHỮNG ĐIỀU TITO NHỚ VỀ ANH"
    _TITO_ALERT_MAX = 500
    _tito_tools_alerted = False
    _tito_tools_alert_paths: set = set()

    HARD_CAP_TEXT = "Tito đang nghỉ tới ngày 1 tháng sau. Dori đã biết rồi, ông không cần làm gì."
    TITO_ERROR_TEXT = "Tito đang bận một chút, ông thử lại sau vài phút nhé."
    TITO_MISSING_TOOL_TEXT = "Lịch tạm thời không dùng được, ông thử lại lát nữa nhé."

    _TITO_PROFILE_TITO: dict = {
        "id": "tito",
        "label": "Tito",
        "guard": True,
        "decide": True,
        "injects": False,
        "intent": False,
        "thinking": True,
        "hide_thinking": False,
        "vn_reminder_valve": "TITO_VN_REMINDER",
        "hard_cap_env": "TITO_HARD_CAP_USD",
        "hard_cap_default": 22.0,
        "soft_cap_env": "TITO_SOFT_CAP_USD",
        "soft_cap_default": 15.0,
        "spend_model": None,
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

            "snapshot_heading": "NHỮNG ĐIỀU MIMI NHỚ VỀ BẠN",
            "guard": False,
            "decide": False,
            "injects": True,
            "intent": True,

            "thinking": True,

            "effort": "low",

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
        model = (metadata or {}).get("model")
        model_id = model.get("id") if isinstance(model, dict) else None
        if not isinstance(model_id, str):
            return None
        return cls.TITO_PROFILES.get(model_id)

    @classmethod
    def _is_tito(cls, metadata) -> bool:
        return cls._tito_profile(metadata) is not None

    @classmethod
    def _tito_active_profile(cls) -> dict:
        profile = cls.TITO_PROFILE.get()
        return profile if profile is not None else cls.TITO_PROFILES["tito"]

    @classmethod
    def _tito_profile_flag(cls, key: str) -> bool:
        return bool(cls._tito_active_profile().get(key))

    @classmethod
    def _tito_label(cls) -> str:
        return cls._tito_active_profile()["label"]

    @classmethod
    def _tito_tag(cls) -> str:
        return f"[{cls._tito_label().upper()}]"

    def _tito_quiet_ui(self, metadata) -> bool:
        return bool(
            getattr(self.valves, "TITO_QUIET_UI", True) and self._is_tito(metadata)
        )

    async def _tito_output_guard(
        self, request_ctx, client, metadata, total_usage=None, pricing=None
    ) -> str:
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
        return dict(self.TITO_CONFIG)

    @staticmethod
    def _is_mid_conversation_system(msg) -> bool:
        if not isinstance(msg, dict):
            return False
        return msg.get("mid_conversation") is True or (
            msg.get("role") == "system" and msg.get("clear_at") == "next_user_message"
        )

    @staticmethod
    def _tito_cap(env_name: str, default: float) -> float:
        raw = (os.environ.get(env_name) or "").strip()
        if not raw:
            return default
        try:
            return float(raw)
        except (TypeError, ValueError):
            return default

    @classmethod
    def _tito_budget_decision(cls, month_spend_usd: float):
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
        from datetime import datetime as _dt, timedelta as _td, timezone as _tz

        def _nth_sunday(year: int, month: int, n: int):
            first = _dt(year, month, 1, tzinfo=_tz.utc)
            days_to_sunday = (6 - first.weekday()) % 7
            return first + _td(days=days_to_sunday + (n - 1) * 7)

        dst_start = _nth_sunday(dt.year, 3, 2) + _td(hours=10)
        dst_end = _nth_sunday(dt.year, 11, 1) + _td(hours=9)
        return -7 if dst_start <= dt < dst_end else -8

    @classmethod
    def _tito_pacific_month(cls, dt) -> str:
        from datetime import timedelta as _td

        offset = cls._tito_pacific_utc_offset(dt)
        return (dt + _td(hours=offset)).strftime("%Y-%m")

    @staticmethod
    def _tito_safe_err(exc, limit: int = 500) -> str:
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
        from datetime import datetime as _dt, timedelta as _td, timezone as _tz

        now = _dt.now(_tz.utc)
        local = now + _td(hours=cls._tito_pacific_utc_offset(now))
        code = f"T{local:%H%M}-{os.urandom(2).hex()}"
        logger.error("TITO-ERR %s %s %s", code, component, cls._tito_safe_err(exc, limit=200))
        return code

    @classmethod
    def _tito_split_system(cls, system):
        if not isinstance(system, list) or len(system) != 1:
            return system
        blk = system[0]
        if not isinstance(blk, dict) or blk.get("type", "text") != "text":
            return system
        text = blk.get("text")
        if not isinstance(text, str):
            return system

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
        profile = cls._tito_active_profile()
        env_name = profile["tools_env"]
        path = (os.environ.get(env_name) or "").strip()
        if not path and env_name != "TITO_TOOLS_FILE":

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

            cls._tito_err("tools_file", err if err is not None else RuntimeError(problem))

            alert_key = path or env_name
            if not cls._tito_tools_alerted and alert_key not in cls._tito_tools_alert_paths:
                cls._tito_tools_alert_paths.add(alert_key)
                cls._tito_discord_alert(f"{cls._tito_label()}: frozen tools unavailable: {problem}")
        return tools

    @classmethod
    def _strip_cache_control(cls, node):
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
        return {
            "type": "tool_result",
            "tool_use_id": tool_use_id,
            "content": cls._tito_active_profile()["missing_tool_text"],
            "is_error": True,
        }

    @staticmethod
    def _tito_error_code(exc, kind: str | None = None) -> str:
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
        text = cls._tito_active_profile()["error_text"]
        if exc is None:
            return text
        return f"{text} (mã lỗi: {cls._tito_error_code(exc, kind)})"

    @classmethod
    def _tito_discord_alert(cls, message: str) -> None:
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
        if isinstance(chat, dict):
            return chat.get("id"), chat.get("user_id")
        return getattr(chat, "id", None), getattr(chat, "user_id", None)

    async def _tito_mimi_goose_due(self, chat_id, user_id) -> bool:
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
        rate = int(getattr(self.valves, "MIMI_BEAR_RATE", 10) or 0)
        if rate <= 0 or not isinstance(chat_id, str) or not chat_id:
            return False
        return int(hashlib.sha256(chat_id.encode("utf-8")).hexdigest(), 16) % rate == 0

    async def _tito_mimi_inject(self, payload, metadata, user) -> str:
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

    TITO_INTENT_OPENCODE_URL = "https://opencode.ai/inference/go/systemone/v1/systemone"
    TITO_INTENT_OPENROUTER_URL = "https://openrouter.ai/api/v1/systemone"

    TITO_INTENT_RUNGS = (
        ("opencode", "jev-1.14", TITO_INTENT_OPENCODE_URL),
        ("opencode", "gemini-decision-1", TITO_INTENT_OPENCODE_URL),
        ("openrouter", "typesafe/jev-1.14", TITO_INTENT_OPENROUTER_URL),
        ("openrouter", "google/gemini-decision-1", TITO_INTENT_OPENROUTER_URL),
        ("openrouter", "microsoft/microsoft-decision-1.1", TITO_INTENT_OPENROUTER_URL),
    )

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
        return self._tito_profile_flag("intent") and bool(getattr(self.valves, "TITO_INTENT_ENABLED", True))

    TITO_INTENT_KEY_ENV = {
        "opencode": ("TITO_INTENT_OPENCODE_KEY", "OPENCODE_API_KEY"),
        "openrouter": ("TITO_INTENT_OPENROUTER_KEY",),
    }

    def _tito_intent_key(self, host: str) -> str:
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
        raw = str(getattr(self.valves, "TITO_INTENT_SKIP", "") or "")
        return {int(x) for x in raw.replace(" ", "").split(",") if x.isdigit()}

    def _tito_intent_thresholds(self, model: str) -> dict:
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
        out = {}
        for key in keys:
            prob = float(answers[key]["noul"])
            if not 0.0 <= prob <= 1.0:
                raise ValueError("probability out of range")
            out[key] = prob
        return out

    @classmethod
    def _tito_intent_parse_pick(cls, answers: dict) -> dict:
        item = answers["pick"]
        choice = item["choice"]
        if choice not in cls.TITO_INTENT_PICK_CRITERIA:
            raise ValueError("unknown choice")
        probs = item.get("probabilities")
        prob = float(probs[choice]) if isinstance(probs, dict) and choice in probs else 1.0
        return {"choice": choice, "p": prob}

    async def _tito_intent_ask(self, state: list, questions: dict, parse):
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

                    continue
            return None
        except Exception:
            return None

    def _tito_intent_rule(self, p_rw: float, p_vi: float, p_ex: float, model: str) -> str:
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
        if value is None:
            return "-"
        text = f"{float(value):.2f}"
        return text[1:] if text.startswith("0") else text

    def _tito_intent_tag(self, lang: str, via: str, model: str, probs) -> str:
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

    TITO_DECIDE_URL = "https://openrouter.ai/api/alpha/decisions"

    TITO_DECIDE_MODEL = "~typesafe/jev-latest"
    TITO_DECIDE_FALLBACK_MODEL = "microsoft/microsoft-decision-1.1-20261117"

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

    TITO_DECIDE_OUT_FLAGS = {
        "pure_vn": {
            "question": "Is this reply written fully in natural everyday Vietnamese? English is fine only for names, brands, model names, short terms like title or smog, and URLs. Whole English sentences or English quotes make it NOT pure.",
            "criteria": {"yes": "Fully natural Vietnamese apart from names, brands and short terms",
                         "no": "Contains English sentences or quotes, or reads like a translation"},
        },
    }

    TITO_DECIDE_REGEX = {
        "smart_consumer": r"\b(giá|đô|bán|mua|title|tiền|thuế|IRS|marketplace)\b",
        "needs_search": r"\b(bao nhiêu|ở đâu|mới|bây giờ|Fresno|tin)\b",
    }

    TITO_DECIDE_INJECT_MIN = {"smart_consumer": 0.5, "needs_search": 0.25}
    TITO_DECIDE_INJECT_LINES = {
        "smart_consumer": "anh is weighing a purchase. Tito is the friend who knows prices: a fair range first, the one or two things worth checking, and an English line anh can say to bargain, laid out so anh can scan it on his phone, in everyday words. The choice stays anh's.",
        "needs_search": "anh's question touches something local, recent, or past what everyone already knows. Tito looks it up first, then talks like someone who just checked.",
        "casual_chat":"anh is sharing about his day. A good friend hears the specific thing anh said and echoes it back warmly, sometimes with a gentle guess at how it felt (\"chắc anh cũng…\"), brings in what anh shared before, stays curious about one detail (a place, a smell, a meal, a person), and asks one easy question about it. Half-answers are fine. When anh brings up the old days, the friend walks there with him, then back to today.",
    }
    TITO_DECIDE_CASUAL_NO_LINE = "anh is asking about something he wants to know."

    TITO_DECIDE_LOG_NAMES = (
        ("smart_consumer", "sc"),
        ("needs_search", "search"),
        ("casual_chat", "casual"),
    )

    def _tito_decide_key(self) -> str:
        try:
            raw = getattr(self.valves, "TITO_DECIDE_KEY", "") or ""
            key = decrypt_valve_secret(raw).strip()
        except Exception:
            key = ""
        return key or os.environ.get("TITO_DECIDE_KEY", "").strip()

    def _tito_decide_enabled(self) -> bool:
        return (
            self._tito_profile_flag("decide")
            and bool(getattr(self.valves, "TITO_DECIDE", False))
            and bool(self._tito_decide_key())
        )

    def _tito_decide_models(self) -> tuple:
        main = (getattr(self.valves, "TITO_DECIDE_MODEL", "") or "").strip() or self.TITO_DECIDE_MODEL
        fallback = (
            (getattr(self.valves, "TITO_DECIDE_FALLBACK_MODEL", "") or "").strip()
            or self.TITO_DECIDE_FALLBACK_MODEL
        )
        return main, fallback

    @classmethod
    def _tito_decide_post(cls, api_key: str, text: str, flag: str, timeout_s: float, model: str) -> float:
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
        import re as _re
        import unicodedata as _ud

        norm = _ud.normalize("NFC", text or "")
        return 1.0 if _re.search(cls.TITO_DECIDE_REGEX[flag], norm, _re.IGNORECASE) else 0.0

    @classmethod
    def _tito_decide_fallback(cls, text: str, flag: str) -> dict:
        if flag == "casual_chat":
            return {"p": 0.0, "src": "none"}
        return {"p": cls._tito_decide_regex(text, flag), "src": "regex"}

    async def _tito_decide_ask(self, key: str, text: str, flag: str, timeout_s: float):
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

                    continue
            return None
        except Exception:
            return None

    async def _tito_decide_shadow(self, text: str):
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
        return bool(getattr(self.valves, "TITO_DECIDE_INJECT", False)) and self._tito_decide_enabled()

    async def _tito_decide_inject(self, state) -> str:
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
        try:
            key = self._tito_decide_key()
            if not key:
                return None
            return await self._tito_decide_ask(key, text, "pure_vn", self._tito_decide_timeout_s())
        except Exception:
            return None

    async def _tito_decide_out_collect(self, state, guard_trigger: str) -> None:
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

        async def _chunks():
            if text:
                yield {
                    "object": "chat.completion.chunk",
                    "model": model,
                    "choices": [{"index": 0, "delta": {"content": text}, "finish_reason": None}],
                }
            yield {"object": "chat.completion.chunk", "model": model, "choices": [], "usage": usage}

        return _chunks()

    async def _create_payload(
        self,
        body: Dict,
        __metadata__: dict[str, Any],
        __user__: Dict[str, Any],
        __tools__: Optional[Dict[str, Dict[str, Any]]],
        __event_emitter__: Callable[[Dict[str, Any]], Awaitable[None]],
        __files__: Optional[List[Dict[str, Any]]] = None,
    ) -> tuple[dict, dict, List[str]]:
        return await create_request_payload(
            self, body, __metadata__, __user__, __tools__, __event_emitter__, __files__
        )

    _SANITIZE_BLOCK_KEYS = {
        "thinking": {"type", "thinking", "signature"},
        "redacted_thinking": {"type", "data"},
    }

    _SKIP_BLOCK_TYPES = frozenset({"context_cleared"})

    METADATA_PATTERN = re.compile(r"\[\]\(anthropic:([^)]+)\)")
