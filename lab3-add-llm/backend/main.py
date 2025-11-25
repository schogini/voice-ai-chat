import os
from typing import List
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_community.vectorstores import Qdrant
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from qdrant_client import QdrantClient, models
# import google.generativeai as genai
from google import genai

# --- Configuration ---
QDRANT_HOST = os.getenv("QDRANT_HOST", "qdrant")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
COLLECTION_NAME = "agent_knowledge"

# Google GenAI Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable not set.")
# genai.configure(api_key=GEMINI_API_KEY)
# GEMINI_MODEL = genai.GenerativeModel(model_name="gemini-3-pro-preview") # Using gemini-pro for text


client = genai.Client(api_key=GEMINI_API_KEY)

# --- App & Security Setup ---
app = FastAPI(title="Agentic Voice Assistant API")

# CORS Security
origins = [
    "http://localhost",
    "http://127.0.0.1",
    "null", # Needed for local file opening testing
    "*",    # CAUTION: Change this to your specific domain in production (e.g., "https://your-site.com")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- RAG & Vector DB Setup ---
# Using FastEmbed (local, fast, no API key needed for embeddings)
embeddings = FastEmbedEmbeddings(model_name="BAAI/bge-small-en-v1.5")

try:
    qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    # Ensure collection exists
    try:
        qdrant_client.get_collection(collection_name=COLLECTION_NAME)
    except Exception:
        qdrant_client.recreate_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        )
        print(f"Collection '{COLLECTION_NAME}' created.")

    # Initialize Vector Store
    vector_store = Qdrant(
        client=qdrant_client,
        collection_name=COLLECTION_NAME,
        embeddings=embeddings,
    )
    print(f"Connected to Qdrant at {QDRANT_HOST}:{QDRANT_PORT}")
except Exception as e:
    print(f"Warning: Could not connect to Qdrant. Ensure Docker is running. Error: {e}")
    vector_store = None

# --- Models ---
class ChatRequest(BaseModel):
    message: str
    voice_mode: bool = False

class ChatResponse(BaseModel):
    response: str
    sources: List[str] = []

class IngestRequest(BaseModel):
    text: str
    metadata: dict = {}

# --- Helper: Mock LLM (Replace with OpenAI/Anthropic for real intelligence) ---
async def generate_gemini_response(query: str, context: str) -> str:
    """
    Generates a response using the Gemini LLM based on context.
    """
    prompt = f"""You are a helpful AI assistant. Answer the user's question based on the provided context. 
    If you don't know the answer, just say that you don't know, don't try to make up an answer.

    Context:
    {context}

    Question: {query}

    Answer:
    """
    prompt = f"""You are a helpful AI assistant. Answer the user's question. 

    Question: {query}

    Answer:
    """
    try:
        response = client.models.generate_content(
            model="gemini-3-pro-preview",
            contents=prompt
        )
        # response = await GEMINI_MODEL.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating content with Gemini: {e}")
        return "I am currently unable to generate a response. Please try again later."

# --- Endpoints ---

@app.get("/health")
def health_check():
    return {"status": "active", "service": "AI Voice Assistant"}

@app.post("/ingest")
async def ingest_knowledge(request: Request, payload: IngestRequest):
    """Add text data to the vector database."""
    if not vector_store:
        raise HTTPException(status_code=503, detail="Vector DB not available")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = [Document(page_content=x, metadata=payload.metadata) for x in text_splitter.split_text(payload.text)]
    
    vector_store.add_documents(docs)
    return {"status": "success", "chunks_added": len(docs)}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: Request, payload: ChatRequest):
    """
    Agentic Chat Endpoint:
    1. Receives text (from typing or voice-transcription).
    2. Searches Vector DB for context.
    3. Generates response.
    """
    if not vector_store:
        return ChatResponse(response="System is offline (DB Connection Failed).")

    # 1. Retrieval (RAG)
    # Search for top 3 relevant context chunks
    results = vector_store.similarity_search(payload.message, k=3)
    context_text = "\n".join([doc.page_content for doc in results])
    sources = [str(doc.metadata) for doc in results]

    # 2. Generation (Agent Logic)
    ai_response = await generate_gemini_response(payload.message, context_text)

    return ChatResponse(response=ai_response, sources=sources)
