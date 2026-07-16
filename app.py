import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── credentials ──────────────────────────────────────────────
API_KEY    = os.getenv("WATSONX_API_KEY")
PROJECT_ID = os.getenv("WATSONX_PROJECT_ID")
BASE_URL   = os.getenv("WATSONX_URL", "https://au-syd.ml.cloud.ibm.com")
MODEL_ID   = os.getenv("WATSONX_MODEL_ID", "ibm/granite-13b-chat-v2")

SYSTEM_PROMPT = """You are Fitness Buddy, a friendly and motivating AI fitness coach.
You recommend simple home workouts, give motivational tips, suggest healthy meal ideas,
and encourage the user to stay consistent. Keep replies short, warm, and practical.
Never recommend anything dangerous. Always remind the user to consult a doctor for
medical issues."""

# ── get IAM token (cached per session) ───────────────────────
@st.cache_data(ttl=3000)
def get_iam_token(api_key):
    resp = requests.post(
        "https://iam.cloud.ibm.com/identity/token",
        data={"grant_type": "urn:ibm:params:oauth:grant-type:apikey", "apikey": api_key},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

# ── call watsonx.ai ───────────────────────────────────────────
def ask_watsonx(conversation_history):
    token = get_iam_token(API_KEY)

    # Build a simple prompt from history
    prompt_parts = [f"<|system|>\n{SYSTEM_PROMPT}\n"]
    for msg in conversation_history:
        role = "user" if msg["role"] == "user" else "assistant"
        prompt_parts.append(f"<|{role}|>\n{msg['content']}\n")
    prompt_parts.append("<|assistant|>\n")
    full_prompt = "".join(prompt_parts)

    payload = {
        "model_id": MODEL_ID,
        "input": full_prompt,
        "parameters": {
            "decoding_method": "greedy",
            "max_new_tokens": 400,
            "stop_sequences": ["<|user|>", "<|system|>"],
        },
        "project_id": PROJECT_ID,
    }

    resp = requests.post(
        f"{BASE_URL}/ml/v1/text/generation?version=2023-05-29",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    text = resp.json()["results"][0]["generated_text"].strip()
    for tag in ["<|assistant|>", "<|user|>", "<|system|>"]:
        text = text.replace(tag, "")
    return text.strip()

# ── UI ────────────────────────────────────────────────────────
st.set_page_config(page_title="Fitness Buddy 💪", page_icon="💪")
st.title("💪 Fitness Buddy")
st.caption("Your AI-powered home fitness & wellness coach — powered by IBM watsonx.ai")

if not API_KEY or not PROJECT_ID:
    st.error("Missing credentials. Add WATSONX_API_KEY and WATSONX_PROJECT_ID to your .env file.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

# show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# user input
if user_input := st.chat_input("Ask me anything about fitness, workouts, or healthy eating…"):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                reply = ask_watsonx(st.session_state.messages)
            except Exception as e:
                reply = f"⚠️ Something went wrong: {e}"
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})
