import os
import base64
import requests
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv

# Load environment variables from .env file in the same directory as app.py
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

app = Flask(__name__, static_folder=None)

# Resolve directories
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BACKEND_DIR, '..', 'frontend')

# --- Static File Serving ---

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(FRONTEND_DIR, path)


# --- Mock Styling Data (kept hardcoded as per plan) ---

MOCK_STYLING = [
    {
        "suggestions": [
            "Consider elevating the shoulder line with structured padding for a more commanding silhouette.",
            "Adding subtle bioluminescent thread in the seams could perfectly match the cyberpunk inspiration.",
            "Swapping the silk for a high-tech smart fabric could improve functionality for evening wear."
        ],
        "colors": ["#020617", "#10b981", "#fbbf24", "#e11d48"],
        "trend": "Structured asymmetry is currently dominating the Paris runways, combining delicate fabrics with rigid geometric forms."
    },
    {
        "suggestions": [
            "Incorporate waterproof zippers to enhance the tech-wear aesthetic while adding functionality.",
            "Using matte black reflective material will make the neon blue accents pop significantly at night.",
            "Add modular utility pockets to align with current urban streetwear trends."
        ],
        "colors": ["#000000", "#1e1e24", "#00f0ff", "#3b82f6"],
        "trend": "Utilitarian tech-wear is evolving beyond purely functional pieces into high-fashion avant-garde statements."
    },
    {
        "suggestions": [
            "The crimson fabric would look stunning paired with intricate zardozi embroidery in bright gold.",
            "Consider a high slit to modernize the traditional silhouette and allow for comfortable movement.",
            "A dramatic sweeping cape instead of a traditional dupatta would elevate the fusion aspect."
        ],
        "colors": ["#7f1d1d", "#dc2626", "#fcd34d", "#b45309"],
        "trend": "Bridal and evening fusion wear is seeing a huge shift towards bold monochromatic reds accented purely by metallic textures."
    }
]


def get_string_hash(s: str) -> int:
    """Simple hash to deterministically select mock styling data."""
    h = 0
    for ch in s:
        h = (ord(ch) + ((h << 5) - h)) & 0xFFFFFFFF
    return h


# --- API Endpoint ---

@app.route('/api/generate', methods=['POST'])
def generate():
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key:
        return jsonify({'error': 'OPENROUTER_API_KEY not configured.'}), 500

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Invalid request body.'}), 400

    description = data.get('description', '')
    occasion = data.get('function', '')
    inspiration = data.get('inspo', '')

    if not all([description, occasion, inspiration]):
        return jsonify({'error': 'Missing required fields: description, function, inspo.'}), 400

    # Build a high-quality prompt for the diffusion model
    prompt = (
        f"A stunning, high-fashion editorial photograph of {description}. "
        f"Occasion: {occasion}. "
        f"Style and mood: {inspiration}. "
        "Ultra-realistic, 4K, professional fashion photography, dramatic lighting, "
        "on a clean studio background, full-body shot."
    )

    # Call OpenRouter image generation API via chat completions endpoint
    try:
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "SUTRA-AI Fashion Generator"
            },
            json={
                "model": "bytedance-seed/seedream-4.5",
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            },
            timeout=120  # Image generation can take a while
        )
        response.raise_for_status()
        result = response.json()

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Image generation timed out. Please try again.'}), 504
    except requests.exceptions.RequestException as e:
        error_detail = str(e)
        try:
            error_detail = e.response.json()
        except Exception:
            pass
        return jsonify({'error': 'OpenRouter API request failed.', 'detail': str(error_detail)}), 502

    # Extract the image data URI from the response
    # OpenRouter returns: choices[0].message.images[0].image_url.url
    try:
        images = result['choices'][0]['message']['images']
        image_data_uri = images[0]['image_url']['url']
    except (KeyError, IndexError, TypeError):
        return jsonify({'error': 'Unexpected API response format.', 'detail': result}), 502

    # Select deterministic mock styling data based on the combined prompt
    combined = description + occasion + inspiration
    styling_index = get_string_hash(combined) % len(MOCK_STYLING)
    styling = MOCK_STYLING[styling_index]

    return jsonify({
        'image': image_data_uri,
        'suggestions': styling['suggestions'],
        'colors': styling['colors'],
        'trend': styling['trend']
    })


if __name__ == '__main__':
    print("Starting SUTRA-AI backend server...")
    print(f"Serving frontend from: {os.path.abspath(FRONTEND_DIR)}")
    print("Open http://localhost:5000 in your browser.")
    # Use Waitress for a more reliable dev server on Windows
    try:
        from waitress import serve
        serve(app, host='0.0.0.0', port=5000)
    except ImportError:
        app.run(host='0.0.0.0', port=5000, debug=True)
