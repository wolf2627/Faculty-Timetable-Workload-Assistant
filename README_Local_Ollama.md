# Faculty Timetable Agent - Local Ollama Setup

## Prerequisites

### 1. Install Ollama Locally
```bash
# Install Ollama on your host system
curl -fsSL https://ollama.com/install.sh | sh
```

### 2. Start Ollama Service
```bash
# Start Ollama service
ollama serve
```

### 3. Download a Model (Required)
```bash
# Download Gemma 2B (recommended - lightweight)
ollama pull gemma:2b

# Or download TinyLlama (even smaller)
ollama pull tinyllama

# Or download Llama 3.2 3B (more capable)
ollama pull llama3.2:3b
```

## Running the Application

### 1. Build and Start the Container
```bash
cd <project_Location>
docker compose up --build
```

### 2. Access the Application
- Open your browser to: http://localhost:8501
- The application will automatically connect to your local Ollama instance

## Troubleshooting

### If the app can't connect to Ollama:
1. Ensure Ollama is running: `ollama serve`
2. Check if models are available: `ollama list`
3. Verify Ollama is accessible: `curl http://localhost:11434/api/tags`

### Expected Models (in order of preference):
1. `gemma:2b` - Recommended (1.6GB)
2. `tinyllama` - Smallest (637MB)
3. `llama3.2:3b` - More capable (2GB)
4. `llama3:8b` - Most capable (4.7GB)
5. `phi3:mini` - Alternative (2.3GB)
6. `mistral:7b` - Alternative (4.1GB)

## Benefits of Local Ollama
- ✅ Reduced Docker container size
- ✅ Easier model management
- ✅ Better resource utilization
- ✅ Can use models across multiple applications
- ✅ Easier debugging and troubleshooting