# Use a lightweight Python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install build dependencies (needed for some vector libraries)
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

# Copy requirements and install from the backend directory
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code from the backend directory
COPY backend/main.py .

# Copy the knowledge base file from the project root
COPY sample_kb.txt .

# Expose the port
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
