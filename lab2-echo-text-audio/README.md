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

## How it Works (Text & Audio Chatbot)

The `lab2-echo-text-audio` project implements a text and audio-based chatbot with a FastAPI backend and a static HTML frontend.

**Frontend (`widget.html`):**
- Provides a user interface with chat history, a text input field, and a microphone button.
- **Text Input:** When a user types a message and presses Enter or clicks the send button, the `sendMessage()` JavaScript function is triggered. It behaves similarly to the text-only chatbot in Lab1.
- **Voice Input:** When the microphone button is clicked, `toggleVoiceMode()` activates the browser's Web Speech API (`SpeechRecognition`).
    - As the user speaks, their speech is transcribed into text.
    - The transcribed text automatically populates the input field and is then sent to the backend via `sendMessage()`, with a `fromVoice` flag set to `true`.
- **Text-to-Speech (TTS):** Upon receiving a response from the backend, if the original message was from voice input (i.e., `fromVoice` was `true`), the `speakText()` function uses the browser's Web Speech API (`speechSynthesis`) to audibly read out the bot's response.
- Displays a "typing indicator" while awaiting a backend response and updates chat history.

**Backend (`backend/main.py`):**
- A FastAPI application that exposes two main endpoints: `/ingest` and `/chat`.
- **`/ingest`:** This endpoint is used to add textual knowledge to the chatbot's memory. It receives text, chunks it using `RecursiveCharacterTextSplitter`, generates embeddings using `FastEmbedEmbeddings`, and stores these embeddings in a Qdrant vector database.
- **`/chat`:** This is the primary chat endpoint.
    1.  It receives the user's message (as `payload.message`) and a `voice_mode` flag from the frontend.
    2.  It performs a Retrieval Augmented Generation (RAG) step: it queries the Qdrant vector database using `vector_store.similarity_search` to find the top 3 most relevant context chunks based on the user's message.
    3.  It then uses a `simple_agent_response` function (a placeholder for a real Large Language Model like OpenAI GPT-4) to generate a response based on the user's query and the retrieved context.
    4.  Finally, it returns the generated `ai_response` and any `sources` found to the frontend. The `voice_mode` flag from the frontend is used to determine if the response should be spoken aloud by the frontend. 
