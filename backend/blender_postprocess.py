import subprocess
import os
import tempfile
import asyncio
import logging
from typing import Optional

from .config import BLENDER_PATH, GENERATED_MODELS_PATH

logger = logging.getLogger(__name__)

class BlenderPostprocessor:
    """Handle Blender-based mesh postprocessing operations"""
    
    def __init__(self):
        self.blender_path = BLENDER_PATH
        self._check_blender_installation()
    
    def _check_blender_installation(self):
        """Check if Blender is available"""
        try:
            result = subprocess.run([self.blender_path, "--version"], 
                                  capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                logger.info(f"Blender found: {result.stdout.split()[0:2]}")
            else:
                logger.warning("Blender not found or not working properly")
        except Exception as e:
            logger.warning(f"Blender check failed: {e}")
    
    async def postprocess_mesh(
        self,
        input_path: str,
        output_path: Optional[str] = None,
        operations: list = None
    ) -> str:
        """Postprocess mesh using Blender"""
        
        if output_path is None:
            base_name = os.path.splitext(input_path)[0]
            output_path = f"{base_name}_processed.gltf"
        
        if operations is None:
            operations = ["remesh", "uv_unwrap", "optimize"]
        
        # Create Blender script
        script_content = self._generate_blender_script(input_path, output_path, operations)
        
        # Write script to temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as script_file:
            script_file.write(script_content)
            script_path = script_file.name
        
        try:
            # Run Blender in background mode
            cmd = [
                self.blender_path,
                "--background",
                "--python", script_path
            ]
            
            logger.info(f"Running Blender postprocessing: {' '.join(operations)}")
            
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await result.communicate()
            
            if result.returncode == 0:
                logger.info("Blender postprocessing completed successfully")
                return output_path
            else:
                logger.error(f"Blender postprocessing failed: {stderr.decode()}")
                # Return original file if processing failed
                return input_path
                
        except Exception as e:
            logger.error(f"Blender execution failed: {e}")
            return input_path
            
        finally:
            # Clean up script file
            try:
                os.unlink(script_path)
            except:
                pass
    
    def _generate_blender_script(self, input_path: str, output_path: str, operations: list) -> str:
        """Generate Blender Python script for postprocessing"""
        
        script = f'''
import bpy
import bmesh
import os

# Clear existing mesh
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

try:
    # Import model
    if "{input_path}".endswith('.gltf') or "{input_path}".endswith('.glb'):
        bpy.ops.import_scene.gltf(filepath="{input_path}")
    elif "{input_path}".endswith('.obj'):
        bpy.ops.import_scene.obj(filepath="{input_path}")
    elif "{input_path}".endswith('.ply'):
        bpy.ops.import_mesh.ply(filepath="{input_path}")
    else:
        print(f"Unsupported file format: {input_path}")
        exit(1)
    
    # Select all imported objects
    bpy.ops.object.select_all(action='SELECT')
    
    # Join all objects
    if len(bpy.context.selected_objects) > 1:
        bpy.ops.object.join()
    
    # Get the active object
    obj = bpy.context.active_object
    if obj and obj.type == 'MESH':
        
        # Switch to Edit mode
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        
'''
        
        # Add operations based on requested list
        if "remesh" in operations:
            script += '''
        # Remesh operation
        bpy.ops.object.mode_set(mode='OBJECT')
        bpy.ops.object.modifier_add(type='REMESH')
        bpy.context.object.modifiers["Remesh"].mode = 'VOXEL'
        bpy.context.object.modifiers["Remesh"].voxel_size = 0.1
        bpy.ops.object.modifier_apply(modifier="Remesh")
        bpy.ops.object.mode_set(mode='EDIT')
        
'''
        
        if "clean" in operations:
            script += '''
        # Clean mesh
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.remove_doubles()
        bpy.ops.mesh.dissolve_degenerate()
        bpy.ops.mesh.fill_holes()
        
'''
        
        if "uv_unwrap" in operations:
            script += '''
        # UV unwrap
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=66, island_margin=0.02)
        
'''
        
        if "optimize" in operations:
            script += '''
        # Optimize mesh
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.quads_convert_to_tris()
        bpy.ops.mesh.tris_convert_to_quads()
        
'''
        
        script += f'''
        # Return to Object mode
        bpy.ops.object.mode_set(mode='OBJECT')
        
        # Recalculate normals
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        
    # Export processed model
    bpy.ops.export_scene.gltf(filepath="{output_path}", 
                              export_format='GLTF_SEPARATE',
                              export_materials='EXPORT',
                              export_texcoords=True,
                              export_normals=True)
    
    print("Blender postprocessing completed successfully")
    
except Exception as e:
    print(f"Blender postprocessing error: {{e}}")
    exit(1)
'''
        
        return script
    
    async def remesh_model(self, input_path: str, voxel_size: float = 0.1) -> str:
        """Apply voxel remeshing to model"""
        return await self.postprocess_mesh(input_path, operations=["remesh"])
    
    async def uv_unwrap_model(self, input_path: str) -> str:
        """Apply UV unwrapping to model"""
        return await self.postprocess_mesh(input_path, operations=["uv_unwrap"])
    
    async def optimize_model(self, input_path: str) -> str:
        """Optimize mesh topology"""
        return await self.postprocess_mesh(input_path, operations=["clean", "optimize"])
    
    async def full_postprocess(self, input_path: str) -> str:
        """Apply full postprocessing pipeline"""
        return await self.postprocess_mesh(
            input_path, 
            operations=["remesh", "clean", "uv_unwrap", "optimize"]
        )

# Standalone functions for direct use
async def postprocess_mesh_file(input_path: str, output_path: str = None) -> str:
    """Postprocess a mesh file using Blender"""
    processor = BlenderPostprocessor()
    return await processor.postprocess_mesh(input_path, output_path)

def create_blender_script(input_file: str, output_file: str, operations: list) -> str:
    """Create a Blender script for mesh postprocessing"""
    processor = BlenderPostprocessor()
    return processor._generate_blender_script(input_file, output_file, operations)
