# Getting Started with Text-to-3D Architecture Design App

## Quick Start Guide

### Prerequisites
- Python 3.10 or later
- Node.js 18 or later
- npm or yarn
- Git (optional)

### Option 1: Development Setup (Recommended for Development)

1. **Clone or download the project:**
   ```bash
   git clone <repository-url>
   cd text-to-3d-architecture
   ```

2. **Set up Python environment:**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database:**
   ```bash
   python db/init_db.py
   ```

5. **Set up frontend:**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

6. **Start the development servers:**
   
   **Terminal 1 (Backend):**
   ```bash
   # Make sure virtual environment is activated
   uvicorn backend.app:app --reload
   ```
   
   **Terminal 2 (Frontend):**
   ```bash
   cd frontend
   npm run dev
   ```

7. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Option 2: Docker Setup (Recommended for Production)

1. **Make sure Docker is installed**

2. **Build and run with Docker:**
   ```bash
   docker build -t arch3d .
   docker run --gpus all -p 8000:8000 -p 3000:3000 arch3d
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000

### Option 3: Using the Deploy Script (Linux/macOS)

1. **Make the deploy script executable:**
   ```bash
   chmod +x scripts/deploy.sh
   ```

2. **Run setup:**
   ```bash
   ./scripts/deploy.sh setup
   ```

3. **Start development servers:**
   ```bash
   ./scripts/deploy.sh start
   ```

## Basic Usage

### 1. Single Model Generation
- Enter a text prompt like "Two-storey Kerala house with traditional roof"
- Select a style preset (Kerala_traditional, Kerala_contemporary, or Contemporary_modern)
- Adjust parameters (scale, roof slope, eave depth)
- Click "Generate Model"
- View the 3D model in the browser
- Download as glTF or OBJ

### 2. Variant Generation
- Switch to "Variants" tab
- Enter a base prompt
- Click "Generate 3 Variants"
- View all three variations side by side
- Each variant has different architectural emphasis

### 3. Parametric Generation
- Switch to "Parametric" tab
- Enter a program description like "4 bedrooms, 240 sqm, 2-car parking"
- Click "Generate from Program"
- View both the generated floorplan and 3D building shell

## Example Prompts

### Traditional Kerala Style
- "Traditional Kerala house with wooden pillars and sloped tile roof"
- "Two-storey heritage home with inner courtyard and carved details"
- "Kerala mansion with large verandah and laterite stone walls"

### Contemporary Kerala Style
- "Modern Kerala house with clean lines and large windows"
- "Contemporary home with mixed roof forms and minimal details"
- "Kerala villa with glass facades and traditional roof elements"

### Parametric Programs
- "4 bedrooms, 240 sqm, 2-car parking, facing east"
- "3 bedrooms, open kitchen-living, covered parking, plot 15m x 20m"
- "5 bedrooms, 300 sqm, 3-car garage, swimming pool, south-facing"

## Troubleshooting

### Backend Issues
- **Port 8000 already in use:** Stop other services or change port in config
- **CUDA errors:** Set `DEVICE=cpu` in environment variables
- **Import errors:** Make sure virtual environment is activated and dependencies installed

### Frontend Issues
- **Port 3000 already in use:** Stop other Next.js apps or change port
- **3D models not loading:** Check browser console for CORS or network errors
- **Styling issues:** Make sure Tailwind CSS is properly configured

### Generation Issues
- **Models not generating:** Check backend logs for Point-E model loading issues
- **Slow generation:** Normal for CPU mode, consider GPU acceleration
- **Memory errors:** Reduce batch size or use smaller models

## Advanced Configuration

### Environment Variables
Create a `.env` file in the root directory:
```env
BACKEND_PORT=8000
FRONTEND_PORT=3000
DEVICE=cuda  # or cpu
POINT_E_MODEL=openai/point-e
MAX_VERTICES=100000
BLENDER_PATH=/usr/bin/blender
```

### GPU Acceleration
- Install CUDA 12.1 or later
- Install PyTorch with CUDA support:
  ```bash
  pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
  ```

### Custom Style Presets
Edit `backend/config.py` to add new style presets:
```python
STYLE_PRESETS['My_Custom_Style'] = {
    'keywords': 'custom architecture style description',
    'scale': 1.0,
    'roof_slope': 25.0,
    'eave_depth': 1.0,
    'modifiers': ['variant 1', 'variant 2', 'variant 3']
}
```

## Development Workflow

### Backend Development
1. Make changes to Python files in `backend/`
2. Server auto-reloads with `--reload` flag
3. Test API endpoints at http://localhost:8000/docs
4. Check logs for errors

### Frontend Development
1. Make changes to React files in `frontend/`
2. Hot reloading enabled by default
3. Check browser console for errors
4. Test 3D viewer functionality

### Adding New Features
1. Update API models in `backend/models.py`
2. Add endpoints in `backend/app.py`
3. Update frontend API client in `frontend/lib/api.js`
4. Add UI components in `frontend/components/`

## Performance Optimization

### For GPU Systems
- Use CUDA if available
- Increase batch size for better GPU utilization
- Enable mixed precision training

### For CPU Systems
- Reduce model complexity
- Use geometric fallbacks
- Implement progressive loading

### For Large Models
- Implement mesh decimation
- Use compression for model files
- Add loading progress indicators

## Support and Contributing

For issues and feature requests, check the project repository or create an issue.

### Development Tips
- Use the browser dev tools to debug 3D rendering issues
- Check network tab for API request/response debugging
- Monitor backend logs for generation progress
- Test with different prompts and style presets

This app is designed to be modular and extensible. Feel free to customize the style presets, add new generation methods, or enhance the 3D viewer with additional features.
