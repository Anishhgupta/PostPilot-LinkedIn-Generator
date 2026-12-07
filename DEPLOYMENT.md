# Publishing PostPilot

## 1. Prepare the folder

Extract the starter kit into the folder containing your existing working iterative_tools.py and linkedin_app.py. The kit does not overwrite either Python file. Ensure the UI imports `from iterative_tools import app as linkedin_graph` and the backend CLI is protected by `if __name__ == "__main__":`. The compiled graph must remain outside that guard.

## 2. Test locally

```powershell
python -m pip install -r requirements.txt
python -m streamlit run linkedin_app.py
```

If .env is not already present, copy .env.example to .env and populate locally. Never paste actual keys into documentation. Stop the local app with Ctrl+C.

## 3. Create a repository

On https://github.com/new create an empty repository named postpilot-linkedin-generator. Do not initialize README, license or gitignore because the project already has documentation. Choose your preferred visibility.

## 4. Push from PowerShell

Run from the project root:

```powershell
git init
git add README.md DEPLOYMENT.md requirements.txt .env.example .gitignore .streamlit/secrets.toml.example docs iterative_tools.py linkedin_app.py
git status --short
git diff --cached --check
git commit -m "Initial commit: PostPilot AI writing assistant"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/postpilot-linkedin-generator.git
git push -u origin main
```

Confirm only intended files are staged. If origin already exists, inspect git remote -v and only change it if necessary. If credentials were ever committed, rotate them immediately; ignoring a tracked file does not remove it from history.

## 5. Streamlit Cloud

Open https://share.streamlit.io/ and connect GitHub. Create a new app from the repository. Use branch main, main file linkedin_app.py, Python 3.12 if available, and a chosen subdomain.

Under Advanced settings → Secrets enter:

```toml
GROQ_API_KEY = "your_actual_groq_key"
TAVILY_API_KEY = "your_actual_tavily_key"
NVIDIA_API_KEY = "your_actual_nvidia_key"
```

Save and deploy. Root-level Streamlit secrets are available as environment variables; dotenv does not need a real .env file on the server. Check deployment logs and test a short topic.

## 6. Add the live URL

Replace the commented demo link in README.md with the actual deployed URL, verify locally, then:

```powershell
git add README.md
git commit -m "Add live Streamlit demo link"
git push
```

## 7. Protect your quotas

Secrets prevent exposing keys in the repository but do not prevent app visitors from consuming your usage limits. Start with a restricted audience, use provider project limits where available, and consider authentication and server-side per-user/shared rate limits before making a public demo. Three draft attempts alone do not cap all API calls.

Official documentation:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management
