import streamlit as st
import os
import json
from google import genai
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

# --- 1. HELPER FUNCTIONS FOR SAVING/LOADING/DELETING ---
HISTORY_FILE = "chat_history.json"

def load_history():
    """Loads past conversations from the JSON file."""
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return {}

def save_history(history_dict):
    """Saves current conversations to the JSON file."""
    with open(HISTORY_FILE, "w") as f:
        json.dump(history_dict, f)

def delete_all_history():
    """Deletes the JSON file completely and resets memory."""
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
    st.session_state.all_chats = {}
    st.session_state.current_chat_id = None
    if "chat_session" in st.session_state:
        del st.session_state.chat_session


# --- 2. INITIALIZATION ---
if "client" not in st.session_state:
    st.session_state.client = genai.Client()

if "all_chats" not in st.session_state:
    st.session_state.all_chats = load_history()

# Setup default initial chat if everything is empty
if not st.session_state.all_chats:
    first_chat_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.all_chats[first_chat_id] = []
    st.session_state.current_chat_id = first_chat_id
    save_history(st.session_state.all_chats)

if "current_chat_id" not in st.session_state or st.session_state.current_chat_id is None:
    st.session_state.current_chat_id = list(st.session_state.all_chats.keys())[-1]

# Refresh active AI connection for the current session
if st.session_state.current_chat_id and ("chat_session" not in st.session_state or st.session_state.get("last_active_chat") != st.session_state.current_chat_id):
    st.session_state.chat_session = st.session_state.client.chats.create(model="gemini-2.5-flash")
    st.session_state.last_active_chat = st.session_state.current_chat_id


# --- 3. SIDEBAR UI ---
with st.sidebar:
    st.header("Chat History")
    
    # Button to generate a brand new conversation
    if st.button("➕ New Chat", use_container_width=True):
        new_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.all_chats[new_id] = []
        st.session_state.current_chat_id = new_id
        save_history(st.session_state.all_chats)
        st.rerun()

    st.divider()
    
    # Display the list of previous conversations
    st.write("**Previous Conversations**")
    for chat_id in reversed(list(st.session_state.all_chats.keys())):
        if st.button(f"💬 {chat_id}", key=chat_id, use_container_width=True):
            st.session_state.current_chat_id = chat_id
            st.rerun()

    st.divider()
    
    # NEW: Clear All History Button
    # Clicking this completely resets the file and session state
    if st.button("🗑️ Clear All History", use_container_width=True):
        delete_all_history()
        st.rerun()


# --- 4. MAIN CHAT UI ---
st.title("My AI Chatbot")

# Render active chat messages if a chat session is selected
if st.session_state.current_chat_id in st.session_state.all_chats:
    current_messages = st.session_state.all_chats[st.session_state.current_chat_id]

    for msg in current_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input window
    user_input = st.chat_input("Say something...")

    if user_input:
        with st.chat_message("user"):
            st.markdown(user_input)

        st.session_state.all_chats[st.session_state.current_chat_id].append({"role": "user", "content": user_input})
        save_history(st.session_state.all_chats)

        # Generate response using the saved session state client
        response = st.session_state.chat_session.send_message(user_input)

        with st.chat_message("assistant"):
            st.markdown(response.text)

        st.session_state.all_chats[st.session_state.current_chat_id].append({"role": "assistant", "content": response.text})
        save_history(st.session_state.all_chats)
else:
    st.info("Start a conversation by clicking 'New Chat' in the sidebar or refreshing the application.")