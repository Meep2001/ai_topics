import argparse
from embedding import load_embedding_model, embed_texts
from ingestion import load_markdown
from dotenv import load_dotenv
from chunking import chunk_document
from pathlib import Path
from retrieval import save_index, load_index, retrieve
from generation import generate_answer


BASE_DIR = Path(__file__).resolve().parent
DOCUMENT_PATH = BASE_DIR / "data" / "AI.md"
STORAGE_DIR = BASE_DIR / "storage"

def build_index(model):
    print(f'Loading Document: {DOCUMENT_PATH.name}')
    document_text = load_markdown(DOCUMENT_PATH)
    print('Chunking Document...')
    chunks = chunk_document(
        text=document_text,
        source=DOCUMENT_PATH.name,
        chunk_size=1200,
        overlap=200
    )
    print(f'Created {len(chunks)} chunks')
    print('Generating embeddings..')
    texts = [chunk['text'] for chunk in chunks]
    vectors = embed_texts(model, texts)
    save_index(chunks, vectors, str(STORAGE_DIR))
    print(f"Index saved to: {STORAGE_DIR}")
    return chunks, vectors

def ask(question: str, model, chunks, document_embeddings, topk):
    results = retrieve(question, model, chunks,document_embeddings,top_k =topk)
    print("\n--- Retrieved chunks ---")
    for rank, item in enumerate(results, start=1):
        meta = item.get("metadata",{})
        print(f"\n| [{rank}] score={item['score']:.4f} |"
            f"sections={meta.get('section')} |"
            f"source={meta.get('source')}"
        )
        preview = item["text"].replace("\n", " ")
        print(preview[:10] + ("..." if len(preview)>10 else ""))
        
        print("\n----Answer----")
        print(generate_answer(question, results))
        print()

def main():
    load_dotenv(BASE_DIR / ".env")
    parser = argparse.ArgumentParser(
        description="Ask questions about your AI Engineering learning log."
    )
    parser.add_argument(
        "--reindex",
        action="store_true",
        help="Re-read the source document and rebuild the local vector index.",
    )
    parser.add_argument(
        "--question",
        type=str,
        help="Ask one question. If omitted, starts interactive chat."
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=4,
        help="Number of document chunks to retrieve (default: 4)."
    )
    args = parser.parse_args()
    model = load_embedding_model()
    chunks = [], 
    vectors = []
    if args.reindex:
        chunks, vectors = build_index(model)
    else:
        try:
            chunks, vectors = load_index(str(STORAGE_DIR))
        except FileNotFoundError:
            print("No index found. Building it now...")
            chunks, vectors = build_index(model)
        
    if(args.question):
        ask(args.question, model, chunks, vectors, args.top_k)
        return
    
    print("\nRAG assistant ready. Ask about your learning log")        
    print("Type 'exit' or 'quit' to stop")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        
        if(question.lower()) in {"exit", "quit"}:
            print("\nGoodbye!")
            break
        if(not question):
            continue
        
        try:
            ask(question,model, chunks, vectors, args.top_k)
        except Exception as error:
            print(f"\nError: {error}\n")
            
            
if(__name__ == "__main__"):
    main()