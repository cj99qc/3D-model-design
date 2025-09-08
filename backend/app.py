from fastapi import FastAPI, HTTPException, BackgroundTasks, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import asyncio
import time
import uuid
import logging
import os
from datetime import datetime
from typing import List, Dict, Any

from .config import *
from .models import *
from .generate import TextTo3DGenerator
from .parametric_floorplan import ParametricGenerator
from .blender_postprocess import BlenderPostprocessor

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Text-to-3D Architecture Design API",
    description="Generate 3D house models from text prompts with Kerala architectural presets",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for serving generated models
app.mount("/static", StaticFiles(directory=STATIC_FILES_PATH), name="static")
app.mount("/models", StaticFiles(directory=GENERATED_MODELS_PATH), name="models")

# Initialize generators (will be loaded on startup)
text_to_3d_generator = None
parametric_generator = None
blender_processor = None

@app.on_event("startup")
async def startup_event():
    """Initialize ML models and processors on startup"""
    global text_to_3d_generator, parametric_generator, blender_processor
    
    logger.info("Initializing Text-to-3D generators...")
    try:
        text_to_3d_generator = TextTo3DGenerator()
        parametric_generator = ParametricGenerator()
        blender_processor = BlenderPostprocessor()
        logger.info("All generators initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize generators: {e}")
        # Continue without failing - will handle gracefully in endpoints

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    import torch
    import psutil
    
    gpu_available = torch.cuda.is_available()
    device = DEVICE if gpu_available else "cpu"
    
    memory_usage = {}
    if gpu_available:
        memory_usage["gpu_memory_allocated"] = torch.cuda.memory_allocated() / 1024**3  # GB
        memory_usage["gpu_memory_reserved"] = torch.cuda.memory_reserved() / 1024**3  # GB
    
    memory_usage["cpu_memory_percent"] = psutil.virtual_memory().percent
    
    return HealthResponse(
        status="healthy",
        device=device,
        gpu_available=gpu_available,
        memory_usage=memory_usage,
        uptime=time.time()  # Simplified uptime
    )

@app.get("/presets")
async def get_style_presets():
    """Get available style presets"""
    return {"presets": STYLE_PRESETS}

@app.post("/generate", response_model=GenerationResponse)
async def generate_model(request: GenerationRequest, background_tasks: BackgroundTasks):
    """Generate a single 3D model from text prompt"""
    if not text_to_3d_generator:
        raise HTTPException(status_code=503, detail="Text-to-3D generator not initialized")
    
    model_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"Starting generation for model {model_id}")
        
        # Generate the model
        model_path = await text_to_3d_generator.generate_from_prompt(
            prompt=request.prompt,
            style_preset=request.style_preset,
            model_id=model_id,
            scale=request.scale,
            roof_slope=request.roof_slope,
            eave_depth=request.eave_depth,
            max_vertices=request.max_vertices
        )
        
        generation_time = time.time() - start_time
        
        # TODO: Get actual vertex count from generated model
        vertex_count = 50000  # Placeholder
        
        return GenerationResponse(
            model_id=model_id,
            model_paths=[model_path],
            generation_time=generation_time,
            vertex_count=vertex_count,
            status="completed"
        )
        
    except Exception as e:
        logger.error(f"Generation failed for model {model_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.post("/variants", response_model=VariantResponse)
async def generate_variants(request: VariantRequest):
    """Generate multiple variants of a base prompt"""
    if not text_to_3d_generator:
        raise HTTPException(status_code=503, detail="Text-to-3D generator not initialized")
    
    base_model_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"Starting variant generation for base model {base_model_id}")
        
        variant_paths, variants_info = await text_to_3d_generator.generate_variants(
            base_prompt=request.base_prompt,
            style_preset=request.style_preset,
            count=request.count,
            base_model_id=base_model_id,
            scale=request.scale,
            roof_slope=request.roof_slope,
            eave_depth=request.eave_depth
        )
        
        generation_time = time.time() - start_time
        
        return VariantResponse(
            base_model_id=base_model_id,
            variant_paths=variant_paths,
            generation_time=generation_time,
            variants_info=variants_info,
            status="completed"
        )
        
    except Exception as e:
        logger.error(f"Variant generation failed for base model {base_model_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Variant generation failed: {str(e)}")

@app.post("/parametric", response_model=ParametricResponse)
async def generate_parametric(request: ParametricRequest):
    """Generate a model using parametric floorplan approach"""
    if not parametric_generator:
        raise HTTPException(status_code=503, detail="Parametric generator not initialized")
    
    model_id = str(uuid.uuid4())
    start_time = time.time()
    
    try:
        logger.info(f"Starting parametric generation for model {model_id}")
        
        floorplan_path, model_path, rooms_info = await parametric_generator.generate_from_program(
            program=request.program,
            style_preset=request.style_preset,
            model_id=model_id,
            plot_dimensions=request.plot_dimensions,
            orientation=request.orientation,
            scale=request.scale
        )
        
        generation_time = time.time() - start_time
        
        return ParametricResponse(
            model_id=model_id,
            floorplan_path=floorplan_path,
            model_path=model_path,
            rooms_info=rooms_info,
            generation_time=generation_time,
            status="completed"
        )
        
    except Exception as e:
        logger.error(f"Parametric generation failed for model {model_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Parametric generation failed: {str(e)}")

@app.get("/models/{model_id}")
async def get_model(model_id: str):
    """Get generated model file"""
    model_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}.gltf")
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model not found")
    return FileResponse(model_path)

@app.get("/models/{model_id}/download/{format}")
async def download_model(model_id: str, format: str):
    """Download model in specified format (gltf, obj)"""
    if format not in ["gltf", "obj"]:
        raise HTTPException(status_code=400, detail="Unsupported format. Use 'gltf' or 'obj'")
    
    model_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}.{format}")
    if not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail="Model file not found")
    
    return FileResponse(
        model_path,
        media_type='application/octet-stream',
        filename=f"{model_id}.{format}"
    )

# TODO: Add preset CRUD endpoints
# @app.get("/presets")
# @app.post("/presets")
# @app.get("/presets/{preset_id}")
# @app.put("/presets/{preset_id}")
# @app.delete("/presets/{preset_id}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=BACKEND_PORT)
