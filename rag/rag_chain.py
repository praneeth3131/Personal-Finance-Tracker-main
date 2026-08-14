import os
import structlog
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate
from langsmith import traceable
from opentelemetry import trace

from rag.utils import get_embedding_model_name

load_dotenv()

logger = structlog.get_logger()
tracer = trace.get_tracer("poc-02-rag")

CHROMA_DIR = os.path.join(os.path.dirname(__file__), "..", "chroma_db")
COLLECTION_NAME = "finance_manual"

RAG_PROMPT_TEMPLATE = """You are a helpful assistant for the Personal Finance Tracker application.
Answer the user's question using ONLY the information provided in the context below.
If the context does not contain enough information to answer the question, say:
"I don't have information about that in the Finance Tracker user manual."

Do NOT make up information. Do NOT answer questions about topics outside the Finance Tracker application.

Context:
{context}

Question: {question}

Answer:"""

def build_rag_chain():
    # ── Guard: make sure ChromaDB folder actually exists ─────────────────────
    if not os.path.exists(CHROMA_DIR):
        raise FileNotFoundError(
            f"ChromaDB directory not found at '{CHROMA_DIR}'. "
            "Please run  python -m rag.ingest  before starting the chatbot."
        )

    model_name = get_embedding_model_name()

    embeddings = GoogleGenerativeAIEmbeddings(
        model=model_name,
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )

    # ── Load the existing collection by name, not by UUID ───────────────────
    vectorstore = Chroma(
        persist_directory=CHROMA_DIR,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME  # always resolved by name, never UUID
    )

    # ── Quick sanity check so errors surface early ───────────────────────────
    doc_count = vectorstore._collection.count()
    if doc_count == 0:
        raise ValueError(
            "ChromaDB collection 'finance_manual' is empty. "
            "Please run  python -m rag.ingest  to populate it."
        )
    print(f"[rag_chain] Loaded collection '{COLLECTION_NAME}' with {doc_count} vectors.")

    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0.1,
        max_retries=6,  # Tells LangChain to retry automatically if it gets a 429
    )

    prompt = PromptTemplate(
        template=RAG_PROMPT_TEMPLATE,
        input_variables=["context", "question"]
    )

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": prompt}
    )

    return chain

@traceable(name="finance_rag_query", project_name="AI-Readiness-POC-02-P2")
def ask_question(question: str, chain) -> dict:
    with tracer.start_as_current_span("rag.retrieve") as span:
        span.set_attribute("question", question[:100])
        span.set_attribute("poc_id", "POC-02")
        span.set_attribute("phase", 2)

    with tracer.start_as_current_span("rag.generate") as span:
        result = chain.invoke({"query": question})
        answer = result["result"]
        sources = result.get("source_documents", [])

        span.set_attribute("answer_length", len(answer))
        span.set_attribute("source_count", len(sources))

    logger.info("rag_query_completed",
                question=question[:80],
                answer_length=len(answer),
                source_count=len(sources),
                poc_id="POC-02",
                phase=2)

    return {
        "answer": answer,
        "sources": [doc.page_content[:200] for doc in sources]
    }