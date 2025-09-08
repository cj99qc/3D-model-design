import re
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
import matplotlib.pyplot as plt
import os
import asyncio
from typing import Dict, List, Tuple, Any
import logging

from .config import STYLE_PRESETS, GENERATED_MODELS_PATH

logger = logging.getLogger(__name__)

class ParametricGenerator:
    """Generate buildings using parametric floorplan approach"""
    
    def __init__(self):
        self.room_types = {
            'bedroom': {'min_area': 12, 'preferred_area': 16, 'aspect_ratio': (1.2, 1.8)},
            'master_bedroom': {'min_area': 20, 'preferred_area': 25, 'aspect_ratio': (1.2, 1.5)},
            'living': {'min_area': 20, 'preferred_area': 30, 'aspect_ratio': (1.0, 2.0)},
            'dining': {'min_area': 12, 'preferred_area': 18, 'aspect_ratio': (1.0, 1.5)},
            'kitchen': {'min_area': 10, 'preferred_area': 15, 'aspect_ratio': (1.0, 2.0)},
            'bathroom': {'min_area': 4, 'preferred_area': 6, 'aspect_ratio': (1.0, 1.5)},
            'parking': {'min_area': 15, 'preferred_area': 20, 'aspect_ratio': (1.0, 2.0)},
            'verandah': {'min_area': 8, 'preferred_area': 12, 'aspect_ratio': (2.0, 4.0)},
            'courtyard': {'min_area': 15, 'preferred_area': 25, 'aspect_ratio': (1.0, 1.5)}
        }
        
    async def generate_from_program(
        self,
        program: str,
        style_preset: str,
        model_id: str,
        plot_dimensions: str = None,
        orientation: str = "south",
        scale: float = 1.0
    ) -> Tuple[str, str, Dict[str, Any]]:
        """Generate building from program description"""
        
        logger.info(f"Generating parametric model from program: {program}")
        
        # Parse program
        rooms_info = self._parse_program(program)
        
        # Parse plot dimensions
        plot_width, plot_depth = self._parse_plot_dimensions(plot_dimensions)
        
        # Generate floorplan
        room_polygons = self._generate_floorplan(rooms_info, plot_width, plot_depth)
        
        # Create building shell
        building_mesh = self._extrude_building_shell(room_polygons, style_preset, scale)
        
        # Save floorplan visualization
        floorplan_path = await self._save_floorplan(room_polygons, model_id)
        
        # Save 3D model
        model_path = await self._save_building_mesh(building_mesh, model_id)
        
        return floorplan_path, model_path, rooms_info
    
    def _parse_program(self, program: str) -> Dict[str, Any]:
        """Parse program text to extract room requirements"""
        rooms_info = {
            'rooms': {},
            'total_area': 0,
            'parking_spaces': 0,
            'floors': 1
        }
        
        program_lower = program.lower()
        
        # Extract total area
        area_match = re.search(r'(\d+)\s*sqm|(\d+)\s*sq\.?m|(\d+)\s*square\s*meter', program_lower)
        if area_match:
            rooms_info['total_area'] = int(area_match.group(1) or area_match.group(2) or area_match.group(3))
        
        # Extract parking
        parking_match = re.search(r'(\d+)[-\s]*car|(\d+)\s*parking', program_lower)
        if parking_match:
            rooms_info['parking_spaces'] = int(parking_match.group(1) or parking_match.group(2))
        
        # Extract floors
        floor_match = re.search(r'(\d+)[-\s]*storey|(\d+)[-\s]*story|(\d+)\s*floor', program_lower)
        if floor_match:
            rooms_info['floors'] = int(floor_match.group(1) or floor_match.group(2) or floor_match.group(3))
        
        # Extract bedrooms
        bedroom_match = re.search(r'(\d+)\s*bedroom', program_lower)
        if bedroom_match:
            bedroom_count = int(bedroom_match.group(1))
            # Add master bedroom
            rooms_info['rooms']['master_bedroom'] = 1
            # Add regular bedrooms
            if bedroom_count > 1:
                rooms_info['rooms']['bedroom'] = bedroom_count - 1
        
        # Common room patterns
        room_patterns = {
            'living': r'living|lounge',
            'dining': r'dining',
            'kitchen': r'kitchen',
            'bathroom': r'(\d+)\s*bathroom|toilet',
            'verandah': r'verandah|veranda|porch',
            'courtyard': r'courtyard|court'
        }
        
        for room_type, pattern in room_patterns.items():
            match = re.search(pattern, program_lower)
            if match:
                # Try to extract count
                count_match = re.search(r'(\d+)', match.group(0))
                count = int(count_match.group(1)) if count_match else 1
                rooms_info['rooms'][room_type] = count
        
        # Add parking if specified
        if rooms_info['parking_spaces'] > 0:
            rooms_info['rooms']['parking'] = 1
        
        # Default rooms if not specified
        if not rooms_info['rooms']:
            rooms_info['rooms'] = {
                'bedroom': 2,
                'living': 1,
                'kitchen': 1,
                'bathroom': 2
            }
        
        return rooms_info
    
    def _parse_plot_dimensions(self, plot_dimensions: str) -> Tuple[float, float]:
        """Parse plot dimensions string"""
        if not plot_dimensions:
            return 15.0, 20.0  # Default plot size
        
        # Parse "12m x 30m" or "12 x 30"
        match = re.search(r'(\d+(?:\.\d+)?)\s*[mx]?\s*[x×]\s*(\d+(?:\.\d+)?)', plot_dimensions.lower())
        if match:
            return float(match.group(1)), float(match.group(2))
        
        return 15.0, 20.0
    
    def _generate_floorplan(self, rooms_info: Dict, plot_width: float, plot_depth: float) -> List[Dict]:
        """Generate floorplan layout"""
        
        # Calculate room areas based on total area
        total_built_area = rooms_info.get('total_area', 200)
        if total_built_area == 0:
            total_built_area = self._calculate_minimum_area(rooms_info['rooms'])
        
        # Allocate areas to rooms
        room_areas = self._allocate_room_areas(rooms_info['rooms'], total_built_area)
        
        # Generate room rectangles
        room_polygons = self._layout_rooms(room_areas, plot_width, plot_depth)
        
        return room_polygons
    
    def _calculate_minimum_area(self, rooms: Dict[str, int]) -> float:
        """Calculate minimum required area"""
        total_area = 0
        for room_type, count in rooms.items():
            if room_type in self.room_types:
                total_area += self.room_types[room_type]['min_area'] * count
        
        # Add circulation space (30%)
        return total_area * 1.3
    
    def _allocate_room_areas(self, rooms: Dict[str, int], total_area: float) -> Dict[str, float]:
        """Allocate areas to individual rooms"""
        room_areas = {}
        
        # Calculate base areas
        total_base_area = 0
        for room_type, count in rooms.items():
            if room_type in self.room_types:
                area = self.room_types[room_type]['preferred_area'] * count
                room_areas[f"{room_type}"] = area
                total_base_area += area
        
        # Scale to fit total area (leaving 20% for circulation)
        usable_area = total_area * 0.8
        scale_factor = usable_area / total_base_area if total_base_area > 0 else 1.0
        
        for room_key in room_areas:
            room_areas[room_key] *= scale_factor
        
        return room_areas
    
    def _layout_rooms(self, room_areas: Dict[str, float], plot_width: float, plot_depth: float) -> List[Dict]:
        """Layout rooms within plot boundaries"""
        
        room_polygons = []
        
        # Simple grid-based layout
        current_x = 1.0  # Setback from boundary
        current_y = 1.0
        row_height = 0
        
        for room_name, area in room_areas.items():
            room_type = room_name.split('_')[0] if '_' in room_name else room_name
            
            if room_type not in self.room_types:
                continue
            
            # Calculate room dimensions
            aspect_ratio = self.room_types[room_type]['aspect_ratio'][0]
            width = np.sqrt(area / aspect_ratio)
            height = area / width
            
            # Check if room fits in current row
            if current_x + width > plot_width - 1.0:
                # Move to next row
                current_x = 1.0
                current_y += row_height + 0.5
                row_height = 0
            
            # Create room polygon
            room_polygon = Polygon([
                (current_x, current_y),
                (current_x + width, current_y),
                (current_x + width, current_y + height),
                (current_x, current_y + height)
            ])
            
            room_polygons.append({
                'name': room_name,
                'type': room_type,
                'polygon': room_polygon,
                'area': area
            })
            
            current_x += width + 0.5
            row_height = max(row_height, height)
        
        return room_polygons
    
    def _extrude_building_shell(self, room_polygons: List[Dict], style_preset: str, scale: float) -> trimesh.Trimesh:
        """Create 3D building shell from floorplan"""
        
        # Combine all room polygons
        polygons = [room['polygon'] for room in room_polygons]
        if not polygons:
            # Create default box
            return trimesh.creation.box(extents=[10, 3, 6])
        
        # Union all polygons to create building outline
        building_outline = unary_union(polygons)
        
        # Convert to vertices for extrusion
        if hasattr(building_outline, 'exterior'):
            # Single polygon
            coords = list(building_outline.exterior.coords[:-1])  # Remove duplicate last point
        else:
            # Multiple polygons - use convex hull
            coords = list(building_outline.convex_hull.exterior.coords[:-1])
        
        # Create 3D vertices for walls
        vertices = []
        faces = []
        
        # Ground floor vertices
        for x, y in coords:
            vertices.append([x, 0, y])  # Ground level
        
        # Wall height based on style preset
        wall_height = 3.0 * scale
        preset_config = STYLE_PRESETS.get(style_preset, STYLE_PRESETS["Kerala_contemporary"])
        wall_height *= preset_config.get('scale', 1.0)
        
        # Upper floor vertices
        for x, y in coords:
            vertices.append([x, wall_height, y])
        
        # Create wall faces
        n_vertices = len(coords)
        for i in range(n_vertices):
            next_i = (i + 1) % n_vertices
            
            # Wall quad (two triangles)
            faces.append([i, next_i, next_i + n_vertices])
            faces.append([i, next_i + n_vertices, i + n_vertices])
        
        # Create floor
        if n_vertices >= 3:
            # Simple triangulation for floor
            for i in range(1, n_vertices - 1):
                faces.append([0, i, i + 1])
            
            # Roof (copy of floor, offset up)
            for i in range(1, n_vertices - 1):
                faces.append([n_vertices, n_vertices + i + 1, n_vertices + i])
        
        vertices = np.array(vertices)
        faces = np.array(faces)
        
        mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
        
        # Add simple roof based on style
        roof_mesh = self._create_roof(building_outline, wall_height, style_preset, scale)
        
        if roof_mesh is not None:
            mesh = trimesh.util.concatenate([mesh, roof_mesh])
        
        return mesh
    
    def _create_roof(self, building_outline: Polygon, wall_height: float, style_preset: str, scale: float) -> trimesh.Trimesh:
        """Create roof based on style preset"""
        
        preset_config = STYLE_PRESETS.get(style_preset, STYLE_PRESETS["Kerala_contemporary"])
        roof_slope = preset_config.get('roof_slope', 30.0)
        
        # Get building bounds
        bounds = building_outline.bounds
        width = bounds[2] - bounds[0]
        depth = bounds[3] - bounds[1]
        center_x = (bounds[0] + bounds[2]) / 2
        center_z = (bounds[1] + bounds[3]) / 2
        
        # Simple pitched roof
        roof_height = (depth / 2) * np.tan(np.radians(roof_slope))
        
        # Roof vertices
        roof_vertices = [
            [bounds[0], wall_height, bounds[1]],  # Corner 1
            [bounds[2], wall_height, bounds[1]],  # Corner 2
            [bounds[2], wall_height, bounds[3]],  # Corner 3
            [bounds[0], wall_height, bounds[3]],  # Corner 4
            [center_x, wall_height + roof_height, center_z]  # Peak
        ]
        
        # Roof faces
        roof_faces = [
            [0, 1, 4],  # Front triangle
            [1, 2, 4],  # Right triangle
            [2, 3, 4],  # Back triangle
            [3, 0, 4]   # Left triangle
        ]
        
        return trimesh.Trimesh(vertices=roof_vertices, faces=roof_faces)
    
    async def _save_floorplan(self, room_polygons: List[Dict], model_id: str) -> str:
        """Save floorplan as image"""
        
        floorplan_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}_floorplan.png")
        
        try:
            fig, ax = plt.subplots(1, 1, figsize=(12, 8))
            
            # Plot each room
            colors = plt.cm.Set3(np.linspace(0, 1, len(room_polygons)))
            
            for i, room in enumerate(room_polygons):
                polygon = room['polygon']
                x, y = polygon.exterior.xy
                ax.fill(x, y, alpha=0.7, color=colors[i], label=room['name'])
                
                # Add room label
                centroid = polygon.centroid
                ax.text(centroid.x, centroid.y, room['name'], 
                       ha='center', va='center', fontsize=8)
            
            ax.set_aspect('equal')
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            ax.set_title(f"Floorplan - {model_id}")
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig(floorplan_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Floorplan saved to {floorplan_path}")
            
        except Exception as e:
            logger.error(f"Failed to save floorplan: {e}")
            # Create placeholder file
            with open(floorplan_path, 'w') as f:
                f.write("Floorplan generation failed")
        
        return floorplan_path
    
    async def _save_building_mesh(self, mesh: trimesh.Trimesh, model_id: str) -> str:
        """Save building mesh as glTF"""
        
        model_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}_parametric.gltf")
        
        try:
            mesh.export(model_path)
            
            # Also save as OBJ
            obj_path = os.path.join(GENERATED_MODELS_PATH, f"{model_id}_parametric.obj")
            mesh.export(obj_path)
            
            logger.info(f"Parametric model saved to {model_path}")
            
        except Exception as e:
            logger.error(f"Failed to save parametric model: {e}")
            raise
        
        return model_path
