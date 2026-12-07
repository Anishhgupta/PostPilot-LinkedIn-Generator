
import re
from typing import TypedDict, Annotated

from dotenv import load_dotenv
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_nvidia_ai_endpoints import ChatNVIDIA


load_dotenv()




search_tool = TavilySearch(max_results=3)
tools = [search_tool]

writerllm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.7,
)

writerllm_with_tools = writerllm.bind_tools(tools)

reviewerllm = ChatNVIDIA(
    model="nvidia/nemotron-3.5-lightning-30b-a3b",
    temperature=0.2,
)




class State(TypedDict):
    topic: str
    messages: Annotated[list[BaseMessage], add_messages]
    draft: str
    review_feedback: str
    is_approved: bool
    attempts: int




WRITER_SYSTEM_PROMPT = """
You are an expert LinkedIn content writer.

Write engaging, professional LinkedIn posts about the given topic.

If the topic requires current information, statistics, or
recent trends, use the available web search tool.

When search results are already available, use them to write
the post rather than searching for the same information again.

If a previous draft was rejected, carefully address all
reviewer feedback.

Writing requirements:
1. Strong hook in the first line.
2. One clear, valuable takeaway.
3. Short, easy-to-read paragraphs.
4. Approximately 150-200 words.
5. Professional but natural tone.
6. End with a question or call to action.
7. Do not use hashtags.
8. Do not invent facts or statistics.

Return only the LinkedIn post when finished.
"""


def writer_node(state: State) -> dict:
    messages = list(state.get("messages", []))
    attempts = state.get("attempts", 0)

    # Returning from Tavily: continue the SAME draft attempt.
    if messages and isinstance(messages[-1], ToolMessage):
        print("\nUsing Tavily search results...")

        response = writerllm_with_tools.invoke(
            [
                SystemMessage(content=WRITER_SYSTEM_PROMPT),
                *messages,
            ]
        )

        return {"messages": [response]}

    
    attempts += 1
    topic = state["topic"]

    print(f"\nWriting draft {attempts}/3...")

    if attempts == 1:
        user_message = (
            f"Write a LinkedIn post about: {topic}. "
            "Search for fresh information if needed."
        )
    else:
        feedback = state.get("review_feedback", "")

        user_message = (
            f"Rewrite the LinkedIn post about '{topic}'.\n\n"
            f"Reviewer feedback:\n{feedback}\n\n"
            "Fix the issues and produce a better draft."
        )

    human_message = HumanMessage(content=user_message)

    response = writerllm_with_tools.invoke(
        [
            SystemMessage(content=WRITER_SYSTEM_PROMPT),
            *messages,
            human_message,
        ]
    )

    return {
        "messages": [human_message, response],
        "attempts": attempts,
    }



def extract_draft_node(state: State) -> dict:
    messages = state.get("messages", [])

    if not messages:
        raise ValueError("Writer produced no messages.")

    last_message = messages[-1]

    draft = last_message.content

    if not isinstance(draft, str):
        draft = str(draft)

    if not draft.strip():
        raise ValueError("Writer produced an empty draft.")

    print("\n" + "-" * 55)
    print("GENERATED DRAFT")
    print("-" * 55)
    print(draft)
    print("-" * 55)

    return {"draft": draft}



REVIEWER_SYSTEM_PROMPT = """
You are a strict LinkedIn content reviewer.

Evaluate the post using these criteria:

1. Strong hook in the first line.
2. One clear, valuable takeaway.
3. Short, readable paragraphs.
4. Approximately 150-200 words.
5. Ends with a question or CTA.
6. Professional but human tone.
7. No hashtags.

Respond using exactly this format:

VERDICT: APPROVED or REJECTED
FEEDBACK: One short paragraph explaining your decision.

Approve only if the post genuinely meets the criteria.
"""


def reviewer_node(state: State) -> dict:
    draft = state["draft"]

    print("\nReviewing draft...")

    response = reviewerllm.invoke(
        [
            SystemMessage(content=REVIEWER_SYSTEM_PROMPT),
            HumanMessage(
                content=f"Review this LinkedIn post:\n\n{draft}"
            ),
        ]
    )

    review_text = str(response.content).strip()

    # Explicitly parse the verdict.
    match = re.search(
        r"(?im)^VERDICT:\s*(APPROVED|REJECTED)\s*$",
        review_text,
    )

    is_approved = (
        match is not None
        and match.group(1).upper() == "APPROVED"
    )

    feedback_match = re.search(
        r"(?is)FEEDBACK:\s*(.*)",
        review_text,
    )

    feedback = (
        feedback_match.group(1).strip()
        if feedback_match
        else review_text
    )

    verdict = "APPROVED" if is_approved else "REJECTED"

    print(f"\nVerdict: {verdict}")
    print(f"Feedback: {feedback}")

    return {
        "review_feedback": feedback,
        "is_approved": is_approved,
    }


# -----------------------------
# 6. Routing
# -----------------------------

def should_use_tool(state: State):
    messages = state.get("messages", [])

    if not messages:
        raise ValueError(
            "Writer returned no messages. Cannot route."
        )

    last_message = messages[-1]

    if getattr(last_message, "tool_calls", None):
        return "tools"

    return "extract_draft"


def should_stop_looping(state: State):
    if state["is_approved"]:
        print("\nDraft approved. Stopping loop.")
        return END

    if state["attempts"] >= 3:
        print("\nMaximum attempts reached. Stopping loop.")
        return END

    return "writer"



graph = StateGraph(State)

graph.add_node("writer", writer_node)
graph.add_node("tools", ToolNode(tools))
graph.add_node("extract_draft", extract_draft_node)
graph.add_node("reviewer", reviewer_node)

graph.add_edge(START, "writer")

graph.add_conditional_edges(
    "writer",
    should_use_tool,
    {
        "tools": "tools",
        "extract_draft": "extract_draft",
    },
)


graph.add_edge("tools", "writer")

graph.add_edge("extract_draft", "reviewer")

graph.add_conditional_edges(
    "reviewer",
    should_stop_looping,
    {
        "writer": "writer",
        END: END,
    },
)

app = graph.compile()




