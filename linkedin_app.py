"""Streamlit frontend for the LangGraph LinkedIn Post Generator.

Keep this file beside iterative_tools.py. The backend must expose the
compiled graph as ``app`` and keep CLI input under __main__.
"""

import html
import re
from uuid import uuid4

import streamlit as st

from iterative_tools import app as linkedin_graph

st.set_page_config(
    page_title="PostPilot | LinkedIn Post Generator",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
            radial-gradient(ellipse 850px 460px at 95% -5%, rgba(85, 93, 220, .16), transparent 70%),
            radial-gradient(ellipse 650px 360px at 10% 2%, rgba(0, 179, 184, .07), transparent 70%),
            #0b1020;
        color: #eef2fc;
    }
    .block-container {
        max-width: 1160px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    section[data-testid="stSidebar"] {
        background: #0e1629;
        border-right: 1px solid rgba(166, 183, 219, .12);
    }
    .hero {
        background: linear-gradient(118deg, rgba(39, 53, 96, .87), rgba(26, 35, 64, .7));
        border: 1px solid rgba(150, 170, 234, .21);
        border-radius: 22px;
        padding: 30px 34px;
        margin-bottom: 24px;
    }
    .eyebrow {
        color: #a7c0ff;
        letter-spacing: .17em;
        font-size: .73rem;
        font-weight: 700;
        text-transform: uppercase;
        margin-bottom: 9px;
    }
    .hero h1 {
        color: #f6f8ff;
        font-size: clamp(2rem, 4vw, 3.1rem);
        line-height: 1.13;
        margin: 0 0 12px;
        font-weight: 760;
        letter-spacing: -.04em;
    }
    .hero p {color: #b7c3df; margin: 0; font-size: 1rem; max-width: 690px; line-height: 1.7;}
    .stages {display: grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap: 12px; margin-bottom: 24px;}
    .stage {
        border: 1px solid rgba(160, 181, 227, .17);
        background: rgba(25, 34, 59, .67);
        border-radius: 15px; padding: 15px 17px;
    }
    .stage-kicker {font-size: .72rem; font-weight: 700; color: #94a6cc; letter-spacing: .12em;}
    .stage-name {font-size: 1.03rem; font-weight: 700; color: #f1f4ff; margin-top: 5px;}
    .stage-info {font-size: .83rem; color: #a2b1cf; margin-top: 4px;}
    .section-label {font-size: 1.1rem; font-weight: 700; color: #eff3ff; margin-bottom: 10px;}
    .post-preview {
        padding: 21px 24px;
        border-radius: 15px;
        border: 1px solid rgba(163, 182, 227, .17);
        background: rgba(20, 28, 50, .75);
        white-space: pre-wrap;
        line-height: 1.8;
        font-size: .96rem;
        overflow-wrap: anywhere;
    }
    .small-note {color: #a7b6d5; font-size: .84rem; line-height: 1.65;}
    .sidebar-logo {font-size: 1.45rem; font-weight: 800; color: #ecf2ff; letter-spacing: -.04em;}
    .sidebar-sub {font-size: .8rem; color: #91a5cf; padding-top: 3px;}
    @media (max-width: 690px) {
        .hero {padding: 22px 20px;}
        .stages {grid-template-columns: 1fr;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)


if "linkedin_result" not in st.session_state:
    st.session_state.linkedin_result = None


def generate_post(topic: str) -> dict:
    """Execute the real LangGraph once and collect node-level progress."""
    initial_state = {
        "topic": topic,
        "messages": [],
        "draft": "",
        "review_feedback": "",
        "is_approved": False,
        "attempts": 0,
    }

    attempts = 0
    searches = 0
    draft = ""
    feedback = ""
    approved = False
    history = []

    with st.status("Starting the agent workflow...", expanded=True) as status:
        try:
            for update in linkedin_graph.stream(
                initial_state,
                stream_mode="updates",
                config={"recursion_limit": 30},
            ):
                if not isinstance(update, dict):
                    continue

                for node, data in update.items():
                    if not isinstance(data, dict):
                        continue

                    if node == "writer":
                        attempts = data.get("attempts", attempts)
                        messages = data.get("messages") or []
                        last = messages[-1] if messages else None

                        if getattr(last, "tool_calls", None):
                            st.write("🔎 Writer requested current information from Tavily.")
                        else:
                            st.write("✍️ Writer completed a response.")

                    elif node == "tools":
                        searches += 1
                        st.write("🌐 Research results received; writer is continuing.")

                    elif node == "extract_draft":
                        draft = str(data.get("draft", "")).strip()
                        st.write(f"📝 Draft {attempts} is ready for review.")

                    elif node == "reviewer":
                        feedback = str(data.get("review_feedback", "")).strip()
                        approved = bool(data.get("is_approved", False))
                        history.append(
                            {
                                "attempt": attempts,
                                "draft": draft,
                                "feedback": feedback,
                                "approved": approved,
                            }
                        )
                        if approved:
                            st.write(f"✅ NVIDIA approved draft {attempts}.")
                        else:
                            st.write(f"🔄 NVIDIA requested revisions to draft {attempts}.")

            if not draft:
                raise RuntimeError("The graph finished without producing a post.")

            status.update(
                label="Generation finished — post is ready",
                state="complete",
                expanded=False,
            )

        except Exception:
            status.update(
                label="Generation stopped",
                state="error",
                expanded=True,
            )
            raise

    return {
        "topic": topic,
        "draft": draft,
        "attempts": attempts,
        "searches": searches,
        "feedback": feedback,
        "approved": approved,
        "history": history,
        "run_id": uuid4().hex[:10],
    }


with st.sidebar:
    st.markdown('<div class="sidebar-logo">✦ PostPilot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">AI LinkedIn Post Generator</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown("**Your agent team**")
    st.markdown("**✍️ Groq Writer**  \n`openai/gpt-oss-20b`")
    st.markdown("**🔎 Tavily Research**  \nSearches when needed")
    st.markdown("**🧠 NVIDIA Reviewer**  \n`nemotron-3.5-lightning-30b-a3b`")

    st.divider()
    st.caption("HOW IT WORKS")
    st.markdown("Writer → optional research → reviewer → revision (up to 3 drafts).")
    st.caption("The workflow makes API requests only after you press Generate.")

    if st.button("Clear current result", use_container_width=True):
        st.session_state.linkedin_result = None
        st.rerun()


st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">LangGraph · multi-agent writing</div>
        <h1>Better LinkedIn posts,<br>built through feedback.</h1>
        <p>Share a topic. Groq writes, Tavily researches when needed, and an NVIDIA reviewer
        critiques each draft until it is approved or reaches three attempts.</p>
    </div>
    <div class="stages">
        <div class="stage"><div class="stage-kicker">STEP 01</div><div class="stage-name">✍️ Write</div><div class="stage-info">Draft a clear, engaging post</div></div>
        <div class="stage"><div class="stage-kicker">STEP 02</div><div class="stage-name">🔎 Research</div><div class="stage-info">Search the web when useful</div></div>
        <div class="stage"><div class="stage-kicker">STEP 03</div><div class="stage-name">🧠 Review</div><div class="stage-info">Refine through agent feedback</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-label">Create a new post</div>', unsafe_allow_html=True)
with st.form("post_form", clear_on_submit=False):
    topic = st.text_area(
        "What should your post be about?",
        placeholder="e.g. How agentic AI is changing the future of work",
        height=115,
        max_chars=500,
    )
    st.caption("The writer targets a 150–200 word post with a strong hook and no hashtags.")
    submitted = st.form_submit_button(
        "✦ Generate LinkedIn post", type="primary", use_container_width=True
    )

if submitted:
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        st.warning("Enter a topic before generating a post.")
    else:
        st.session_state.linkedin_result = None
        try:
            st.session_state.linkedin_result = generate_post(cleaned_topic)
        except Exception as exc:
            st.error(f"Generation failed: {type(exc).__name__}: {exc}")
            st.caption("Check your Groq, NVIDIA, and Tavily API keys and provider limits.")

result = st.session_state.linkedin_result
if result:
    st.divider()
    st.markdown('<div class="section-label">Your generated post</div>', unsafe_allow_html=True)

    main_col, details_col = st.columns([1.75, 1], gap="large")

    with main_col:
        editor_key = f"post_editor_{result['run_id']}"
        edited_post = st.text_area(
            "Edit and copy your post",
            value=result["draft"],
            key=editor_key,
            height=360,
        )
        safe_topic = re.sub(r"[^a-z0-9]+", "-", result["topic"].lower()).strip("-")[:36]
        safe_topic = safe_topic or "linkedin-post"
        st.download_button(
            "⬇ Download post (.txt)",
            data=edited_post,
            file_name=f"{safe_topic}.txt",
            mime="text/plain",
            use_container_width=True,
        )
        with st.expander("Preview as formatted text"):
            st.markdown(
                f'<div class="post-preview">{html.escape(edited_post)}</div>',
                unsafe_allow_html=True,
            )

    with details_col:
        st.markdown("**Generation overview**")
        st.metric("Draft attempts", f"{result['attempts']} / 3")
        st.metric("Web searches", result["searches"])
        if result["approved"]:
            st.success("Approved by NVIDIA reviewer")
        else:
            st.warning("Reached the review limit — revise before posting")
        st.caption("Reviewer approval is an automated assessment, not a guarantee of accuracy.")
        st.markdown("**Most recent reviewer feedback**")
        st.write(result["feedback"] or "No feedback returned.")

    if result["history"]:
        st.subheader("Revision history")
        for index, item in enumerate(result["history"]):
            verdict = "Approved" if item["approved"] else "Needs revision"
            with st.expander(
                f"Draft {item['attempt']} · {verdict}",
                expanded=index == len(result["history"]) - 1,
            ):
                st.markdown("**Reviewer feedback**")
                st.write(item["feedback"] or "No feedback supplied.")
                st.markdown("**Draft submitted for review**")
                st.code(item["draft"], language=None)

st.caption("Powered by LangGraph, Groq, Tavily, NVIDIA NIM, and Streamlit.")
