import os

import streamlit as st
from dotenv import load_dotenv

from agent import make_agent
from rag import build_index

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

st.set_page_config(page_title="NoteGenie", page_icon="📚")
st.title("📚 NoteGenie")
st.caption("Upload your notes, then ask questions, get summaries or take a quiz.")

if not API_KEY or API_KEY == "paste_your_key_here":
    st.error("Add your GOOGLE_API_KEY to the .env file, then restart the app.")
    st.stop()

state = st.session_state
state.setdefault("db", None)
state.setdefault("chat", [])

with st.sidebar:
    st.header("Your notes")
    files = st.file_uploader("PDF or TXT", type=["pdf", "txt"], accept_multiple_files=True)
    if st.button("Read notes", type="primary", disabled=not files):
        try:
            with st.spinner("Reading notes..."):
                state.db, count = build_index([(f.name, f.getvalue()) for f in files], API_KEY)
            state.chat = []
            st.success(f"Notes read: {count} chunks saved.")
        except Exception as e:
            st.error(f"Could not read notes: {e}")
    if st.button("Clear chat"):
        state.chat = []


def show(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("Sources"):
                for s in message["sources"]:
                    st.write(s)


for m in state.chat:
    show(m)

if state.db is None:
    st.info("Start by uploading a file in the sidebar. Try sample/notes.txt.")

picked = None
if state.db is not None:
    left, right = st.columns(2)
    if left.button("Summarise my notes"):
        picked = "Summarise my notes in simple points."
    if right.button("Quiz me"):
        picked = "Make 5 quiz questions from my notes, with answers at the end."

question = st.chat_input("Ask about your notes", disabled=state.db is None) or picked

if question:
    state.chat.append({"role": "user", "content": question})
    show(state.chat[-1])
    sources: set = set()
    try:
        with st.spinner("Thinking..."):
            agent = make_agent(state.db, API_KEY, MODEL, sources)
            history = [{"role": m["role"], "content": m["content"]} for m in state.chat[-8:]]
            result = agent.invoke({"messages": history}, {"recursion_limit": 12})
        answer = {"role": "assistant", "content": str(result["messages"][-1].text),
                  "sources": sorted(sources)}
        state.chat.append(answer)
        show(answer)
    except Exception as e:
        state.chat.pop()
        st.error(f"Gemini request failed: {e}")
