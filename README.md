# 💪 Fitness Buddy — AI Fitness Coach

A conversational AI fitness coach built with **Python + Streamlit**, powered by **IBM watsonx.ai (Granite model)**.  
Built as part of the AICTE-2026 / IBM SkillsBuild internship project (Problem Statement #13).

## What it does
- Recommends simple home workouts
- Gives motivational tips
- Suggests healthy meal ideas
- Encourages consistency — like a personal coach in your browser

## Tech Stack
| Layer | Technology |
|---|---|
| Frontend | Streamlit (Python) |
| AI Model | IBM Granite via watsonx.ai REST API |
| Auth | IBM IAM token (API Key) |
| Hosting | Streamlit Community Cloud |

## Setup (Local)

1. Clone the repo
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file (copy from `.env.example`):
   ```
   WATSONX_API_KEY=your_ibm_cloud_api_key
   WATSONX_PROJECT_ID=your_project_id
   WATSONX_URL=https://au-syd.ml.cloud.ibm.com
   WATSONX_MODEL_ID=ibm/granite-13b-chat-v2
   ```
4. Run:
   ```bash
   streamlit run app.py
   ```

## Architecture
```
User (Browser)
     │
     ▼
Streamlit App (app.py)
     │  builds prompt + chat history
     ▼
IBM IAM → gets Bearer token
     │
     ▼
watsonx.ai REST API (au-syd)
  └─ ibm/granite-13b-chat-v2
     │
     ▼
AI response → displayed in chat UI
```

## Security
- API Key is stored in `.env` — never committed to Git (`.gitignore` excludes it)
- For cloud deployment, use Streamlit Secrets

## Live Demo
_(Add your Streamlit Cloud URL here after deployment)_
