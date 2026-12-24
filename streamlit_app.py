"""Dark-themed Streamlit chatbot with conversational memory.

Run with: streamlit run streamlit_app.py
"""

import os
from typing import Any

import streamlit as st


st.set_page_config(
    page_title="Memory Chatbot",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
        .stApp { background: #0e1117; }
        [data-testid="stSidebar"] { background: #151922; }
        [data-testid="stChatMessage"] { border-radius: 14px; }
        .hero {
            padding: 1.25rem 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid #30363d;
            border-radius: 16px;
            background: linear-gradient(135deg, #171d2b 0%, #10141d 100%);
        }
        .hero h1 { margin: 0; color: #f0f6fc; }
        .hero p { margin: .4rem 0 0; color: #9da7b3; }
        .status { color: #8b949e; font-size: .85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


def build_conversation() -> Any:
    """Create the memory-backed conversation used by the notebook pattern."""
    from langchain.chains import ConversationChain
    from langchain.memory import ConversationBufferMemory
    from langchain_openai import ChatOpenAI

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    llm = ChatOpenAI(model=model, temperature=temperature)
    memory = ConversationBufferMemory(return_messages=True)
    return ConversationChain(llm=llm, memory=memory, verbose=False)


def reset_chat() -> None:
    st.session_state.messages = []
    st.session_state.conversation = build_conversation()


st.markdown(
    '<div class="hero"><h1>💬 Memory Chatbot</h1>'
    '<p>A conversational assistant that remembers the current chat.</p></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Settings")
    st.markdown('<div class="status">Dark theme enabled</div>', unsafe_allow_html=True)
    if st.button("Clear conversation", use_container_width=True):
        if os.getenv("OPENAI_API_KEY"):
            reset_chat()
        else:
            st.session_state.messages = []
        st.rerun()
    st.divider()
    st.caption("Set OPENAI_API_KEY before starting the app.")


if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation" not in st.session_state:
    if not os.getenv("OPENAI_API_KEY"):
        st.warning("OPENAI_API_KEY is not set. Add it to your environment to enable replies.")
    else:
        try:
            st.session_state.conversation = build_conversation()
        except ImportError as exc:
            st.error("Install the dependencies from requirements.txt, then restart Streamlit.")
            st.exception(exc)


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


prompt = st.chat_input("Message the assistant…")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if "conversation" not in st.session_state:
            response = "I’m not configured yet. Please set OPENAI_API_KEY and restart the app."
        else:
            with st.spinner("Thinking…"):
                try:
                    response = st.session_state.conversation.predict(input=prompt)
                except Exception as exc:  # Display provider errors without losing chat history.
                    response = f"I couldn’t complete that request: {exc}"
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})
