import os
import shutil

from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

from rag.utils import get_embedding_model_name

# Load environment variables
load_dotenv()

# Set up tracing
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer("poc-02-rag")

# Define paths
MANUAL_PATH = os.path.join(os.path.dirname(__file__), "user_manual.md")
CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
COLLECTION_NAME = "finance_manual"

def ingest_manual():
    # ── Step 1: Wipe the entire chroma_db folder so no stale UUID remains ──
    if os.path.exists(CHROMA_DIR):
        shutil.rmtree(CHROMA_DIR)
        print(f"[ingest] Deleted existing chroma_db folder at {CHROMA_DIR}")
    os.makedirs(CHROMA_DIR, exist_ok=True)

    # Load
    with tracer.start_as_current_span("rag.document_load") as span:
        loader = TextLoader(MANUAL_PATH, encoding="utf-8")
        documents = loader.load()
        span.set_attribute("document_count", len(documents))
        span.set_attribute("poc_id", "POC-02")
        print(f"[ingest] Loaded {len(documents)} document(s)")

    # Chunk
    with tracer.start_as_current_span("rag.chunk") as span:
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=50,
            separators=["\n\n", "\n", ".", " "]
        )
        chunks = splitter.split_documents(documents)
        span.set_attribute("chunk_count", len(chunks))
        span.set_attribute("chunk_size", 512)
        print(f"[ingest] Created {len(chunks)} chunks")

    # Embed + Store
    with tracer.start_as_current_span("rag.embed") as span:
        model_name = get_embedding_model_name()
        embeddings = GoogleGenerativeAIEmbeddings(
            model=model_name,
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )

        # Reset collection if exists
        # import chromadb
        # client = chromadb.PersistentClient(path=CHROMA_DIR)
        # try:
        #     client.delete_collection(COLLECTION_NAME)
        #     print(f"[ingest] Deleted existing collection: {COLLECTION_NAME}")
        # except Exception:
        #     pass

        vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            persist_directory=CHROMA_DIR,
            collection_name=COLLECTION_NAME
        )
        span.set_attribute("vectors_stored", len(chunks))
        print(f"[ingest] Stored {len(chunks)} vectors in ChromaDB at {CHROMA_DIR}")

    return len(chunks)

if __name__ == "__main__":
    count = ingest_manual()
    print(f"[ingest] Done. {count} chunks stored.")