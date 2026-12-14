"""《图解 GCode》配套实验，基于公开版 e480127。只用本地合成输入和临时目录。"""

import asyncio, json, hashlib, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock
from gcode.agent import Agent
from gcode.teams.mailbox import Mailbox, create_message
from gcode.client import LLMClient
from gcode.serialization import (
    build_anthropic_messages,
    build_openai_input,
    build_chat_completion_messages,
)
from gcode.conversation import ConversationManager, Message, ToolResultBlock
from gcode.context.manager import (
    apply_tool_result_budget,
    create_replacement_state,
    compute_compact_threshold,
)
from gcode.tools import create_default_registry, ToolRegistry
from gcode.tools.base import ToolCallComplete, StreamEnd, TextDelta
from gcode.tools.impl.tool_search import ToolSearchParams, ToolSearchTool
from gcode.tools.read_file import ReadFile
from gcode.mcp.tool_wrapper import MCPToolWrapper
from gcode.memory.recall import find_relevant_memories
from gcode.runtime.tool_ledger import ToolLedger
from gcode.tools.base import ToolResult

out = {}


class Fixture(LLMClient):
    """固定模型响应，并捕获实际送回第二轮的对话。"""

    def __init__(self, final):
        self.final = final
        self.requests = []

    async def stream(self, conversation, system="", tools=None):
        self.requests.append(build_anthropic_messages(conversation.history))
        if len(self.requests) == 2 and self.final == "end_turn":
            pair = conversation.history[-2:]
            self.encoded = {
                key: adapter(pair)
                for key, adapter in [
                    ("anthropic", build_anthropic_messages),
                    ("openai", build_openai_input),
                    ("openai-compat", build_chat_completion_messages),
                ]
            }
        if len(self.requests) == 1:
            yield ToolCallComplete(
                "t1", "ReadFile", {"file_path": "README.md", "limit": 1}
            )
            yield StreamEnd(self.final, input_tokens=10, output_tokens=4)
        else:
            yield TextDelta("一切正常。")
            yield StreamEnd("end_turn", input_tokens=15, output_tokens=3)


async def one(p, mode):
    """统计真正进入读文件工具的次数，不用事件数代替。"""
    p.mkdir()
    if mode != "missing":
        (p / "README.md").write_text("# GCode 734\nline 2")
    reg = create_default_registry()
    t = reg.get("ReadFile")
    old = t.execute
    n = 0

    async def count(*args, **kw):
        nonlocal n
        n += 1
        return await old(*args, **kw)

    t.execute = count
    c = Fixture("aborted" if mode == "aborted" else "end_turn")
    a = Agent(c, reg, "anthropic", work_dir=str(p))
    hist = ConversationManager()
    hist.add_user_message("read the first line of README.md")
    events = []
    async for e in a.run(hist):
        events.append(e)
    x = {
        "name": mode,
        "calls": len(c.requests),
        "execute": n,
        "stop": a.last_stop_reason,
        "events": [type(e).__name__ for e in events],
        "result": [],
    }
    for e in events:
        if type(e).__name__ == "ToolResultEvent":
            x["result"].append(
                [e.tool_id, e.is_error, e.output.replace(str(p), "demo")]
            )
        elif type(e).__name__ == "LoopComplete":
            x["turns"] = e.total_turns
    if len(c.requests) > 1:
        r = c.requests[-1][-1]["content"]
        x["wire"] = [q for q in r if q.get("type") == "tool_result"][0]
        x["wire"]["content"] = x["wire"]["content"].replace(str(p), "demo")
        assert x["wire"]["is_error"] == (mode == "missing")
    if mode == "exists":
        out["protocols"] = c.encoded
    return x


def encode(item):
    return json.dumps(item, ensure_ascii=False, separators=(",", ":")).encode()


