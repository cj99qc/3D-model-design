from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class GenerationRequest(BaseModel):
    prompt: str
    style_preset: str = "Kerala_contemporary"
    scale: float = 1.0
    roof_slope: float = 30.0
    eave_depth: float = 1.2
    max_vertices: int = 100000

class VariantRequest(BaseModel):
    base_prompt: str
    style_preset: str = "Kerala_contemporary"
    count: int = 3
    scale: float = 1.0
    roof_slope: float = 30.0
    eave_depth: float = 1.2

class ParametricRequest(BaseModel):
    program: str  # e.g., "4 bedrooms, 240 sqm, 2-car parking"
    style_preset: str = "Kerala_contemporary"
    plot_dimensions: Optional[str] = None  # e.g., "12m x 30m"
    orientation: Optional[str] = "south"
    scale: float = 1.0

class PresetModel(BaseModel):
    id: Optional[int] = None
    name: str
    prompt: str
    style_preset: str
    scale: float = 1.0
    roof_slope: float = 30.0
    eave_depth: float = 1.2
    parametric_program: Optional[str] = None
    created_at: Optional[datetime] = None

class GenerationResponse(BaseModel):
    model_id: str
    model_paths: List[str]
    generation_time: float
    vertex_count: int
    status: str = "completed"
    error_message: Optional[str] = None

class VariantResponse(BaseModel):
    base_model_id: str
    variant_paths: List[str]
    generation_time: float
    variants_info: List[Dict[str, Any]]
    status: str = "completed"

class ParametricResponse(BaseModel):
    model_id: str
    floorplan_path: str
    model_path: str
    rooms_info: Dict[str, Any]
    generation_time: float
    status: str = "completed"

class HealthResponse(BaseModel):
    status: str
    device: str
    gpu_available: bool
    memory_usage: Optional[Dict[str, float]] = None
    uptime: float

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    status_code: int = 500
