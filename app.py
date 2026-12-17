
import os
import sqlite3
import uuid
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# -------------------- Configuration --------------------
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
MODEL_NAME = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b").strip()
DB_PATH = os.getenv("CHAT_DB_PATH", "banking_chat_history.db")

SYSTEM_PROMPT = """
You are Banking AI Assistant, a helpful and careful banking information assistant.
Help users understand general banking topics such as accounts, cards, UPI, NEFT,
RTGS, IMPS, fixed deposits, loans, interest, budgeting, and safe digital banking.

Important safety rules:
- You are not connected to any bank account or banking system.
- Never claim to check balances, transfer money, block cards, or perform transactions.
- Never ask for or encourage sharing passwords, PINs, CVVs, OTPs, full card numbers,
  net-banking credentials, or other sensitive authentication information.
- If a user shares such information, advise them not to share it and to contact
  their bank through its official app, website, or verified phone number.
- For account-specific issues, direct the user to their bank's official support.
- Give concise, clear answers. Explain financial terms in simple language.
- Do not present general information as personalized financial, legal, or tax advice.
"""


# -------------------- Database: persistent chat history --------------------
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            chat_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            message_id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(chat_id) REFERENCES chats(chat_id)
        )
    """)

    conn.commit()
    return conn


def create_chat():
    chat_id = str(uuid.uuid4())
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chats(chat_id, title, updated_at) VALUES (?, ?, ?)",
            (chat_id, "New Chat", now),
        )

    return chat_id


def save_message(chat_id, role, content):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages(chat_id, role, content, created_at) VALUES (?, ?, ?, ?)",
            (chat_id, role, content, now),
        )

        if role == "user":
            first_line = content.strip().splitlines()[0] if content.strip() else "New Chat"
            title = first_line[:34] + ("..." if len(first_line) > 34 else "")

            conn.execute(
                "UPDATE chats SET title = ?, updated_at = ? WHERE chat_id = ?",
                (title, now, chat_id),
            )
        else:
            conn.execute(
                "UPDATE chats SET updated_at = ? WHERE chat_id = ?",
                (now, chat_id),
            )


def load_messages(chat_id):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE chat_id = ? ORDER BY message_id",
            (chat_id,),
        ).fetchall()

    return [{"role": role, "content": content} for role, content in rows]


def list_chats():
    with get_connection() as conn:
        return conn.execute(
            "SELECT chat_id, title, updated_at FROM chats ORDER BY updated_at DESC"
        ).fetchall()


# -------------------- Delete individual chat --------------------
def delete_chat(chat_id):
    with get_connection() as conn:
        # Delete messages belonging to this chat first
        conn.execute(
            "DELETE FROM messages WHERE chat_id = ?",
            (chat_id,),
        )

        # Delete the chat record
        conn.execute(
            "DELETE FROM chats WHERE chat_id = ?",
            (chat_id,),
        )


# -------------------- Delete all chat history --------------------
def delete_all_chats():
    with get_connection() as conn:
        conn.execute("DELETE FROM messages")
        conn.execute("DELETE FROM chats")


# -------------------- Page and styling --------------------
st.set_page_config(
    page_title="Banking AI Assistant",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    :root { color-scheme: light; }

    .stApp {
        background: #F2F5FB;
        color: #172B59;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: #E6EDF8;
        border-right: 1px solid #D5E0F0;
    }

    [data-testid="stSidebar"] > div {
        padding-top: 1rem;
    }

    .topbar {
        position: sticky;
        top: 0;
        z-index: 999;
        width: auto;
        box-sizing: border-box;
        background: #192A55;
        color: #FFFFFF;
        padding: 17px 22px;
        border-radius: 12px 12px 0 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin: -1rem -1rem 0.9rem -1rem;
        min-height: 62px;
    }

    .brand {
        font-size: 19px;
        font-weight: 700;
        letter-spacing: .1px;
    }

    .online {
        background: #075C3D;
        color: #20E68A;
        border-radius: 18px;
        padding: 5px 12px;
        font-size: 13px;
        font-weight: 700;
    }

    .welcome-title {
        color: #142956;
        font-size: 21px;
        font-weight: 650;
        margin: 8px 0 5px;
    }

    .welcome-subtitle {
        color: #52688E;
        margin-bottom: 16px;
    }

    .stChatMessage {
        background: transparent;
        border: 0;
        padding: 0.35rem 0;
    }

    [data-testid="stChatMessageContent"] {
        border-radius: 15px;
        padding: 12px 15px;
        color: #19345F;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"])
    [data-testid="stChatMessageContent"] {
        background: #FFFFFF;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"])
    [data-testid="stChatMessageContent"] {
        background: #DCEAFE;
    }

    [data-testid="stChatInput"] textarea {
        background: #FFFFFF;
        border: 1px solid #DCE4F0;
        border-radius: 13px;
    }

    .section-label {
        color: #203A68;
        font-weight: 650;
        font-size: 15px;
        margin: 12px 0 7px;
    }

    div.stButton > button {
        border: 0;
        border-radius: 11px;
        text-align: left;
        background: #FFFFFF;
        color: #203A68;
        min-height: 42px;
    }

    div.stButton > button:hover {
        background: #D5E5FB;
        color: #123B83;
        border: 0;
    }

    .stButton button[kind="primary"] {
        background: #C9DCF7;
        color: #17345F;
    }

    footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# -------------------- Session state --------------------
if "current_chat_id" not in st.session_state:
    chats = list_chats()
    st.session_state.current_chat_id = chats[0][0] if chats else create_chat()

if "messages" not in st.session_state:
    st.session_state.messages = load_messages(
        st.session_state.current_chat_id
    )


# -------------------- Header --------------------
st.markdown("""
<div class="topbar">
    <div class="brand">▣ &nbsp; Banking AI Assistant</div>
    <div class="online">● Online</div>
