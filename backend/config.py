import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Server Configuration
BACKEND_PORT = int(os.getenv("BACKEND_PORT", 8000))
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", 3000))

# Database
DATABASE_PATH = os.getenv("DATABASE_PATH", "./db/presets.db")

# ML Model Configuration
DEVICE = os.getenv("DEVICE", "cuda")
POINT_E_MODEL = os.getenv("POINT_E_MODEL", "openai/point-e")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", 1))
MAX_VERTICES = int(os.getenv("MAX_VERTICES", 100000))

# Blender Configuration
BLENDER_PATH = os.getenv("BLENDER_PATH", "/usr/bin/blender")

# File Storage
GENERATED_MODELS_PATH = os.getenv("GENERATED_MODELS_PATH", "./generated_models")
STATIC_FILES_PATH = os.getenv("STATIC_FILES_PATH", "./static")

# API Configuration
MAX_GENERATION_TIME = int(os.getenv("MAX_GENERATION_TIME", 600))
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000"
]

# GPU Memory Management
CUDA_MEMORY_FRACTION = float(os.getenv("CUDA_MEMORY_FRACTION", 0.8))
ENABLE_CPU_FALLBACK = os.getenv("ENABLE_CPU_FALLBACK", "true").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "./logs/app.log")

# Style Presets Configuration
STYLE_PRESETS = {
    'Kerala_traditional': {
        'keywords': 'traditional Kerala architecture, pitched clay tile roof, wooden columns, inner courtyard, carved wooden details, laterite stone walls',
        'scale': 1.0,
        'roof_slope': 45,
        'eave_depth': 1.5,
        'modifiers': ['heavier timber details', 'traditional carved elements', 'stone accent walls']
    },
    'Kerala_contemporary': {
        'keywords': 'contemporary Kerala house, clean lines, large windows, flat and sloped roof combination, modern materials',
        'scale': 1.2,
        'roof_slope': 30,
        'eave_depth': 1.2,
        'modifiers': ['glass facade emphasis', 'mixed roof forms', 'minimal modern details']
    },
    'Contemporary_modern': {
        'keywords': 'modern minimalist architecture, glass facades, geometric forms, sustainable materials',
        'scale': 1.1,
        'roof_slope': 15,
        'eave_depth': 0.8,
        'modifiers': ['geometric emphasis', 'sustainable materials', 'minimalist glass design']
    }
}

# Ensure directories exist
os.makedirs(GENERATED_MODELS_PATH, exist_ok=True)
os.makedirs(STATIC_FILES_PATH, exist_ok=True)
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
