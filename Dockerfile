FROM nvidia/cuda:12.1-devel-ubuntu22.04

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3-pip \
    python3-dev \
    blender \
    nodejs \
    npm \
    git \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set Python 3.10 as default
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.10 1

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Install Node.js dependencies
COPY frontend/package.json frontend/package-lock.json* ./frontend/
RUN cd frontend && npm install

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/generated_models /app/db

# Set environment variables
ENV PYTHONPATH=/app
ENV BACKEND_PORT=8000
ENV FRONTEND_PORT=3000
ENV DEVICE=cuda
ENV BLENDER_PATH=/usr/bin/blender

# Expose ports
EXPOSE 8000 3000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Start both backend and frontend
CMD ["sh", "-c", "uvicorn backend.app:app --host 0.0.0.0 --port 8000 & cd frontend && npm start"]
