# Faculty Timetable & Workload Assistant

A Dockerized AI-powered assistant for managing faculty timetables and workload using Ollama (Mistral) and Streamlit.

## Features

- 🎓 Faculty workload management
- 📅 Timetable scheduling assistance
- 🤖 AI-powered query answering using Mistral LLM
- 📊 Interactive data visualization
- 🐳 Fully containerized with Docker
- 💻 CPU-only execution (no GPU required)

## System Requirements

- Docker Engine 20.10+
- Docker Compose 2.0+
- Minimum 4GB RAM
- 2+ CPU cores recommended
- ~10GB disk space (for model storage)

## Quick Start

### Option 1: Using Docker Compose (Recommended)

1. **Clone or navigate to the project directory:**
   ```bash
   cd <project_location>
   ```

2. **Build and start the container:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Open your browser and navigate to: `http://localhost:8501`
   - Wait for the Ollama service to start and the Mistral model to download (first run only)

### Option 2: Using Docker directly

1. **Build the Docker image:**
   ```bash
   docker build -t faculty-timetable-agent .
   ```

2. **Run the container:**
   ```bash
   docker run -p 8501:8501 -p 11434:11434 --name faculty-agent faculty-timetable-agent
   ```

3. **Access the application:**
   - Open your browser and navigate to: `http://localhost:8501`

## First Run Information

⚠️ **Important:** The first startup will take 5-10 minutes as it downloads the Mistral model (~4GB). Subsequent starts will be much faster.

You can monitor the progress by checking the container logs:
```bash
docker-compose logs -f faculty-timetable-agent
```

## Usage Examples

Once the application is running, you can ask questions like:

- "Who is free on Tuesday at 2 PM?"
- "What is Prof. Sharma's current workload?"
- "Which faculty members are teaching AI & ML?"
- "Are there any policy violations in the current schedule?"
- "Show me the schedule for Monday"

## Data Structure

The system uses three main data files:

### faculty_workload.csv
```csv
FacultyID,Name,Department,Course,HoursPerWeek
F101,Prof. Sharma,CSE,Data Structures,6
```

### timetable.csv
```csv
Day,Time,Course,Faculty,Room
Monday,10:00-11:00,Data Structures,Prof. Sharma,Room 201
```

### policies.txt
Contains university policies and constraints for scheduling.

## Configuration

### Environment Variables

- `OLLAMA_HOST`: Ollama server host (default: 0.0.0.0)
- `STREAMLIT_SERVER_PORT`: Streamlit port (default: 8501)
- `STREAMLIT_SERVER_ADDRESS`: Streamlit address (default: 0.0.0.0)

### Resource Limits

The docker-compose.yml includes resource limits:
- Memory: 4GB
- CPU: 2 cores

Adjust these based on your system capabilities.

## Updating Data

To update the faculty data, timetable, or policies:

1. **Modify the files in the `data/` directory**
2. **Restart the container:**
   ```bash
   docker-compose restart
   ```

## Troubleshooting

### Container won't start
- Check available disk space (need ~10GB for models)
- Ensure ports 8501 and 11434 are not in use
- Check Docker logs: `docker-compose logs`

### Ollama connection issues
- Wait for the model to finish downloading
- Check if Ollama service is running inside container
- Verify the Mistral model is properly pulled

### Performance issues
- Increase memory allocation in docker-compose.yml
- Ensure sufficient CPU resources
- Monitor system resources with `docker stats`

## Development

### Adding new models
To use a different Ollama model, modify the startup script:
```bash
# In start.sh, change:
ollama pull mistral:latest
# To:
ollama pull llama2:latest
```

Then update the model name in `app.py`:
```python
llm = Ollama(model="llama2:latest", base_url="http://localhost:11434")
```

### Customizing the interface
Modify `app.py` to add new features or change the UI layout.

## Architecture

```
┌─────────────────────────────────────┐
│            Docker Container         │
│  ┌─────────────┐  ┌─────────────┐   │
│  │  Streamlit  │  │   Ollama    │   │
│  │    App      │◄─┤   Mistral   │   │
│  │             │  │    Model    │   │
│  └─────────────┘  └─────────────┘   │
│           │                         │
│  ┌─────────────────────────────┐    │
│  │        Data Files           │    │
│  │  • faculty_workload.csv     │    │
│  │  • timetable.csv           │    │
│  │  • policies.txt            │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

## License

This project is for educational purposes. Ensure you comply with Ollama and model licensing terms.

## Support

For issues and questions:
1. Check the container logs
2. Verify system requirements
3. Ensure all required files are present
4. Check network connectivity for model downloads