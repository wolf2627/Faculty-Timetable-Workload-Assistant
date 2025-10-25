#!/bin/bash

echo "Starting Faculty Timetable & Workload Assistant..."

# Start Ollama in the background
echo "Starting Ollama service..."
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to be ready
echo "Waiting for Ollama to start..."
max_retries=30
for i in $(seq 1 $max_retries); do
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "Ollama is ready!"
        break
    fi
    echo "Waiting for Ollama... ($i/$max_retries)"
    sleep 2
done

if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "Failed to start Ollama service"
    echo "Starting in basic mode without AI features..."
    streamlit run app.py --server.port=8501 --server.address=0.0.0.0 &
    STREAMLIT_PID=$!
    
    # Function to handle shutdown
    cleanup() {
        echo "Shutting down services..."
        kill $STREAMLIT_PID 2>/dev/null
        exit 0
    }
    
    # Set up signal handlers
    trap cleanup SIGTERM SIGINT
    wait
    exit 0
fi

# Try to pull a lightweight model
echo "Downloading lightweight AI model..."
if ollama pull phi3:mini; then
    echo "Phi-3 Mini model downloaded successfully!"
elif ollama pull llama3.2:1b; then
    echo "Llama 3.2 1B model downloaded successfully!"
elif ollama pull tinyllama; then
    echo "TinyLlama model downloaded successfully!"
else
    echo "Failed to download any model, starting without AI features..."
fi

# Start Streamlit app
echo "Starting Streamlit application..."
streamlit run app.py --server.port=8501 --server.address=0.0.0.0 &
STREAMLIT_PID=$!

# Function to handle shutdown
cleanup() {
    echo "Shutting down services..."
    kill $STREAMLIT_PID 2>/dev/null
    kill $OLLAMA_PID 2>/dev/null
    exit 0
}

# Set up signal handlers
trap cleanup SIGTERM SIGINT

# Wait for either process to exit
wait