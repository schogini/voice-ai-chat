# Agentic AI Voice Assistant

This is a complete project for a self-hosted AI chatbot with Voice support, RAG (Retrieval Augmented Generation), and Vector Database integration.

## Project Structure
- `backend/`: Contains the FastAPI Python application.
- `docker-compose.yml`: Orchestrates the Backend and the Qdrant Vector Database.
- `widget.html`: The standalone frontend widget you can embed in any website.

## How to Run

1. **Start the System**
   Ensure you have Docker and Docker Compose installed.
   ```bash
   docker-compose up --build -d
   ```

2. **Ingest Knowledge**
   Before the bot can answer efficiently, add data to its brain.
   ```bash
   curl -X POST "http://localhost:8000/ingest" \
        -H "Content-Type: application/json" \
        -d '{"text": "The company support email is support@example.com. Our hours are 9am to 5pm EST.", "metadata": {"source": "manual"}}'
   ```

3. **Use the Widget**
   Open `widget.html` in your browser. 
   - Click the microphone to speak.
   - Type to chat.
   - Requires the backend to be running on localhost:8000.

## How it Works (LLM-Powered Chatbot)

The `lab3-add-llm` project enhances the previous labs by integrating a real Large Language Model (LLM), specifically Google's Gemini, for more intelligent response generation. It maintains text and audio input/output capabilities through a FastAPI backend and a static HTML frontend.

**Frontend (`widget.html`):**
- Similar to Lab2, it provides a user interface with chat history, a text input field, and a microphone button.
- **Text Input:** User messages are captured and sent to the backend's `/chat` endpoint.
- **Voice Input:** Speech is transcribed using the Web Speech API and sent to the backend as text with a `voice_mode` flag.
- **Text-to-Speech (TTS):** If the original input was voice, the bot's response is audibly read out using the Web Speech API.
- It manages the display of chat messages and a typing indicator.

**Backend (`backend/main.py`):**
- A FastAPI application that includes `/ingest` and `/chat` endpoints.
- **`/ingest`:** This endpoint allows adding custom knowledge to the chatbot.
    1.  It processes incoming text data, splits it into smaller chunks using `RecursiveCharacterTextSplitter`.
    2.  Embeddings (numerical representations) of these chunks are generated using `FastEmbedEmbeddings`.
    3.  These embeddings are then stored in a Qdrant vector database, enabling efficient semantic search.
- **`/chat`:** This is the core chat endpoint where the LLM integration happens.
    1.  It receives the user's message and the `voice_mode` flag from the frontend.
    2.  **Retrieval Augmented Generation (RAG):** It performs a similarity search in the Qdrant vector database using `vector_store.similarity_search` to retrieve the top 3 most relevant context chunks based on the user's message. This allows the LLM to ground its responses in specific knowledge.
    3.  **LLM Integration:** Instead of a simple mock response, the `generate_gemini_response` asynchronous function is called.
        - This function constructs a prompt that includes the user's query and the retrieved context.
        - It then sends this prompt to the Google Gemini LLM (`gemini-3-pro-preview`) via the `genai` client to generate a coherent and contextually relevant response.
    4.  The generated `ai_response` and any `sources` from the RAG step are returned to the frontend. The `voice_mode` flag helps the frontend decide whether to use text-to-speech for the response. 
