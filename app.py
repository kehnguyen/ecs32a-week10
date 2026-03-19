import streamlit as st
import requests
import uuid
from datetime import datetime
import json
import os
import time


st.set_page_config(page_title="My AI Chat", layout="wide")
st.title("My AI Chat")

MEMORY_FILE = "memory.json"
CHAT_DIR = "chats"
os.makedirs(CHAT_DIR, exist_ok=True)


if not os.path.exists(MEMORY_FILE) or os.path.getsize(MEMORY_FILE) == 0:
    with open(MEMORY_FILE, "w") as f:
        json.dump({}, f)


def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)

def update_memory(new_traits):
    memory = load_memory()
    memory.update(new_traits)
    save_memory(memory)

def extract_user_traits(user_message, hf_token):
    headers = {"Authorization": f"Bearer {hf_token}"}

    payload = {
        "model": "meta-llama/Llama-3.2-1B-Instruct",
        "messages": [
            {
                "role": "system",
                "content": """
Extract personal traits from the user message.

Return ONLY a valid JSON object.
Use simple key-value pairs like:
{
  "name": "...",
  "favorite_color": "...",
  "interests": "..."
}

If no traits exist, return {}.
DO NOT include any text outside the JSON.
"""
            },
            {"role": "user", "content": user_message}
        ],
        "max_tokens": 150
    }

    try:
        response = requests.post(
            "https://router.huggingface.co/v1/chat/completions",
            headers=headers,
            json=payload
        )

        data = response.json()
        text = data["choices"][0]["message"]["content"]

        try:
            return json.loads(text)
        except:
            start = text.find("{")
            end = text.rfind("}") + 1

            if start != -1 and end != -1:
                try:
                    return json.loads(text[start:end])
                except:
                    return {}

            return {}

    except:
        return {}

def save_chat(chat_id, chat_data):
    with open(f"{CHAT_DIR}/{chat_id}.json", "w") as f:
        json.dump(chat_data, f, indent=4)

def load_chats():
    chats = {}
    for file in os.listdir(CHAT_DIR):
        with open(f"{CHAT_DIR}/{file}", "r") as f:
            chats[file.replace(".json", "")] = json.load(f)
    return chats

hf_token = st.secrets.get("HF_TOKEN", None)

if not hf_token:
    st.error("Missing Hugging Face token. Add it to secrets.toml")
    st.stop()


if "chats" not in st.session_state:
    st.session_state.chats = load_chats()
    st.session_state.current_chat = None


st.sidebar.title("Chats")

if st.sidebar.button("New Chat"):
    chat_id = str(uuid.uuid4())
    st.session_state.chats[chat_id] = {
        "messages": [],
        "created": str(datetime.now())
    }
    st.session_state.current_chat = chat_id
    save_chat(chat_id, st.session_state.chats[chat_id])

for chat_id, chat in list(st.session_state.chats.items()):
    col1, col2 = st.sidebar.columns([4, 1])

    with col1:
        if st.button(chat["created"], key=chat_id):
            st.session_state.current_chat = chat_id

    with col2:
        if st.button("✕", key=f"delete_{chat_id}"):
            del st.session_state.chats[chat_id]

            file_path = f"{CHAT_DIR}/{chat_id}.json"
            if os.path.exists(file_path):
                os.remove(file_path)

            if st.session_state.current_chat == chat_id:
                st.session_state.current_chat = None

            st.rerun()


with st.sidebar.expander("User Memory"):
    st.json(load_memory())

if st.sidebar.button("Reset Memory"):
    save_memory({})
    st.rerun()

current_chat = st.session_state.current_chat

if current_chat is None:
    st.info("Click 'New Chat' to start chatting")
    st.stop()

messages = st.session_state.chats[current_chat]["messages"]


for msg in messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


user_input = st.chat_input("Type your message...")

if user_input:
    messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    new_traits = extract_user_traits(user_input, hf_token)
    if new_traits:
        update_memory(new_traits)


    memory = load_memory()
    system_prompt = f"""
You are a helpful assistant. Use the following user information to personalize responses:
{json.dumps(memory)}
"""

    headers = {"Authorization": f"Bearer {hf_token}"}
    payload = {
        "model": "meta-llama/Llama-3.2-1B-Instruct",
        "messages": [{"role": "system", "content": system_prompt}, *messages],
        "max_tokens": 200,
        "stream": True
    }

    try:
        response = requests.post(
            "https://router.huggingface.co/v1/chat/completions",
            headers=headers,
            json=payload,
            stream=True
        )

        full_reply = ""

        with st.chat_message("assistant"):
            placeholder = st.empty()

            for line in response.iter_lines():
                if line:
                    decoded = line.decode("utf-8")

                    if decoded.startswith("data: "):
                        chunk = decoded.replace("data: ", "")

                        if chunk.strip() == "[DONE]":
                            break

                        try:
                            json_data = json.loads(chunk)

                            if "choices" in json_data:
                                delta = json_data["choices"][0]["delta"]

                                if "content" in delta:
                                    text = delta["content"]
                                    full_reply += text
                                    placeholder.write(full_reply)
                                    time.sleep(0.02)

                        except:
                            pass

        if not full_reply:
            full_reply = "No response received."

    except Exception as e:
        st.error(f"Streaming error: {e}")
        st.stop()

    messages.append({"role": "assistant", "content": full_reply})
    save_chat(current_chat, st.session_state.chats[current_chat])