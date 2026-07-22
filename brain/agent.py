"""Jarvis's brain — the tool-calling agent, built with LangGraph.

This replaces the old hand-written "call the model, look for tool_calls, run
them, loop" code with a LangGraph *graph*. A quick vocabulary primer, since the
three core LangGraph concepts show up all over this file:

  * **State** — a shared dict that flows through the graph. Every node receives
    it and returns a partial update that gets merged back in. We use the
    built-in ``MessagesState``, whose only field is ``messages`` (the running
    list of the conversation). Its special "reducer" means a node returning
    ``{"messages": [x]}`` *appends* x rather than overwriting the list.

  * **Node** — a function that does one step of work. It takes the state and
    returns an update to it. We have two: ``agent`` (asks GPT-4o what to do
    next) and ``tools`` (actually runs whatever tool the model asked for).

  * **Edge** — a connection saying "after node A, go to node B". A *conditional*
    edge picks the next node at runtime. Ours looks at the model's last message:
    if it contains tool calls we go to ``tools``; otherwise we're done.

Wired together, those form the classic agent loop:

    START -> agent -> (tool calls?) --yes--> tools --> agent --> ...
                             |
                             no
                             v
                            END

Memory (the old manual ``self._history`` list) is now handled by a LangGraph
**checkpointer**: after every step it saves the state under a ``thread_id``, so
the next ``process()`` call automatically continues the same conversation.
"""

import uuid

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, trim_messages
from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from config import OPENAI_API_KEY, OPENAI_MODEL
from brain.tools_lc import ALL_TOOLS

SYSTEM_PROMPT = """You are Jarvis, a concise and helpful voice-activated AI assistant running on macOS.
Always respond in English only, regardless of the language the user speaks.
You respond in short, natural spoken sentences — no markdown, no bullet points, no lists.
When the user asks you to do something, use the appropriate tool and confirm what you did.
If a tool returns an error, tell the user plainly what went wrong.
Keep every response under 3 sentences."""

# Keep at most the last 10 turns (user + assistant = 2 messages each) in context,
# matching the old MAX_HISTORY_TURNS behaviour.
MAX_HISTORY_TURNS = 10
MAX_MESSAGES = MAX_HISTORY_TURNS * 2


def _build_graph():
    """Construct and compile the LangGraph agent loop once, at import time."""

    # The LLM, with our tools attached. bind_tools() tells the model which
    # functions exist and hands it their schemas (from brain/tools_lc.py).
    llm = ChatOpenAI(model=OPENAI_MODEL, api_key=OPENAI_API_KEY, max_tokens=512)
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    # --- Node 1: the "agent" — decide what to do next -----------------------
    def agent_node(state: MessagesState) -> dict:
        # Trim to the most recent turns so context stays bounded. start_on="human"
        # guarantees the trimmed history never begins on an orphaned tool/AI
        # message (OpenAI rejects a tool result with no preceding tool call).
        recent = trim_messages(
            state["messages"],
            strategy="last",
            token_counter=len,       # count *messages*, not tokens
            max_tokens=MAX_MESSAGES,
            start_on="human",
            include_system=False,    # we add the system prompt ourselves below
        )
        result = llm_with_tools.invoke([SystemMessage(content=SYSTEM_PROMPT)] + recent)

        # Log tool calls for parity with the old loop's debug output.
        for tc in getattr(result, "tool_calls", None) or []:
            print(f"[brain] Tool call: {tc['name']}({tc['args']})")

        # Returning {"messages": [...]} appends to the running conversation.
        return {"messages": [result]}

    # --- Node 2: the "tools" — run whatever the agent asked for -------------
    # ToolNode is a prebuilt node that reads the tool calls from the last
    # message, executes the matching tools, and appends their results.
    raw_tool_node = ToolNode(ALL_TOOLS)

    def tools_node(state: MessagesState) -> dict:
        out = raw_tool_node.invoke(state)
        for m in out["messages"]:
            print(f"[brain] Tool result: {m.content}")
        return out

    # --- Assemble the graph -------------------------------------------------
    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", tools_node)

    builder.add_edge(START, "agent")           # always start by asking the model
    # Conditional edge: tools_condition returns "tools" if the model requested a
    # tool, or END otherwise. That's the whole plan/act/observe branch.
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")          # after running tools, ask again

    # MemorySaver is an in-process checkpointer: it persists the state per
    # thread_id so conversations survive across process() calls.
    return builder.compile(checkpointer=MemorySaver())


# Build the graph once and share it; conversations are isolated by thread_id.
_GRAPH = _build_graph()


class JarvisAgent:
    """Public interface used by main.py — unchanged from the old version."""

    def __init__(self):
        if not OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not set. Add it to your .env file.")
        self._graph = _GRAPH
        # Each agent instance gets its own conversation thread. Clearing memory
        # is as simple as switching to a brand-new thread_id.
        self._thread_id = uuid.uuid4().hex

    def clear_history(self):
        self._thread_id = uuid.uuid4().hex
        print("[brain] Conversation history cleared.")

    def process(self, user_text: str) -> str:
        try:
            config = {"configurable": {"thread_id": self._thread_id}}
            result = self._graph.invoke(
                {"messages": [HumanMessage(content=user_text)]},
                config,
            )
            reply = (result["messages"][-1].content or "").strip()
            return reply or "I'm not sure how to respond to that."
        except Exception as e:
            print(f"[brain] Error: {e}")
            return "I'm having trouble connecting right now. Please try again."
