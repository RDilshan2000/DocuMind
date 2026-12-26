from pathlib import Path
from time import perf_counter

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from documents import make_chunks
from local_ai import generate
from search import build_index, retrieve

ROOT = Path(__file__).parent
app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"])
app.mount("/web", StaticFiles(directory=ROOT / "web"))
# One local user. A new collection replaces the old one.
collection = None


@app.get("/")
def home():
    return FileResponse(ROOT / "web/index.html")


@app.post("/load")
def load(files: list[UploadFile] | None = None, demo: bool = False, ai: bool = False):
    global collection
    if demo:
        inputs = [(p.name, p.read_bytes()) for p in sorted((ROOT / "samples").glob("*.txt"))]
    else:
        if not files or len(files) > 8:
            raise HTTPException(400, "Choose 1 to 8 files.")
        inputs = [(f.filename, f.file.read(5_000_001)) for f in files]

    chunks = []
    names = []
    for name, data in inputs:
        if len(data) > 5_000_000 or name in names:
            raise HTTPException(400, "Use unique filenames and files up to 5 MB each.")
        try:
            parts = make_chunks(name, data)
        except Exception:
            raise HTTPException(400, f"Cannot read {name}. Check format or password.")
        if not parts:
            raise HTTPException(400, f"No text found in {name}. Scanned images need OCR.")
        names.append(name)
        chunks.extend(parts)
        if len(chunks) > 2500:
            raise HTTPException(400, "Too many passages. Try a smaller collection.")

    try:
        collection = build_index(chunks, ai)
    except httpx.HTTPError:
        raise HTTPException(503, "Check Ollama and bge-m3 or switch to Quick search.")
    except ValueError:
        raise HTTPException(400, "No searchable words found.")
    return {"files": names, "count": len(chunks)}


@app.post("/ask")
def ask(question: str):
    start = perf_counter()
    index = collection
    if not index or not 1 <= len(question.strip()) <= 500:
        raise HTTPException(400, "Load documents and enter a question (1–500 characters).")
    try:
        sources = retrieve(index, question)
        answer = "No close match found. Try different words."
        if sources:
            answer = sources[0]["text"]
            if index["vectors"]:
                answer = generate(question, sources)
    except httpx.HTTPError:
        raise HTTPException(503, "Check both Ollama models or reload in Quick search.")
    return {"answer": answer, "sources": sources, "ms": round((perf_counter() - start) * 1000)}


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8765, access_log=False)
