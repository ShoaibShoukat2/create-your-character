from flask import Flask, request, jsonify, render_template, url_for
from character_generator import CharacterGenerator
import os
import uuid
import requests
from werkzeug.utils import secure_filename
import base64
import urllib.parse
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
#app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')

generator = CharacterGenerator()

def download_file(url, folder, extension):
    response = requests.get(url)
    if response.status_code == 200:
        filename = f"{uuid.uuid4()}.{extension}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], folder, filename)
        with open(filepath, 'wb') as f:
            f.write(response.content)
        return filename
    return None

def upload_to_imgbb(image_url):
    # Download image from URL
    response = requests.get(image_url)
    if response.status_code != 200:
        raise Exception("Failed to download image")
    
    # Convert to base64
    base64_image = base64.b64encode(response.content).decode('utf-8')
    
    # ImgBB API key from environment variable
    imgbb_key = os.getenv("IMGBB_API_KEY")
    
    # Upload to ImgBB
    url = 'https://api.imgbb.com/1/upload'
    payload = {
        'key': imgbb_key,
        'image': base64_image,
    }
    
    response = requests.post(url, data=payload)
    result = response.json()
    
    if response.status_code == 200 and result['success']:
        return result['data']['url']
    else:
        raise Exception("Failed to upload image to ImgBB")

@app.route('/generate/image', methods=['POST'])
def generate_image():
    try:
        data = request.json
        character_info = {
            'name': data.get('name'),
            'description': data.get('description'),
            'color': data.get('color')
        }
        
        # Generate image using DALL-E
        dalle_url = generator.generate_character_image(character_info)
        
        # Upload to ImgBB first
        imgbb_url = upload_to_imgbb(dalle_url)
        
        # Still save locally for viewing
        image_filename = download_file(dalle_url, 'images', 'png')
        if not image_filename:
            return jsonify({'error': 'Failed to download image'}), 500
        
        local_url = url_for('static', filename=f'images/{image_filename}', _external=True)
        return jsonify({
            'image_url': imgbb_url,
            'local_url': local_url
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate/model', methods=['POST'])
def generate_model():
    try:
        data = request.json
        image_url = data.get('image_url')
        
        # Fix potential URL formatting issues
        image_url = urllib.parse.unquote(image_url)
        
        # Set timeout for requests
        model_outputs = generator.generate_3d_model(
            image_url,
            max_retries=5,  # Increase retries
            retry_delay=10  # Increase delay between retries
        )
        
        # Download model files with timeout
        model_file = download_file(model_outputs['3D Model File'], 'models', 'glb')
        if not model_file:
            return jsonify({'error': 'Failed to download model'}), 500
        
        model_url = url_for('static', filename=f'models/{model_file}', _external=True)
        viewer_url = url_for('view_model', model_file=model_file, _external=True)
        
        return jsonify({
            'model_url': model_url,
            'viewer_url': viewer_url,
            'color_video': model_outputs['Color Video'],
            'gaussian_ply': model_outputs['Gaussian PLY']
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/view/<model_file>')
def view_model(model_file):
    return render_template('model_viewer.html', model_file=model_file)

if __name__ == '__main__':
    app.run(host='0.0.0.0',debug=True, port=5006)