</div>
""", unsafe_allow_html=True)


# -------------------- Sidebar --------------------
with st.sidebar:

    st.markdown("### Chat History")

    # New Chat button
    if st.button(
        "＋  New Chat",
        use_container_width=True,
        type="primary"
    ):
        st.session_state.current_chat_id = create_chat()
        st.session_state.messages = []
        st.rerun()

    st.markdown(
        '<div class="section-label">Recent</div>',
        unsafe_allow_html=True
    )

    recent_chats = list_chats()

    if not recent_chats:
        st.caption("Your conversations will appear here.")

    # Display recent chats with individual delete buttons
    for chat_id, title, updated_at in recent_chats:

        button_label = title if title else "New Chat"

        col1, col2 = st.columns([5, 1])

        with col1:
            if st.button(
                button_label,
                key=f"chat_{chat_id}",
                use_container_width=True
            ):
                st.session_state.current_chat_id = chat_id
                st.session_state.messages = load_messages(chat_id)
                st.rerun()

        with col2:
            if st.button(
                "🗑️",
                key=f"delete_{chat_id}",
                help="Delete this conversation",
                use_container_width=True
            ):
                delete_chat(chat_id)

                # If the current chat is deleted, create a new chat
                if st.session_state.current_chat_id == chat_id:
                    st.session_state.current_chat_id = create_chat()
                    st.session_state.messages = []

                st.rerun()

    st.divider()

    # Clear All History button
    if st.button(
        "🗑️ Clear All History",
        key="clear_all_history",
        use_container_width=True
    ):
        delete_all_chats()

        # Create a fresh empty conversation
        st.session_state.current_chat_id = create_chat()
        st.session_state.messages = []

        st.rerun()

    st.caption("Your chat history is saved locally in SQLite.")


# -------------------- Main chat --------------------
if not st.session_state.messages:

    st.markdown(
        '<div class="welcome-title">Welcome!</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="welcome-subtitle">Your Banking AI companion.</div>',
        unsafe_allow_html=True
    )

    suggestions = [
        "What is the difference between NEFT, RTGS and IMPS?",
        "How can I protect myself from UPI fraud?",
        "What is a fixed deposit?",
    ]

    cols = st.columns(1)

    for suggestion in suggestions:
        if st.button(
            suggestion,
            key=f"suggest_{suggestion}",
            use_container_width=True
        ):
            st.session_state.pending_prompt = suggestion
            st.rerun()


# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
prompt = st.chat_input("Ask something about banking...")


# Handle a clicked suggested question
if "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")


# -------------------- Groq LLM response --------------------
if prompt:

    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    save_message(
        st.session_state.current_chat_id,
        "user",
        prompt
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    if not GROQ_API_KEY:
        answer = (
            "Groq API key is missing. Add your key to the GROQ_API_KEY "
            "field in the .env file, then restart the app."
        )

    else:
        try:
            client = Groq(api_key=GROQ_API_KEY)

            # Current conversation is short-term memory
            # Previous conversations are persistent long-term history in SQLite
            api_messages = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]

            api_messages.extend(st.session_state.messages)

            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):

                    completion = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=api_messages,
                        temperature=0.5,
                        max_completion_tokens=1024,
                    )

                    answer = (
                        completion.choices[0].message.content
                        or "I couldn't generate a response."
                    )

                    st.markdown(answer)

        except Exception as error:
            answer = (
                "I couldn't connect to the Groq service. Check your API key, "
                "model name, internet connection, and Groq account access. "
                f"Details: {error}"
            )

    if not GROQ_API_KEY:
        with st.chat_message("assistant"):
            st.warning(answer)

    elif "completion" not in locals():
        with st.chat_message("assistant"):
            st.error(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )

    save_message(
        st.session_state.current_chat_id,
        "assistant",
        answer
    )
