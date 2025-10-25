#!/bin/bash

echo "Starting Faculty Timetable & Workload Assistant..."
echo "Note: This container expects Ollama to be running on the host system"

# Wait for host Ollama to be available
echo "Checking for Ollama service on host..."
max_retries=30
for i in $(seq 1 $max_retries); do
    if curl -s http://host.docker.internal:11434/api/tags > /dev/null 2>&1; then
        echo "Ollama service found on host!"
        break
    elif curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "Ollama service found on localhost!"
        break
    fi
    echo "Waiting for Ollama service... ($i/$max_retries)"
    sleep 2
done

if ! curl -s http://host.docker.internal:11434/api/tags > /dev/null 2>&1 && ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "WARNING: Could not connect to Ollama service. Please ensure Ollama is running on the host system."
    echo "You can start Ollama with: ollama serve"
fi

# Start Streamlit app
echo "Starting Streamlit application..."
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

# Wait for process to exit
wait