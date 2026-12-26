# DocuMind

Local document search and optional retrieval-augmented generation (RAG) for one person. Compare exact excerpts with model-generated answers using the same documents. No cloud account or paid API is needed.

## Run on Windows

Extract the archive and double-click **Start.bat**. It creates a virtual environment using the Python launcher (3.14 first, then 3.13) and downloads packages on first use.

Keep the terminal open. Visit http://127.0.0.1:8765 and select **Try sample documents**.

See `START_HERE_SI.txt` for Sinhala instructions.

### Manual setup with Python 3.12+ on Windows

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe launch.py
```

On Linux or macOS use `python3 -m venv .venv` and `.venv/bin/python` for the last two commands.

## Demo for a portfolio walkthrough

1. Ask "How many days of annual leave do I get?" Expand Handbook.txt · Line 1 to check 14 days.
2. Ask "Where can I park my car?" to see the no-match message.
3. Try "How much vacation do I get?" Compare modes after reloading the collection. Record whether the semantic model connects vacation to annual leave.
4. Rate the result and export the chat. Each question is searched independently.

## Architecture

```mermaid
flowchart TD
    A[Documents] --> B[Read and Chunk]
    B --> C[TF-IDF Index]
    B --> D[Optional BGE-M3 Embeddings]
    Q[User Question] --> E[Similarity Search]
    C --> E
    D --> E
    E --> F[Top Matching Passages]
    F --> G[Source Excerpts]
    F --> H[Optional Qwen Answer]
    G --> I[Chat Interface]
    H --> I
```

## How It Works

- `documents.py` reads selectable PDF text, DOCX paragraphs and tables, and UTF-8 TXT lines. Long sections use 100-word windows with 20 words of overlap.
- `search.py` builds a small in-memory index. Quick search uses TF-IDF cosine similarity with a 0.12 cutoff. Local AI uses 25% lexical and 75% semantic similarity with a 0.38 cutoff. These starting thresholds need validation on your own corpus.
- `local_ai.py` talks to Ollama on loopback.

### Local AI Setup

Install [Ollama](https://ollama.com/download), start it and run the following commands once.

Select **Local AI · Ollama** before loading files. Both downloads require several GB of disk space.

```bash
ollama pull bge-m3
ollama pull qwen2.5:1.5b
```

- `app.py` exposes FastAPI routes.
- `web/` contains plain HTML, CSS and JavaScript.
- The active index is shared across tabs.
- Loading files replaces the current collection.
- Chat and ratings stay in the tab until refresh, clear or replacement.
- Export saves a local text copy.
- Stop the server to discard the index.

## Tests and Evaluation

Run from the activated environment or replace `python` with the virtual environment's Python executable.

```bash
python -m unittest -v
python -X utf8 evaluate.py
```

| Check | Observed result |
|---|---|
| Automated tests including simulated Ollama responses | 8/8 |
| Quick search, expected passage ranked first | 10/11 |
| Quick search, unrelated question rejected | 2/3 |

These are small, authored regression examples on the included fictional documents. They do not estimate production accuracy.

"Vacation" missed "annual leave" because the words differ. A cafe question retrieved library hours because the shared word "library" scored highly.

Source links identify retrieved evidence. They cannot guarantee that a generated claim is true.

Verification environment was Linux and Python 3.12. A multi-file API check located text on PDF page 2. Windows startup, browser interactions, Docker and real Ollama inference still need local verification.

## Optional Docker Run for Quick Search

```bash
docker build -t documind .
docker run --rm -p 127.0.0.1:8765:8765 documind
```

The container's loopback cannot reach a host Ollama server. Use the native launcher for Local AI.

## Limits

- Only load trusted local files.
- Single-user development app without authentication.
- Keep it on localhost.
- No OCR.
- No persistent document database.
- No automatic translation in Quick search.
- Up to eight files of 5 MB each.
- Maximum 2,500 passages.
- Large documents can be slow on CPU.
- Local AI may misread Sinhala or follow misleading text in a document.
- Verify important details in the original document.

## Technologies Used

- Python
- FastAPI
- Scikit-learn
- TF-IDF
- Ollama
- BGE-M3
- Qwen 2.5 (1.5B)
- HTML
- CSS
- JavaScript
- Docker

## Author

**DocuMind – Local AI Document Search and RAG Application**

GitHub: https://github.com/RDilshan2000/DocuMind