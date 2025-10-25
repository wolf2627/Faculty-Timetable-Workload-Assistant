# Use Ubuntu as base image for better compatibility
FROM ubuntu:22.04

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    curl \
    wget \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create symlink for python
RUN ln -s /usr/bin/python3 /usr/bin/python

# Set working directory
WORKDIR /app

# Copy application files
COPY requirements.txt .

# Install Python dependencies
RUN pip3 install --upgrade pip setuptools wheel
# Install in stages to better handle conflicts
RUN pip3 install --no-cache-dir streamlit==1.28.1 pandas==2.0.3 numpy==1.24.3 requests==2.31.0
RUN pip3 install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu torch==2.0.1+cpu torchvision==0.15.2+cpu torchaudio==2.0.2+cpu
RUN pip3 install --no-cache-dir transformers==4.30.2 sentence-transformers==2.2.2 tokenizers==0.13.3 huggingface-hub==0.16.4
RUN pip3 install --no-cache-dir langchain==0.1.0 langchain-community==0.0.10 langchain-core==0.1.12
RUN pip3 install --no-cache-dir chromadb==0.4.22 pydantic==1.10.12 typing-extensions==4.7.1 tiktoken==0.5.1

# Copy startup script
COPY start.sh .
RUN chmod +x start.sh

# Expose ports
EXPOSE 8501 11434

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Start services
CMD ["./start.sh"]
