# 3D Character Generator

A Flask-based web application that generates 3D character models from text descriptions using AI. The app uses DALL-E 3 for image generation and Replicate's Trellis model for 3D model creation.

## Features

- **AI-Powered Image Generation**: Create character images from text descriptions using OpenAI's DALL-E 3
- **3D Model Generation**: Convert 2D character images into 3D models (.glb format)
- **Image Hosting**: Automatic upload to ImgBB for reliable image hosting
- **Interactive 3D Viewer**: View generated 3D models directly in the browser
- **RESTful API**: Easy-to-use API endpoints for integration

## Tech Stack

- **Backend**: Flask (Python)
- **AI Models**: 
  - OpenAI DALL-E 3 (Image Generation)
  - Replicate Trellis (3D Model Generation)
- **Image Hosting**: ImgBB API
- **Frontend**: HTML/JavaScript with 3D model viewer

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd <project-directory>
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the root directory and add your API keys:
```env
OPENAI_API_KEY=your_openai_api_key
REPLICATE_API_TOKEN=your_replicate_token
IMGBB_API_KEY=your_imgbb_api_key
```

4. Run the application:
```bash
python app.py
```

The server will start on `http://localhost:5006`

## API Endpoints

### Generate Character Image
```http
POST /generate/image
Content-Type: application/json

{
  "name": "Character Name",
  "description": "Character description",
  "color": "Primary color"
}
```

**Response:**
```json
{
  "image_url": "https://imgbb.com/...",
  "local_url": "http://localhost:5006/static/images/..."
}
```

### Generate 3D Model
```http
POST /generate/model
Content-Type: application/json

{
  "image_url": "https://imgbb.com/..."
}
```

**Response:**
```json
{
  "model_url": "http://localhost:5006/static/models/...",
  "viewer_url": "http://localhost:5006/view/...",
  "color_video": "...",
  "gaussian_ply": "..."
}
```

### View 3D Model
```http
GET /view/<model_file>
```

Opens an interactive 3D model viewer in the browser.

## Project Structure

```
.
├── app.py                      # Main Flask application
├── character_generator.py      # Character generation logic
├── character_demo.py          # CLI demo script
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (not in git)
├── .gitignore                # Git ignore rules
├── static/
│   ├── images/               # Generated character images
│   └── models/               # Generated 3D models (.glb)
└── templates/
    └── model_viewer.html     # 3D model viewer template
```

## Usage

### Using the API

1. First, generate a character image:
```python
import requests

response = requests.post('http://localhost:5006/generate/image', json={
    "name": "Dragon Knight",
    "description": "A brave warrior with dragon armor",
    "color": "red"
})
image_data = response.json()
```

2. Then, generate the 3D model:
```python
response = requests.post('http://localhost:5006/generate/model', json={
    "image_url": image_data['image_url']
})
model_data = response.json()
print(f"View your model at: {model_data['viewer_url']}")
```

### Using the CLI Demo

Run the interactive demo:
```bash
python character_demo.py
```

Follow the prompts to create your character.

## Configuration

- **Port**: Default is 5006, can be changed in `app.py`
- **CORS**: Enabled for all routes
- **Upload Folder**: `static/` directory
- **Model Settings**: Configurable in `character_generator.py`

## Notes

- Image generation takes ~10-30 seconds
- 3D model generation can take 2-5 minutes
- The app includes retry logic for handling timeouts
- Generated files are stored locally in the `static/` folder

## Requirements

- Python 3.8+
- Valid API keys for:
  - OpenAI (DALL-E 3)
  - Replicate
  - ImgBB

## Security

- Never commit your `.env` file
- Keep your API keys secure
- The `.gitignore` file is configured to exclude sensitive files

---

**Developed by Shoaib Shoukat**  
*Full Stack Software Engineer*
