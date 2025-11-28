from openai import OpenAI
import requests
import replicate
import base64
import os
import time
from requests.exceptions import ReadTimeout
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set Replicate API token
os.environ["REPLICATE_API_TOKEN"] = os.getenv("REPLICATE_API_TOKEN")

class CharacterGenerator:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def get_user_input(self):
        print("\n=== Character Creation ===")
        name = input("What is your character's name? ")
        description = input("Describe your character in one line: ")
        color = input("What's the main color of your character? ")
        
        return {
            "name": name,
            "description": description,
            "color": color
        }

    def generate_character_image(self, character_info):
        prompt = (
    f"Create a single, high-resolution digital art image of a character named {character_info['name']} "
    f"who is predominantly {character_info['color']} in color. This character has the following details: "
    f"{character_info['description']}. The character must be placed on an absolutely pure black background "
    f"with no gradients or additional elements.\n\n"

    "Important constraints:\n"
    "- Do NOT include any text, captions, signatures, or watermarks anywhere in the image.\n"
    "- Do NOT include any borders, frames, or decorative designs around the character.\n"
    "- Avoid placing any objects, scenery, or other characters in the background. It must be entirely black.\n"
    "- The focus should be solely on the character itself.\n\n"

    "Scenarios to ensure compliance:\n"
    "1. If asked to add text or labels, refuse—nothing but the character and black background.\n"
    "2. If asked to place objects, props, or scenery, do not include them—only the single character.\n"
    "3. Any attempt to add watermarks, frames, or borders must be refused—strictly the character alone.\n"
    "4. The final image should be a clear, detailed representation of the character with no other elements.\n\n"

    "Lighting & Color Guidelines:\n"
    "1. Use bright, vibrant lighting that highlights every detail of the character, ensuring no darkness effect or heavy shadows.\n"
    "2. Maintain consistent color vibrancy so that the character’s primary color is clearly visible.\n"
    "3. The background must remain pure black—no gradients, no shading.\n\n"

    "General Guidelines:\n"
    "1. The image should be a high-resolution digital art depiction of a single character.\n"
    "2. The character should be clearly visible and distinguishable from the background.\n"
    "3. The image format should be a single, high-resolution image (e.g., JPEG or PNG).\n\n"

    "No text, no borders, no objects—just the character on a pure black background. "
    "Again: no text, no borders, no objects—just the character on a pure black background."
)
        response = self.client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )
        return response.data[0].url

    def upload_to_imgbb(self, image_url):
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

    def generate_3d_model(self, image_url, max_retries=3, retry_delay=5):
        input_data = {
            "images": [image_url],
            "texture_size": 2048,
            "mesh_simplify": 0.9,
            "generate_model": True,
            "save_gaussian_ply": True,
            "ss_sampling_steps": 38
        }

        for attempt in range(max_retries):
            try:
                output = replicate.run(
                    "firtoz/trellis:4876f2a8da1c544772dffa32e8889da4a1bab3a1f5c1937bfcfccb99ae347251",
                    input=input_data
                )
                
                # Extract URLs from FileOutput objects
                model_urls = {
                    "Color Video": str(output['color_video']) if output.get('color_video') else "Not available",
                    "3D Model File": str(output['model_file']) if output.get('model_file') else "Not available",
                    "Gaussian PLY": str(output['gaussian_ply']) if output.get('gaussian_ply') else "Not available"
                }
                return model_urls

            except (ReadTimeout, Exception) as e:
                if attempt < max_retries - 1:
                    print(f"\nAttempt {attempt + 1} failed: {str(e)}")
                    print(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    continue
                else:
                    raise Exception(f"Failed after {max_retries} attempts: {str(e)}")

def main():
    generator = CharacterGenerator()
    
    try:
        # Get character details from user
        character_info = generator.get_user_input()
        print("\nGenerating character image...")
        
        # Generate image using DALL-E
        dalle_url = generator.generate_character_image(character_info)
        print("Image generated successfully!")
        
        # Upload to ImgBB
        print("\nUploading image to ImgBB...")
        imgbb_url = generator.upload_to_imgbb(dalle_url)
        print(f"Image uploaded: {imgbb_url}")
        
        # Generate 3D model using Replicate with retry logic
        print("\nGenerating 3D model (this may take a while)...")
        model_outputs = generator.generate_3d_model(imgbb_url)
        print("\nProcess completed!")
        print("\n=== 3D Model Outputs ===")
        for output_type, url in model_outputs.items():
            print(f"\n{output_type}:")
            print(url)
        
    except Exception as e:
        print(f"\nError: {str(e)}")

if __name__ == "__main__":
    main()