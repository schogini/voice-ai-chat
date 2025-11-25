# From Echo Bot to Agent: A 5-Lab Journey in Building an AI Chatbot

This project is more than just a single application; it's a step-by-step journey that demonstrates the evolution of a simple chatbot into a sophisticated AI agent. Each lab introduces a new, critical concept, building upon the last. Let's walk through the evolution.

---

### Lab 1: The Foundation - A Simple Text Chatbot (`lab1-echo-text`)

The first lab lays the groundwork for everything that follows. It establishes the core client-server architecture.

**How it Works:**
-   **Frontend:** A basic `widget.html` file with vanilla JavaScript and CSS. It provides a chat interface where a user can type a message. When the user sends a message, it makes a simple API `POST` request to the backend.
-   **Backend:** A Python [FastAPI](https://fastapi.tiangolo.com/) server. In this initial lab, the backend is essentially an "echo" service. It receives the user's message and, for simplicity, sends the same message back as the "bot's response." This lab focuses on getting the fundamental communication pipeline working.

**Key Takeaway:** Establishes the basic frontend-backend communication that all future labs will rely on.

---

### Lab 2: Giving it a Voice - Text and Audio I/O (`lab2-echo-text-audio`)

This lab makes the chatbot more accessible by adding voice interaction, turning it into a voice-first experience.

**How it Works:**
-   **Frontend:** The `widget.html` is upgraded to use the browser's built-in **Web Speech API**.
    -   **Speech-to-Text:** When the user clicks the microphone, the browser listens, transcribes their speech into text, and sends that text to the backend.
    -   **Text-to-Speech:** If the message was initiated by voice, the frontend uses the API to speak the backend's text response aloud.
-   **Backend:** The backend is slightly modified to recognize a `voice_mode` flag from the frontend, but its core logic remains a simple echo.

**Key Takeaway:** Demonstrates how to create a multi-modal (text and voice) user interface using standard browser APIs.

---

### Lab 3: Adding Intelligence - LLM Integration (`lab3-add-llm`)

This is the turning point where our application goes from a simple "bot" to a true "AI." The echo logic is replaced with a real Large Language Model.

**How it Works:**
-   **Backend:** Instead of echoing the user's message, the backend now makes a call to the **Google Gemini API**.
    -   It takes the user's question.
    -   It sends that question to the Gemini model.
    -   It receives the generated text response from the LLM.
    -   It forwards this intelligent response back to the frontend.

**Key Takeaway:** The chatbot is no longer scripted or simplistic; it can now understand and generate human-like text on a wide variety of topics.

---

### Lab 4: Grounding in Reality - Retrieval Augmented Generation (RAG) (`lab4-add-rag`)

While the LLM is intelligent, it doesn't know about our private or specific data. Lab 4 solves this by implementing Retrieval Augmented Generation (RAG), giving the chatbot a long-term memory.

**How it Works:**
-   **Knowledge Ingestion:** A new `/ingest-file` endpoint is added. This allows us to upload a text file (like `sample_kb.txt`) containing our custom knowledge.
    1.  The text is split into smaller chunks.
    2.  Each chunk is converted into a numerical representation (an "embedding") using a local embedding model.
    3.  These embeddings are stored in a **Qdrant vector database**.
-   **Chat Logic:** The `/chat` endpoint is now much smarter.
    1.  **Retrieve:** When a user asks a question, the backend first creates an embedding of the question and uses it to search the Qdrant database for the most relevant chunks of text from the knowledge base.
    2.  **Augment:** The retrieved text chunks (the "context") are added to the user's original question.
    3.  **Generate:** This combined text (context + question) is sent to the Gemini LLM. The prompt instructs the LLM to answer the question *based on the provided context*.

**Key Takeaway:** RAG allows us to ground the LLM's responses in factual, private data, making the chatbot an expert on a specific domain and reducing the chance of the model "making things up."

---

### Lab 5: Making it Act - Function Calling (`lab5-function-calling`)

The final lab transforms the chatbot from a conversationalist into an agent that can take action. It does this by giving the LLM the ability to use "tools."

**How it Works:**
-   **Tool Definition:** In the backend, we define a regular Python function, like `get_exchange_rate(currency_code)`, and make the Gemini model aware of its existence, including what it does and what arguments it takes.
-   **Intelligent Execution Loop:** The `/chat` endpoint now has a multi-step conversation with the LLM.
    1.  The user's prompt is sent to the model.
    2.  The LLM analyzes the prompt. If it determines that it needs to get a real-time exchange rate, it doesn't generate a text response. Instead, it sends back a special request: "Call the `get_exchange_rate` function with the argument `currency_code='EUR'`."
    3.  The Python backend receives this request, executes the actual `get_exchange_rate` function, and gets the result (e.g., "1 EUR is worth 1.08 USD.").
    4.  This function result is sent *back* to the LLM.
    5.  The LLM receives the data, processes it, and generates the final, human-friendly text response (e.g., "The current exchange rate for EUR is $1.08.").

**Key Takeaway:** Function calling allows the LLM to interact with the real world, query APIs, access databases, or perform any action that can be encoded in a Python function, turning it into a true agent that can complete tasks.
