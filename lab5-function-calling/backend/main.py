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
from google.genai import types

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

class IngestFileRequest(BaseModel):
    file_path: str
    metadata: dict = {}

# def get_exchange_rate(currency_code: str) -> str:
#     """
#     Retrieves the current exchange rate for a given currency code relative to USD.
    
#     Args:
#         currency_code: The 3-letter currency code (e.g., 'EUR', 'GBP', 'JPY').
#     """
#     # Mock data for demonstration
#     mock_rates = {
#         "EUR": "1.06",
#         "GBP": "1.20",
#         "JPY": "0.0065"
#     }
    
#     rate = mock_rates.get(currency_code.upper())
#     if rate:
#         return f"1 {currency_code.upper()} = {rate} USD"
#     else:
#         return "Currency code not found."

# Define a function that the model can call to control smart lights
set_light_values_declaration = {
    "name": "set_light_values",
    "description": "Sets the brightness and color temperature of a light.",
    "parameters": {
        "type": "object",
        "properties": {
            "brightness": {
                "type": "integer",
                "description": "Light level from 0 to 100. Zero is off and 100 is full brightness",
            },
            "color_temp": {
                "type": "string",
                "enum": ["daylight", "cool", "warm"],
                "description": "Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.",
            },
        },
        # "required": ["brightness", "color_temp"],
    },
}

# This is the actual function that would be called based on the model's suggestion
def set_light_values(brightness: int = 10, color_temp: str = "cool") -> dict[str, int | str]:
    """Set the brightness and color temperature of a room light. (mock API).

    Args:
        brightness: Light level from 0 to 100. Zero is off and 100 is full brightness
        color_temp: Color temperature of the light fixture, which can be `daylight`, `cool` or `warm`.

    Returns:
        A dictionary containing the set brightness and color temperature.
    """
    return {"brightness": brightness, "colorTemperature": color_temp}


# --- Helper: Mock LLM (Replace with OpenAI/Anthropic for real intelligence) ---
async def generate_gemini_response(query: str, context: str) -> str:
    """
    Generates a response using the Gemini LLM based on context.
    based on the provided context
        Context:
    {context}
    """
    prompt = f"""You are a helpful AI assistant. Answer the user's question. 
    If you don't know the answer, just say that you don't know, don't try to make up an answer.
    Question: {query}



    Answer:
    """

    tools = types.Tool(function_declarations=[set_light_values_declaration])
    config = types.GenerateContentConfig(tools=[tools])

    # tools = types.Tool(function_declarations=[get_exchange_rate])
    # config = types.GenerateContentConfig(tools=[tools])

    # tool_config = types.GenerateContentConfig(
    #     # tools=[get_exchange_rate],
    #     response_modalities=["TEXT"]
    # )

    try:
        response = client.models.generate_content(
            model="gemini-3-pro-preview",
            contents=prompt,
            config=config,
        )

        # Check for a function call
        if response.candidates[0].content.parts[0].function_call:
            function_call = response.candidates[0].content.parts[0].function_call
            print(f"Function to call: {function_call.name}")
            print(f"Arguments: {function_call.args}")
            #  In a real app, you would call your function here:
            #  result = schedule_meeting(**function_call.args)
        else:
            print("No function call found in the response.")
            print(response.text)

        # Check if Gemini wants to call a function
        if response.function_calls and False:
            for call in response.function_calls:
                print(f"🤖 Gemini wants to call: {call.name} with args: {call.args}")
                
                if call.name == "get_exchange_rate":
                    # A. Extract arguments
                    # Note: call.args works like a dictionary
                    currency = call.args["currency_code"]
                    
                    # B. Run the actual Python function
                    function_result = get_exchange_rate(currency)
                    print(f"💻 Code Output: {function_result}")
                    
                    # C. Send the result back to Gemini
                    final_response = chat.send_message(
                        types.Part.from_function_response(
                            name="get_exchange_rate",
                            response={"result": function_result}
                        )
                    )
                
                    print(f"\n🧠 Final Answer: {final_response.text}")

                    return final_response.text
        else:
            # If no tool was needed, just print the text
            print(response.text)
            return response.text
    except Exception as e:
        print(f"Error generating content with Gemini: {e}")
        return "I am currently unable to generate a response. Please try again later."

# --- Endpoints ---

@app.get("/health")
def health_check():
    return {"status": "active", "service": "AI Voice Assistant"}

@app.get("/debug-ls")
def debug_ls():
    """A debug endpoint to list files in the current directory."""
    script_dir = os.path.dirname(__file__)
    app_dir_contents = os.listdir(script_dir)
    root_dir_contents = os.listdir("/")
    return {
        "message": "File listing for debugging",
        "app_directory": script_dir,
        "app_directory_contents": app_dir_contents,
        "root_directory_contents": root_dir_contents,
    }

@app.post("/ingest")
async def ingest_knowledge(request: Request, payload: IngestRequest):
    """Add text data to the vector database."""
    if not vector_store:
        raise HTTPException(status_code=503, detail="Vector DB not available")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    docs = [Document(page_content=x, metadata=payload.metadata) for x in text_splitter.split_text(payload.text)]
    
    vector_store.add_documents(docs)
    return {"status": "success", "chunks_added": len(docs)}

@app.post("/ingest-file")
async def ingest_knowledge_file(request: Request, payload: IngestFileRequest):
    """Read a file from a given path and add its content to the vector database."""
    if not vector_store:
        raise HTTPException(status_code=503, detail="Vector DB not available")
    
    # --- Robust Path Resolution for Debugging ---
    script_dir = os.path.dirname(__file__)
    absolute_file_path = os.path.join(script_dir, payload.file_path)
    
    print(f"--- DEBUG: Ingesting file ---")
    print(f"Script directory: {script_dir}")
    print(f"Received file_path: {payload.file_path}")
    print(f"Attempting to open absolute path: {absolute_file_path}")
    # --- End Debugging ---

    try:
        with open(absolute_file_path, 'r') as f:
            text_content = f.read()
    except FileNotFoundError:
        print(f"--- DEBUG: FileNotFoundError ---")
        raise HTTPException(status_code=404, detail=f"File not found at resolved absolute path: {absolute_file_path}")
    except Exception as e:
        print(f"--- DEBUG: Other Exception ---")
        print(e)
        raise HTTPException(status_code=500, detail=f"Error reading file: {e}")

    print("--- DEBUG: File read successfully ---")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    
    metadata = payload.metadata
    if "source" not in metadata:
        metadata["source"] = payload.file_path

    docs = [Document(page_content=x, metadata=metadata) for x in text_splitter.split_text(text_content)]
    
    vector_store.add_documents(docs)
    print("--- DEBUG: Documents added to vector store ---")
    return {"status": "success", "file": payload.file_path, "chunks_added": len(docs)}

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

