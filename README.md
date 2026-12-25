# NoteGenie: AI study assistant

Upload PDF/TXT notes and ask questions, get summaries or a quiz, with sources.

**Stack:** Python, Gemini API, LangChain, RAG, FAISS, AI agent, Streamlit.

## Setup (Windows PowerShell)
    powershell -ExecutionPolicy Bypass -File .\setup.ps1
Get a key at https://aistudio.google.com/apikey, put it in `.env`, then:

    powershell -ExecutionPolicy Bypass -File .\run.ps1

## How it works
1. `rag.py` splits notes into chunks and stores Gemini embeddings in FAISS.
2. `agent.py` lets Gemini choose between `search_notes` and `calculator`.
3. `app.py` is the Streamlit chat UI.

## Demo
1. Upload `sample/notes.txt` and click **Read notes**.
2. Ask: "What is overfitting and how do we reduce it?" and open Sources.
3. Click **Quiz me**.
4. Ask: "What is (78+85+92)/3?" (calculator tool).
5. Ask something not in the notes, to show it does not make things up.

## Limits
Scanned PDFs are not read. The index is kept in memory and resets on restart.
