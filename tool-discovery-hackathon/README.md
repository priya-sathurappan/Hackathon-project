# Tri-Mode Intelligent Tool Discovery Engine

Overview
--------
Tri-Mode Intelligent Tool Discovery is an offline, Python-only proof-of-concept that helps developers discover software tools by semantic matching of problem descriptions, scenarios, and error messages. It uses local embeddings (Sentence Transformers) and a local ChromaDB vector store, with a Streamlit UI.

Key features
- Three discovery modes: Natural language, Scenario, Error/issue
- Local vector store with ChromaDB persisted locally
- Sentence Transformers embeddings using `all-MiniLM-L6-v2`
- Streamlit chat-style UI with filters, top-N slider, comparison table, and explanations

Project structure
-----------------

/tool-discovery-hackathon
  /data
    tools.json                - dataset (80 dummy tools)
    generate_tools.py         - generator script to re-create `tools.json`
  /app
    main.py                   - Streamlit entrypoint
    ui.py                     - UI components and chat flow
    vector_store.py           - ChromaDB + embedding index
    search_engine.py          - Search wrapper with modes and filters
  requirements.txt
  README.md

Setup (offline)
----------------
1. Create a Python 3.8+ virtual environment and activate it.

   Windows (PowerShell):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. (Optional) If this is a truly offline environment, ensure the `all-MiniLM-L6-v2` model is cached locally. The first run requires internet to download the model. To pre-cache, run once where internet is available:

   ```powershell
   python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
   ```

Running the app
---------------

1. Generate (or re-generate) the dataset:

   ```powershell
   python data/generate_tools.py
   ```

2. Rebuild the vector index (optional):

   ```powershell
   python -c "from app.vector_store import VectorStore; VectorStore().build_index(reindex=True)"
   ```

3. Start the Streamlit app:

   ```powershell
   streamlit run app/main.py
   ```

Architecture notes
------------------
- `data/tools.json` holds the tool records and is the single source of truth for metadata.
- `app/vector_store.py` handles embedding generation and persistence to a local ChromaDB (`db/chroma`).
- `app/search_engine.py` exposes a simple `SearchEngine` with `search()` and `reindex()` methods. It supports filters and three search modes.
- `app/ui.py` provides a chat-style UI, sidebar filters, a Top N slider, comparison table, and a lightweight "Why this tool?" explanation built from metadata.

Limitations
-----------
- The POC uses semantic similarity only and does not execute or inspect real code.
- The first run downloads the sentence-transformers model unless it is pre-cached.
- The project intentionally avoids LangChain and external APIs to stay offline.

Next steps
----------
- Add richer metadata and real tool descriptions.
- Improve explanation heuristics with lightweight rule-based highlighting.
- Add unit tests and CI for repeatable runs.

License
-------
This repository is a POC for hackathon/demo use.
