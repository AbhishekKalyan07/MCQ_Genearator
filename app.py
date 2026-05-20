"""
Intelligent MCQ Generation System for Higher Education
Author: MCA Final Year Project
Description: Flask backend that integrates with Gemini to generate MCQs
             from user-provided text or uploaded PDF documents.
"""

import os
import json
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our custom modules
from modules.pdf_extractor import extract_text_from_pdf
from modules.mcq_generator import generate_mcqs
from modules.validator import validate_mcqs
from modules.exporter import export_to_pdf, export_to_word

# ─── App Configuration ───────────────────────────────────────────────────────
app = Flask(__name__)
CORS(app)  # Allow cross-origin requests

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max upload
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()
app.config['ALLOWED_EXTENSIONS'] = {'pdf'}
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'mcq-system-secret-key')

# ─── Helper Functions ───────────────────────────────────────────────────────

def allowed_file(filename):
    """Check if uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


# ─── Routes ───────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    """
    Main endpoint: receives text or PDF, returns generated MCQs.
    
    Expects:
        - text (form field): raw text input
        - file (form field): PDF upload
        - difficulty (form field): easy | medium | hard
        - num_questions (form field): number of MCQs to generate (default 5)
        - api_key (form field): Gemini API key
    
    Returns:
        JSON with list of MCQ objects
    """
    try:
        # 1. Get form parameters
        difficulty    = request.form.get('difficulty', 'medium')
        num_questions = int(request.form.get('num_questions', 5))
        text_input    = request.form.get('text', '').strip()

        # 2. Determine text source: uploaded PDF or raw text
        extracted_text = ''

        if 'file' in request.files and request.files['file'].filename != '':
            # ── PDF Upload Path ──────────────────────────────────────────────
            file = request.files['file']
            if not allowed_file(file.filename):
                return jsonify({'error': 'Only PDF files are allowed.'}), 400

            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            extracted_text = extract_text_from_pdf(filepath)
            os.remove(filepath)  # Clean up after extraction

        elif text_input:
            # ── Raw Text Path ────────────────────────────────────────────────
            extracted_text = text_input
        else:
            return jsonify({'error': 'Please provide text or upload a PDF file.'}), 400

        # 3. Validate we have enough content
        if len(extracted_text.split()) < 50:
            return jsonify({'error': 'Text is too short. Please provide at least 50 words.'}), 400

        # 4. Generate MCQs using the LLM module
        raw_mcqs = generate_mcqs(
            text=extracted_text,
            difficulty=difficulty,
            num_questions=num_questions
        )

        # 5. Validate & clean the generated MCQs
        validated_mcqs = validate_mcqs(raw_mcqs)

        return jsonify({
            'success': True,
            'mcqs': validated_mcqs,
            'count': len(validated_mcqs),
            'difficulty': difficulty
        })

    except ValueError as ve:
        return jsonify({'error': f'Validation error: {str(ve)}'}), 422
    except Exception as e:
        return jsonify({'error': f'Generation failed: {str(e)}'}), 500


@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    """Export MCQs as a downloadable PDF."""
    try:
        data = request.get_json(force=True, silent=False)
        if data is None:
            return jsonify({'error': 'Invalid JSON in request body'}), 400
        
        mcqs = data.get('mcqs', [])
        title = data.get('title', 'MCQ Assessment')

        if not mcqs:
            return jsonify({'error': 'No MCQs to export.'}), 400

        pdf_path = export_to_pdf(mcqs, title)
        return send_file(pdf_path, as_attachment=True,
                         download_name='mcqs.pdf',
                         mimetype='application/pdf')
    except json.JSONDecodeError as je:
        return jsonify({'error': f'JSON decode error: {str(je)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/export/word', methods=['POST'])
def export_word():
    """Export MCQs as a downloadable Word document."""
    try:
        data = request.get_json(force=True, silent=False)
        if data is None:
            return jsonify({'error': 'Invalid JSON in request body'}), 400
        
        mcqs = data.get('mcqs', [])
        title = data.get('title', 'MCQ Assessment')

        if not mcqs:
            return jsonify({'error': 'No MCQs to export.'}), 400

        word_path = export_to_word(mcqs, title)
        return send_file(word_path, as_attachment=True,
                         download_name='mcqs.docx',
                         mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    except json.JSONDecodeError as je:
        return jsonify({'error': f'JSON decode error: {str(je)}'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─── Entry Point ─────────────────────────────────────────────────────────

if __name__ == '__main__':
    print("=" * 60)
    print("  Intelligent MCQ Generation System")
    print("  Running at: http://127.0.0.1:5000 (Production WSGI Server)")
    print("=" * 60)
    
    # Use Waitress as the production WSGI server instead of Flask's built-in dev server
    from waitress import serve
    serve(app, host='0.0.0.0', port=5000)
