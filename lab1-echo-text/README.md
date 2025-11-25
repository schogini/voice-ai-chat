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
   - Type to chat.
   - Requires the backend to be running on localhost:8000.

## How it Works (Text Chatbot)

The `lab1-echo-text` project implements a basic text-based chatbot with a FastAPI backend and a static HTML frontend.

**Frontend (`widget.html`):**
- Provides a simple user interface with a chat history display and a text input field.
- When a user types a message and presses Enter or clicks the send button, the `sendMessage()` JavaScript function is triggered.
- `sendMessage()` captures the user's input, adds it to the chat history, and then sends it as a JSON payload to the backend's `/chat` endpoint using a `POST` request.
- It also displays a "typing indicator" while waiting for a response from the backend.
- Upon receiving a response from the backend, it displays the bot's message in the chat history and hides the typing indicator.

**Backend (`backend/main.py`):**
- A FastAPI application that exposes two main endpoints: `/ingest` and `/chat`.
- **`/ingest`:** This endpoint is used to add textual knowledge to the chatbot's memory. It receives text, chunks it using `RecursiveCharacterTextSplitter`, generates embeddings using `FastEmbedEmbeddings`, and stores these embeddings in a Qdrant vector database.
- **`/chat`:** This is the primary chat endpoint.
    1.  It receives the user's message (as `payload.message`) from the frontend.
    2.  It performs a Retrieval Augmented Generation (RAG) step: it queries the Qdrant vector database using `vector_store.similarity_search` to find the top 3 most relevant context chunks based on the user's message.
    3.  It then uses a `simple_agent_response` function (a placeholder for a real Large Language Model like OpenAI GPT-4) to generate a response based on the user's query and the retrieved context.
    4.  Finally, it returns the generated `ai_response` and any `sources` found to the frontend.
