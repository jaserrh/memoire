import json
import os
from datetime import datetime, timezone as dt_timezone
from typing import Annotated, List, TypedDict
import operator

from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

from .chroma_utils import search_similar_documents

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GEMINI_API_KEY", "")

# Runtime collection name holder
_current_collection = ["general_collection"]

RELEVANCE_THRESHOLD = 0.7


# ── Tool Definition ──────────────────────────────────────────────────────────

class SearchCourseInput(BaseModel):
    query: str = Field(..., description="The search query to find relevant course content")


@tool(args_schema=SearchCourseInput)
def search_in_course(query: str) -> list:
    """Search in the uploaded course content to find relevant information."""
    collection_name = _current_collection[0]
    results = search_similar_documents(query=query, top_k=3, collection_name=collection_name)

    relevant = [r for r in results if r["score"] < RELEVANCE_THRESHOLD]

    print(f"\n🔍 search_in_course")
    print(f"🔎 query: {query}")
    print(f"📊 {len(results)} résultats, {len(relevant)} pertinents (seuil: {RELEVANCE_THRESHOLD})")
    for r in results:
        status = "✅" if r["score"] < RELEVANCE_THRESHOLD else "❌"
        preview = r["content"][:80].replace("\n", " ")
        print(f"   {status} score={r['score']:.4f} | {preview}")

    return results


TOOLS = {
    search_in_course.name: search_in_course,
}


# ── Agent State ──────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[list, operator.add]


# ── Build Agent ──────────────────────────────────────────────────────────────

def build_agent(model_name: str = "gemini-3-flash") -> StateGraph:
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0,
        max_tokens=None,
        timeout=None,
        max_retries=2,
    )

    llm = llm.bind_tools([search_in_course])

    def llm_node(state: AgentState):
        resp = llm.invoke(state["messages"])
        return {"messages": [resp]}

    def tool_node(state: AgentState):
        last = state["messages"][-1]
        out: List[ToolMessage] = []
        for call in getattr(last, "tool_calls", []):
            res = TOOLS[call["name"]].invoke(call["args"])
            out.append(ToolMessage(
                tool_call_id=call["id"],
                name=call["name"],
                content=json.dumps(res, ensure_ascii=False)
            ))
        return {"messages": out}

    def needs_tool(state: AgentState) -> bool:
        return bool(state["messages"][-1].tool_calls)

    g = StateGraph(AgentState)
    g.add_node("LLM", llm_node)
    g.add_node("TOOLS", tool_node)
    g.add_conditional_edges("LLM", needs_tool, {True: "TOOLS", False: END})
    g.add_edge("TOOLS", "LLM")
    g.set_entry_point("LLM")
    return g.compile()


# ── Streaming Helper ─────────────────────────────────────────────────────────

def iter_text_from_chunk(chunk) -> str:
    c = getattr(chunk, "content", None)
    if not c:
        return ""
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "".join(
            p.get("text", "") for p in c
            if isinstance(p, dict) and p.get("type") == "text"
        )
    return str(c)


SYSTEM_PROMPT = """You are a "Study With Me" assistant. The user has uploaded a course and you help them understand it.

Your capabilities:
- Summarize sections of the course
- Explain concepts in simple terms
- Generate exercises and practice questions
- Create exam-style questions
- Answer questions based on the course content

IMPORTANT:
- Always use the search_in_course tool to find relevant content before answering
- Generate rich, reformulated queries when searching (use synonyms, related keywords)
- Generate only 1 tool call at a time
- Base your answers on the actual course content found
- If the course doesn't cover a topic, say so honestly
- Answer in the same language the user uses
"""


def agentic_stream(user_query: str, conversation_id: int, chat_history: list = None):
    """Stream agent responses for a conversation."""
    _current_collection[0] = f"conv_{conversation_id}"

    model_name = "gemini-2.5-flash"
    time_message = f"Current UTC time: {datetime.now(dt_timezone.utc):%A, %B %d, %Y %H:%M UTC}."

    print("\n" + "=" * 60)
    print("NOUVELLE QUESTION")
    print(f"  User: {user_query}")
    print(f"  Session: conv_{conversation_id}")

    msgs = [
        SystemMessage(content=SYSTEM_PROMPT),
        SystemMessage(content=time_message, name="developer"),
    ]

    # Add chat history
    if chat_history:
        print(f"  Historique: {len(chat_history)} messages")
        for msg in chat_history:
            if msg["role"] == "user":
                msgs.append(HumanMessage(content=msg["content"]))
            else:
                from langchain_core.messages import AIMessage
                msgs.append(AIMessage(content=msg["content"]))
    else:
        print("  Historique: 0 messages")

    msgs.append(HumanMessage(content=user_query))
    print("  Appel de l'agent...")

    agent = build_agent(model_name)
    full_response = []

    for chunk, meta in agent.stream(
        {"messages": msgs},
        stream_mode="messages",
    ):
        if isinstance(chunk, ToolMessage):
            continue

        text = iter_text_from_chunk(chunk)
        if text:
            full_response.append(text)
            yield text

    # Log the response
    response_text = "".join(full_response)
    preview = response_text[:200].replace("\n", " ")
    print(f"\n  Reponse: {preview}")
    print("=" * 60)