async def main(p):
    """分别运行循环、工具发现、输出预算和记忆选择实验。"""
    out["loop"] = [
        await one(p / mode, mode) for mode in ["exists", "missing", "aborted"]
    ]
    reg = ToolRegistry()
    reg.register(ReadFile())
    s = ToolSearchTool(reg)
    reg.register(s)
    for action in ("lookup", "list"):
        obj = SimpleNamespace(
            name=action,
            description="Query invoices",
            inputSchema={
                "type": "object",
                "properties": {"id": {"type": "string"}},
                "required": ["id"],
            },
        )
        reg.register(MCPToolWrapper("billing", obj, MagicMock()))

    def describe():
        d = reg.get_all_schemas("anthropic")
        return [
            len(encode(d)),
            [x["name"] for x in d],
            reg.get_deferred_tool_names(),
            hashlib.sha256(encode(d)).hexdigest()[:10],
        ]

    out["discover"] = [describe()]
    for i in range(2):
        result = await s.execute(ToolSearchParams(query="select:mcp_billing_lookup"))
        out["discover"].append(describe())
        assert "mcp_billing_lookup" in result.output
    out["budget"] = []
    for ii, ls in enumerate(
        [(50000,), (50001,), (50000,) * 4, (50000,) * 4 + (1,), (50000,) * 5]
    ):
        conv = ConversationManager()
        conv.history.append(
            Message(
                role="user",
                content="",
                tool_results=[
                    ToolResultBlock("t" + str(k + 1), "中" * l)
                    for k, l in enumerate(ls)
                ],
            )
        )
        state = create_replacement_state()
        view, rs = apply_tool_result_budget(conv, p / f"budget{ii}", state)
        stripped = [x.tool_use_id for x in rs]
        out["budget"].append(
            [
                list(ls),
                stripped,
                sum(len(x.content) for x in conv.history[0].tool_results),
            ]
        )
    out["t"] = [
        compute_compact_threshold(128000),
        compute_compact_threshold(128000, manual=True),
    ]
    for scope in ("user", "project"):
        f = p / scope
        f.mkdir()
        (f / "export.md").write_text(
            "---\nname: export\ndescription: "
            + scope
            + " item\ntype: project\n---\n"
            + scope
            + " only"
        )
        for j in range(6):
            (f / ("r" + str(j) + ".md")).write_text(
                "---\nname: r\ndescription: example\ntype: project\n---\nhello"
            )

    async def select(a, b):
        return json.dumps(
            {
                "selected_memories": ["export.md"]
                + ["r" + str(j) + ".md" for j in range(6)]
                + ["notreal.md"]
            }
        )

    r = await find_relevant_memories(
        query="invoice",
        user_mem_dir=p / "user",
        project_mem_dir=p / "project",
        recent_tools=None,
        already_surfaced=None,
        selector=select,
    )
    out["recall"] = [str(Path(x.path).relative_to(p)) for x in r]
    return out




def storage_experiments(root):
    """重开 SQLite 账本，以独立列表计数模拟的外部效果。"""
    box = Mailbox(root / "team")
    m = create_message("tests", "lead", "failed")
    box.write("lead", m)
    box.write("lead", m)
    first = len(box.claim("lead", "w1", ttl=0.001))
    import time

    time.sleep(0.03)
    fallback = Mailbox(root / "team")
    late = len(fallback.claim("lead", "w2"))
    wrong = fallback.ack("lead", m.id, "w2")
    valid = box.ack("lead", m.id, "w1")
    box.write("lead", m)
    pending = len(box.read("lead"))
    out["mail"] = [first, late, wrong, valid, pending]
    assert out["mail"] == [1, 0, False, True, 0]
    r = []
    for k in ("before", "after", "done", "known_error"):
        path = root / k / "calls.db"
        a = ToolLedger(path)
        received = []
        args = {"id": "x", "body": "hello"}
        assert a.begin("s", "t1", "SaveDraft", args, "write") is None
        if k in ("after", "done"):
            received.append("x")
        if k == "done":
            a.finish("s", "t1", ToolResult("saved"))
        if k == "known_error":
            a.finish("s", "t1", ToolResult("invalid", True))
        again = ToolLedger(path)
        before = again.list("s")[0]["state"]
        for i in range(2):
            old = again.begin(
                "s", "t1", "SaveDraft", dict(reversed(list(args.items()))), "write"
            )
            if old is None:
                received.append("x")
        r.append(
            [
                k,
                before,
                len(received),
                old.is_error,
                (old.details or {}).get("delivery_state"),
                old.output,
            ]
        )
    out["ledger"] = r
    assert [t[2] for t in r] == [0, 1, 1, 0]
    assert [t[1] for t in r] == ["dispatching", "dispatching", "completed", "completed"]


def run():
    with tempfile.TemporaryDirectory() as td:
        storage_experiments(Path(td))
        data = asyncio.run(main(Path(td)))
        assert [v["execute"] for v in data["loop"]] == [1, 1, 0]
        assert [v["stop"] for v in data["loop"]] == ["completed", "completed", "failed"]
        assert [len(v[1]) for v in data["budget"]] == [0, 1, 0, 1, 2]
        assert len(data["recall"]) == 7
        text = json.dumps(data, ensure_ascii=False, indent=2)
        assert str(Path(td)) not in text
        print(text)


if __name__ == "__main__":
    run()
