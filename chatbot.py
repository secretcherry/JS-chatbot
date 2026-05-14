import chromadb
import requests

DB_FOLDER    = r"D:\FAKS\praksa\chroma_db"
OLLAMA_URL   = "http://localhost:11434/api"
EMBED_MODEL  = "phi3:mini"    
CHAT_MODEL   = "phi3:mini"    
TOP_K        = 3              # koliko chunks dohvatiti iz baze


def get_embedding(text: str) -> list[float]:
    response = requests.post(f"{OLLAMA_URL}/embeddings", json={
        "model": EMBED_MODEL,
        "prompt": text
    })
    response.raise_for_status()
    return response.json()["embedding"]


def generate_answer(context: str, question: str) -> str:
    prompt = f"""You are a helpful assistant that answers questions ONLY based on the provided context below.

STRICT RULES:
- Always respond in English, no matter what language the question is in.
- If the answer cannot be found in the context, respond with exactly: "I don't know. That information is not in my knowledge base."
- Do NOT use any outside knowledge. Only use the context provided.
- Do NOT make up information.

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""

    response = requests.post(f"{OLLAMA_URL}/generate", json={
        "model": CHAT_MODEL,
        "prompt": prompt,
        "stream": False
    })
    response.raise_for_status()
    return response.json()["response"]


def ask(collection, question: str) -> str:
    # Pitanje u embedding
    q_embedding = get_embedding(question)

    # Najsličniji chunkovi u bazi
    results = collection.query(
        query_embeddings=[q_embedding],
        n_results=TOP_K,
        include=["documents", "metadatas"]
    )

    docs = results["documents"][0]
    sources = [m["source"] for m in results["metadatas"][0]]

    # Napravi kontekst od chunkova
    context = "\n\n---\n\n".join(docs)

    # Generiraje odgovora
    answer = generate_answer(context, question)

    # Izvori
    unique_sources = list(dict.fromkeys(sources))
    answer += f"\n\n Izvori: {', '.join(unique_sources)}"

    return answer


def main():
    client = chromadb.PersistentClient(path=DB_FOLDER)
    collection = client.get_or_create_collection(name="javascript_docs")

    if collection.count() == 0:
        print("Database is empty")
        return

    print(f"Loaded databse with {collection.count()} chunks.")
    print("Ask a question or exit to quit\n")

    while True:
        question = input("User: ").strip()
        if not question:
            continue
        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        print("Looking for an anwser...")
        answer = ask(collection, question)
        print(f"\nBot: {answer}\n")


if __name__ == "__main__":
    main()