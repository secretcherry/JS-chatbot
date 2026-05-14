import os
import chromadb
import requests
from pypdf import PdfReader

PDF_FOLDER = r"D:\FAKS\praksa\pdfs"         
DB_FOLDER  = r"D:\FAKS\praksa\chroma_db"  
OLLAMA_URL = "http://localhost:11434/api/embeddings"
EMBED_MODEL = "phi3:mini"         

def get_embedding(text: str) -> list[float]:
    # Slanje teksa ollami i dobij embedding vektor
    response = requests.post(OLLAMA_URL, json={
        "model": EMBED_MODEL,
        "prompt": text
    })
    response.raise_for_status()
    return response.json()["embedding"]


def read_pdf(path: str) -> str:
    # Izvlacenje teksta iz pdfa
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text.strip()


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    # Pretvaranje teksta u chunkove
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def main():
    # Dohvacanje pdfova
    pdf_files = [f for f in os.listdir(PDF_FOLDER) if f.endswith(".pdf")]
    if not pdf_files:
        print(f"No pdfs in {PDF_FOLDER}")
        return

    print(f"Found {len(pdf_files)} pdfs")

    # Spajanje na chromadb
    client = chromadb.PersistentClient(path=DB_FOLDER)
    collection = client.get_or_create_collection(name="javascript_docs")

    doc_id = 0
    for filename in pdf_files:
        filepath = os.path.join(PDF_FOLDER, filename)
        print(f"Working on: {filename}")

        text = read_pdf(filepath)
        if not text:
            print(f"empty pdf skipped")
            continue

        chunks = chunk_text(text)
        print(f"  → {len(chunks)} chunks")

        for chunk in chunks:
            if not chunk.strip():
                continue
            embedding = get_embedding(chunk)
            collection.add(
                ids=[str(doc_id)],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{"source": filename}]
            )
            doc_id += 1

    print(f"\nDatabase is done and contains {doc_id} chunks in: {DB_FOLDER}")


if __name__ == "__main__":
    main()
