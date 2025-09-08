# Text-to-3D Architecture Design App

A production-ready text-to-3D architecture design application that generates 3D house models from English prompts with Kerala architectural style presets.

## Features

- **Text-to-3D Generation**: Generate 3D house models from natural language prompts
- **Kerala Architecture Presets**: Traditional, Contemporary, and Modern style presets
- **Parametric Floorplan Generation**: Create floorplans from program descriptions
- **3D Mesh Postprocessing**: Blender-based mesh optimization and UV mapping
- **Interactive 3D Viewer**: Browser-based Three.js viewer with controls
- **Model Export**: Export models as glTF/OBJ files
- **Preset Management**: Save and load custom style presets

## Tech Stack

- **Backend**: Python 3.10, FastAPI, PyTorch, Point-E, Open3D, Trimesh, Blender
- **Frontend**: Next.js 14, Three.js, React Three Fiber, Tailwind CSS
- **Database**: SQLite
- **Models**: OpenAI Point-E (Apache 2.0 license)

## Quick Start

### Development Mode

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start backend
uvicorn backend.app:app --reload &

# Install frontend dependencies and start
cd frontend
npm install
npm run dev
```

### Docker Deployment

```bash
# Build container
docker build -t arch3d .

# Run with GPU support
docker run --gpus all -p 8000:8000 -p 3000:3000 arch3d

# Run CPU-only
docker run -p 8000:8000 -p 3000:3000 arch3d
```

## API Usage

### Generate 3D Model

```bash
curl -X POST "http://localhost:8000/generate" \
-H "Content-Type: application/json" \
-d '{
  "prompt": "Two-storey Kerala house with pitched roof",
  "style_preset": "Kerala_traditional"
}'
```

### Generate Variants

```bash
curl -X POST "http://localhost:8000/variants" \
-H "Content-Type: application/json" \
-d '{
  "base_prompt": "Contemporary Kerala house",
  "style_preset": "Kerala_contemporary",
  "count": 3
}'
```

### Parametric Generation

```bash
curl -X POST "http://localhost:8000/parametric" \
-H "Content-Type: application/json" \
-d '{
  "program": "4 bedrooms, 240 sqm, 2-car parking",
  "style_preset": "Contemporary_modern"
}'
```

## Environment Setup

Copy `.env.example` to `.env` and configure:

```env
BACKEND_PORT=8000
FRONTEND_PORT=3000
DATABASE_PATH=./db/presets.db
DEVICE=cuda  # or cpu
POINT_E_MODEL=openai/point-e
BATCH_SIZE=1
MAX_VERTICES=100000
BLENDER_PATH=/usr/bin/blender
```

## Style Presets

- **Kerala_traditional**: Traditional Kerala architecture with pitched clay tile roofs, wooden columns, courtyards
- **Kerala_contemporary**: Contemporary Kerala style with clean lines, large windows, mixed roof forms
- **Contemporary_modern**: Modern minimalist architecture with glass facades and geometric forms

## Performance

- Generation time: <10 minutes per model
- Model complexity: <100k vertices for browser compatibility
- GPU acceleration: NVIDIA T4/A10 recommended, CPU fallback available

## Development Sprint Progress

- [x] Project structure and dependencies
- [ ] Backend Point-E pipeline (Days 1-2)
- [ ] Blender postprocessing (Days 3-4)
- [ ] Parametric floorplan generator (Days 5-6)
- [ ] Frontend UI + Three.js viewer (Days 7-8)
- [ ] Database integration + variants (Days 9-10)
- [ ] Docker deployment + optimization (Days 11-12)
- [ ] Testing + production polish (Days 13-14)

## License

Apache 2.0 - Commercial use allowed (Point-E model license compatible)

## Contributing

1. Fork the repository
2. Create your feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request
