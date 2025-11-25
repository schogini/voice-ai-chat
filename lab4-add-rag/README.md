# Lab 4: AI Chatbot with Advanced RAG

This project is a self-hosted AI chatbot that uses a sophisticated Retrieval Augmented Generation (RAG) architecture. It features a voice-enabled frontend, a FastAPI backend with a direct connection to the Gemini LLM, and a Qdrant vector database for efficient knowledge retrieval.

## Project Structure
- `backend/`: The FastAPI Python application that handles all logic.
- `docker-compose.yml`: Orchestrates the backend, the Qdrant vector database, and an Nginx server for the frontend.
- `widget.html`: The standalone frontend widget you can embed in any website.
- `sample_kb.txt`: A sample knowledge base file to demonstrate the ingestion process.

## How to Run

1.  **Set Your API Key**
    Make sure you have a `.env` file in the `lab4-add-rag` directory with your Google Gemini API key:
    ```
    GEMINI_API_KEY=your_api_key_here
    ```

2.  **Start the System**
    Ensure you have Docker and Docker Compose installed. From the `lab4-add-rag` directory, run:
    ```bash
    # The --build flag ensures all changes are applied
    docker-compose up --build -d
    ```

3.  **Ingest Knowledge from a File**
    To make the chatbot intelligent, you need to add your custom knowledge to its vector database. This project uses the `sample_kb.txt` file as an example.

    Use the `/ingest-file` endpoint to load the knowledge base. Run this `curl` command from your terminal:
    ```bash
    curl -X POST "http://localhost:8000/ingest-file" \
         -H "Content-Type: application/json" \
         -d '{"file_path": "sample_kb.txt"}'
    ```
    This tells the backend to find `sample_kb.txt` inside the container, process it, and store it in the Qdrant database.

4.  **Use the Widget**
    Open `widget.html` in your browser. You can now ask questions that can be answered using the information in `sample_kb.txt`.

## How it Works

This project demonstrates a complete RAG pipeline, from data ingestion to LLM-powered response generation.

**Frontend (`widget.html`):**
- Provides a clean user interface with chat history, a text input, and a microphone for voice input.
- User interactions (text or voice) are sent to the backend's `/chat` endpoint.
- It includes logic for text-to-speech, allowing the chatbot to respond audibly if the query was made via voice.

**Backend (`backend/main.py`):**
The FastAPI backend is the core of the system and has two primary responsibilities: ingestion and chat.

1.  **Knowledge Ingestion (`/ingest-file`)**
    - The endpoint receives a JSON payload with a `file_path` (e.g., `sample_kb.txt`).
    - The backend reads this file *from within its own container*. (The `Dockerfile` is configured to copy `sample_kb.txt` into the container).
    - The text content is split into smaller, manageable chunks using `RecursiveCharacterTextSplitter`.
    - Using `FastEmbedEmbeddings`, each chunk is converted into a numerical vector.
    - These vectors are then stored in the Qdrant vector database, ready for fast similarity searches.

2.  **Chat Logic (`/chat`)**
    - A user's question is received from the frontend.
    - **Retrieval:** The backend takes the user's question, creates an embedding from it, and queries the Qdrant database to find the most semantically similar text chunks from the ingested knowledge. This is the "Retrieval" part of RAG.
    - **Augmentation:** The retrieved text chunks (the context) are combined with the user's original question into a detailed prompt. The prompt explicitly instructs the LLM to answer based *only* on the provided context.
    - **Generation:** This final prompt is sent to the Google Gemini LLM, which generates a response that is grounded in the knowledge you provided. This prevents hallucination and ensures the answers are relevant to your data.
    - The response is then sent back to the frontend to be displayed or spoken to the user.
