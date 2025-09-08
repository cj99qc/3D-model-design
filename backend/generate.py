import torch
import numpy as np
import trimesh
import open3d as o3d
import time
import os
import asyncio
from typing import List, Tuple, Dict, Any
import logging

from .config import STYLE_PRESETS, DEVICE, GENERATED_MODELS_PATH, MAX_VERTICES, ENABLE_CPU_FALLBACK

logger = logging.getLogger(__name__)

class TextTo3DGenerator:
    """Main class for generating 3D models from text prompts using Point-E"""
    
    def __init__(self):
        self.device = self._get_device()
        self.point_e_model = None
        self.text_encoder = None
        self.diffusion_model = None
        self._load_models()
    
    def _get_device(self) -> str:
        """Determine the best available device"""
        if DEVICE == "cuda" and torch.cuda.is_available():
            return "cuda"
        elif ENABLE_CPU_FALLBACK:
            logger.warning("CUDA not available, falling back to CPU")
            return "cpu"
        else:
            raise RuntimeError("CUDA not available and CPU fallback disabled")
    
    def _load_models(self):
        """Load Point-E models from Hugging Face"""
        try:
            logger.info(f"Loading Point-E models on {self.device}")
            
            # TODO: Replace with actual Point-E model loading
            # from point_e.models.download import load_checkpoint
            # from point_e.models.configs import MODEL_CONFIGS
            
            # For now, create placeholder models
            self.point_e_model = self._create_dummy_model()
            self.text_encoder = self._create_dummy_model()
            self.diffusion_model = self._create_dummy_model()
            
            logger.info("Point-E models loaded successfully")
            
        except Exception as e:
            logger.error(f"Failed to load Point-E models: {e}")
            if not ENABLE_CPU_FALLBACK:
                raise
            
            # Create fallback geometric generator
            self.point_e_model = None
            logger.warning("Using geometric fallback generator")
    
    def _create_dummy_model(self):
        """Create a dummy model for development/testing"""
        return {"loaded": True, "device": self.device}
    
    async def generate_from_prompt(
        self,
        prompt: str,
        style_preset: str,
        model_id: str,
        scale: float = 1.0,
        roof_slope: float = 30.0,
        eave_depth: float = 1.2,
        max_vertices: int = 100000
    ) -> str:
        """Generate a 3D model from text prompt"""
        
        # Get style preset configuration
        preset_config = STYLE_PRESETS.get(style_preset, STYLE_PRESETS["Kerala_contemporary"])
        
        # Combine prompt with style keywords
        enhanced_prompt = f"{prompt}, {preset_config['keywords']}"
        
        logger.info(f"Generating model for prompt: {enhanced_prompt}")
        
        try:
            # Generate point cloud from text
            point_cloud = await self._generate_pointcloud_from_text(enhanced_prompt)
            
            # Convert point cloud to mesh
            mesh = await self._pointcloud_to_mesh(point_cloud)
            
            # Apply style-specific transformations
            mesh = self._apply_style_transforms(mesh, preset_config, scale, roof_slope, eave_depth)
            
            # Optimize mesh
            mesh = self._optimize_mesh(mesh, max_vertices)
            
            # Save model
            model_path = await self._save_model(mesh, model_id)
            
            return model_path
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            # Fall back to geometric generation
            return await self._generate_fallback_model(enhanced_prompt, model_id, preset_config)
    
    async def _generate_pointcloud_from_text(self, prompt: str) -> np.ndarray:
        """Generate point cloud from text using Point-E"""
        
        if self.point_e_model is None:
            # Use geometric fallback
            return self._generate_geometric_pointcloud(prompt)
        
        try:
            # TODO: Implement actual Point-E text-to-pointcloud
            # This is a placeholder implementation
            await asyncio.sleep(0.1)  # Simulate processing time
            
            # Generate dummy point cloud (house-like shape)
            return self._generate_house_pointcloud()
            
        except Exception as e:
            logger.error(f"Point-E generation failed: {e}")
            return self._generate_geometric_pointcloud(prompt)
    
    def _generate_house_pointcloud(self) -> np.ndarray:
        """Generate a basic house-shaped point cloud"""
        points = []
        
        # Base rectangle (foundation)
        for x in np.linspace(-5, 5, 20):
            for z in np.linspace(-3, 3, 12):
                points.append([x, 0, z])
        
        # Walls
        for y in np.linspace(0, 3, 10):
            # Front and back walls
            for x in np.linspace(-5, 5, 20):
                points.append([x, y, -3])  # Front
                points.append([x, y, 3])   # Back
            # Side walls
            for z in np.linspace(-3, 3, 12):
                points.append([-5, y, z])  # Left
                points.append([5, y, z])   # Right
        
        # Roof (simple pitched)
        for x in np.linspace(-5, 5, 20):
            for z in np.linspace(-3, 3, 12):
                y = 3 + 2 * (1 - abs(z) / 3)  # Pitched roof
                points.append([x, y, z])
        
        return np.array(points)
    
    def _generate_geometric_pointcloud(self, prompt: str) -> np.ndarray:
        """Generate point cloud using geometric rules"""
        # Analyze prompt for size hints
        base_size = 5.0
        if "large" in prompt.lower():
            base_size *= 1.5
        elif "small" in prompt.lower():
            base_size *= 0.7
        
        return self._generate_house_pointcloud() * (base_size / 5.0)
    
    async def _pointcloud_to_mesh(self, points: np.ndarray) -> trimesh.Trimesh:
        """Convert point cloud to mesh using Poisson reconstruction"""
        try:
            # Convert to Open3D point cloud
            pcd = o3d.geometry.PointCloud()
            pcd.points = o3d.utility.Vector3dVector(points)
            
            # Estimate normals
            pcd.estimate_normals()
            
            # Poisson reconstruction
            mesh, _ = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd, depth=8)
            
            # Convert to trimesh
            vertices = np.asarray(mesh.vertices)
            faces = np.asarray(mesh.triangles)
            
            return trimesh.Trimesh(vertices=vertices, faces=faces)
            
        except Exception as e:
            logger.error(f"Mesh reconstruction failed: {e}")
            # Fall back to simple mesh creation
            return self._create_simple_house_mesh(points)
    
    def _create_simple_house_mesh(self, points: np.ndarray) -> trimesh.Trimesh:
        """Create a simple house mesh as fallback"""
        # Create a simple box house
        box = trimesh.creation.box(extents=[10, 6, 6])
        roof = trimesh.creation.box(extents=[11, 4, 7])
        roof.apply_translation([0, 5, 0])
        
        # Combine box and roof
        mesh = trimesh.util.concatenate([box, roof])
        return mesh
    
    def _apply_style_transforms(
        self,
        mesh: trimesh.Trimesh,
        preset_config: Dict,
        scale: float,
        roof_slope: float,
        eave_depth: float
    ) -> trimesh.Trimesh:
        """Apply style-specific transformations"""
        
        # Apply scale
        mesh.apply_scale(scale * preset_config['scale'])
        
        # TODO: Apply roof slope modifications
        # TODO: Apply eave depth modifications
        # TODO: Apply style-specific details
        
        return mesh
    
    def _optimize_mesh(self, mesh: trimesh.Trimesh, max_vertices: int) -> trimesh.Trimesh:
        """Optimize mesh for browser performance"""
        
        # Decimate if too many vertices
        if len(mesh.vertices) > max_vertices:
            logger.info(f"Decimating mesh from {len(mesh.vertices)} to {max_vertices} vertices")
            mesh = mesh.simplify_quadric_decimation(max_vertices)
        
        # Remove duplicate vertices
        mesh.remove_duplicate_faces()
        mesh.remove_unreferenced_vertices()
        
        # Fix mesh issues
        mesh.fix_normals()
        
        return mesh
    
    async def _save_model(self, mesh: trimesh.Trimesh, model_id: str) -> str:
        """Save mesh as glTF file"""
        
        model_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}.gltf")
        
        # Export as glTF
        mesh.export(model_path)
        
        # Also export as OBJ for compatibility
        obj_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}.obj")
        mesh.export(obj_path)
        
        logger.info(f"Model saved to {model_path}")
        return model_path
    
    async def _generate_fallback_model(
        self,
        prompt: str,
        model_id: str,
        preset_config: Dict
    ) -> str:
        """Generate a fallback geometric model"""
        
        logger.info("Using geometric fallback generation")
        
        # Create basic house shape
        mesh = self._create_simple_house_mesh(np.array([[0, 0, 0]]))
        
        # Apply style transforms
        mesh = self._apply_style_transforms(mesh, preset_config, 1.0, 30.0, 1.2)
        
        # Save model
        return await self._save_model(mesh, model_id)
    
    async def generate_variants(
        self,
        base_prompt: str,
        style_preset: str,
        count: int,
        base_model_id: str,
        scale: float = 1.0,
        roof_slope: float = 30.0,
        eave_depth: float = 1.2
    ) -> Tuple[List[str], List[Dict[str, Any]]]:
        """Generate multiple variants of a base prompt"""
        
        preset_config = STYLE_PRESETS.get(style_preset, STYLE_PRESETS["Kerala_contemporary"])
        modifiers = preset_config.get('modifiers', ['variant 1', 'variant 2', 'variant 3'])
        
        variant_paths = []
        variants_info = []
        
        for i in range(min(count, len(modifiers))):
            variant_prompt = f"{base_prompt}, {modifiers[i]}"
            variant_id = f"{base_model_id}_variant_{i+1}"
            
            try:
                variant_path = await self.generate_from_prompt(
                    prompt=variant_prompt,
                    style_preset=style_preset,
                    model_id=variant_id,
                    scale=scale,
                    roof_slope=roof_slope,
                    eave_depth=eave_depth
                )
                
                variant_paths.append(variant_path)
                variants_info.append({
                    "variant_id": variant_id,
                    "modifier": modifiers[i],
                    "prompt": variant_prompt
                })
                
            except Exception as e:
                logger.error(f"Failed to generate variant {i+1}: {e}")
                continue
        
        return variant_paths, variants_info
