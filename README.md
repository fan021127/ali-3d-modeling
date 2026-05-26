# Ali 3D Modeling

Ali 3D modeling project using Alibaba Cloud 3D model API.

## Project Introduction

This project uses Alibaba Cloud's 3D model API to automatically generate 3D models from text descriptions.

## Features

- Text to 3D model generation
- 3D model preview and interaction
- Support for multiple 3D format export
- Web interface operation

## Tech Stack

### Backend
- Python
- FastAPI
- Alibaba Cloud 3D Model API

### Frontend
- HTML5
- CSS3
- JavaScript
- Three.js (3D rendering)

## Installation

### Requirements
- Python 3.8+
- pip

### Installation Steps

1. Clone repository
```bash
git clone https://github.com/yourusername/ali-3d-modeling.git
cd ali-3d-modeling
```

2. Create virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. Install dependencies
```bash
cd backend
pip install -r requirements.txt
```

4. Configure environment variables
```bash
# Copy environment template
cp .env.example .env
# Edit .env file and fill in your Alibaba Cloud API key
```

5. Run application
```bash
python main.py
```

## Usage

1. Start backend service
2. Open frontend page in browser
3. Enter 3D model description
4. Click generate button
5. Wait for model generation to complete
6. Preview and download 3D model

## Project Structure

```
ali-3d-modeling/
├── backend/           # Backend code
│   ├── main.py       # Main program entry
│   ├── ai_mesh_generator.py  # AI mesh generator
│   ├── design_analyzer.py    # Design analyzer
│   ├── model_generator.py    # Model generator
│   └── requirements.txt      # Python dependencies
├── frontend/          # Frontend code
│   ├── index.html    # Main page
│   ├── script.js     # JavaScript logic
│   ├── style.css     # Stylesheet
│   └── three-viewer.js  # Three.js 3D viewer
├── .gitignore         # Git ignore file
└── README.md          # Project documentation
```

## Configuration

### Alibaba Cloud API Configuration

1. Login to Alibaba Cloud console
2. Enable 3D model service
3. Get API key
4. Configure in `.env` file:
```
ALI_API_KEY=your_api_key
ALI_API_SECRET=your_api_secret
```

## Development Guide

### Adding new features
1. Create feature branch
2. Write code
3. Commit changes
4. Create Pull Request

### Code standards
- Follow PEP 8 Python code standards
- Use meaningful variable and function names
- Add necessary comments
- Write unit tests

## FAQ

### Q: What to do if model generation fails?
A: Check if API key is correct and network connection is normal.

### Q: How to improve generation quality?
A: Try to provide more detailed text descriptions, including shape, material, color and other information.

### Q: What 3D formats are supported?
A: Currently supports common formats like OBJ, GLTF, FBX etc.

## License

MIT License

## Contact

If you have any questions or suggestions, please submit an Issue or contact the developer.

## Changelog

### v1.0.0 (2026-05-26)
- Initial version release
- Basic 3D model generation function
- Web interface preview