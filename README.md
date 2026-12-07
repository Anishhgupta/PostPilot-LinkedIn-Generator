# ✦ PostPilot — AI LinkedIn Post Generator

**Better LinkedIn posts, built through feedback.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20AI-5145CD)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?logo=streamlit&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-GPT--OSS%2020B-orange)
![NVIDIA](https://img.shields.io/badge/NVIDIA-Nemotron-76B900?logo=nvidia&logoColor=white)

PostPilot is a LangGraph-powered AI writing assistant that transforms a topic into a professional LinkedIn-style post using optional web research and an iterative writer–reviewer feedback loop. Rather than generating a single response, it evaluates and revises drafts until approved or the configured three-draft limit is reached.

## Features

- **Intelligent drafting:** targets 150–200 words, a strong hook, a clear takeaway and an engaging closing question.
- **Conditional web research:** Tavily supplies fresh context when the writer requests it.
- **Independent review:** a separate NVIDIA model evaluates the draft and provides feedback.
- **Iterative refinement:** conditional graph edges route rejected drafts back to the writer.
- **Bounded revisions:** at most three draft attempts; unapproved output is marked for manual review.
- **Interactive dashboard:** live workflow updates, attempt metrics, editable output and revision history.
- **Export:** download the generated post as a text file. Nothing is automatically published.

## 🚀 Live Demo

Experience PostPilot directly through the deployed Streamlit application.

🔗 **[Launch PostPilot — AI LinkedIn Post Generator](https://postpilot-linkedin-generator-afqkvfplrmmj8mkjb3yeta.streamlit.app/)**

## Screenshots

### 1. Dashboard and topic input

![PostPilot dashboard](docs/screenshots/dashboard.png)

### 2. Generated post and revision history

![Generated post and review status](docs/screenshots/generation-results.png)

The example reached the three-draft limit without approval; the UI correctly warns the user to review the post before publishing. The example statistics are generated content, not independently verified claims.

## Workflow architecture

![PostPilot workflow diagram](docs/architecture.svg)

The writer can request research, receive tool results, and continue drafting. After draft extraction, the reviewer decides whether to accept or request revisions. The workflow stops on approval or after the third draft.

| Component | Responsibility |
|---|---|
| Streamlit | Topic input, live updates, editing, downloads |
| LangGraph | Shared state, conditional routing, feedback loop |
| Groq | Writer using `openai/gpt-oss-20b` |
| Tavily | Optional web search |
| NVIDIA | Reviewer using `nvidia/nemotron-3.5-lightning-30b-a3b` |

## Project structure

```text
linkedin_post_generator/
├── iterative_tools.py
├── linkedin_app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── DEPLOYMENT.md
├── .streamlit/
│   └── secrets.toml.example
└── docs/
    ├── architecture.svg
    ├── architecture.png
    ├── architecture.dot
    └── screenshots/
        ├── dashboard.png
        └── generation-results.png
```

## Getting started

Create or activate a Python 3.12 virtual environment, then install dependencies from the project root:

```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill in the three keys in the local `.env` file using your own provider credentials:

```dotenv
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
NVIDIA_API_KEY=your_nvidia_key
```

Run the web app:

```powershell
python -m streamlit run linkedin_app.py
```

Or use the terminal version:

```powershell
python iterative_tools.py
```

## How to use

1. Enter a post topic, such as "How agentic AI is changing the industry."
2. Click Generate LinkedIn post.
3. Follow the writing, optional research and review stages.
4. Inspect the draft, feedback and approval status.
5. Verify claims, edit the output and download it.

## Deployment

Deploy using [Streamlit Community Cloud](https://share.streamlit.io/). Select the repository, branch `main` and entrypoint `linkedin_app.py`. Add the three API credentials in Advanced settings → Secrets as top-level TOML entries. Never commit actual credentials.

See [DEPLOYMENT.md](DEPLOYMENT.md) for the complete publishing checklist.

<!-- After deployment, add your real public URL here:
[Launch PostPilot](https://YOUR-APP.streamlit.app/)
-->

## Limitations and responsible use

- Review is automated and does not guarantee factual accuracy or publication readiness.
- Web search is optional, and generated claims should be checked against reliable sources.
- Three drafts do not necessarily mean three API calls: tool continuations may add requests.
- Provider quotas and model availability can affect generation. Public deployments share the configured API limits unless access or usage is separately controlled.
- Do not enter confidential information. Prompts and research may be processed by external providers.

## Future improvements

- Structured reviewer output and validation.
- Source links and fact-checking.
- Request budgets and rate-limit handling.
- Optional audience and writing-tone controls.

---

Built with Python, LangGraph, Groq, NVIDIA, Tavily and Streamlit.
