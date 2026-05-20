import os
import json
from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import tempfile
from dotenv import load_dotenv

load_dotenv()

from modules.pdf_extractor import extract_text_from_pdf
from modules.mcq_generator import generate_mcqs
from modules.validator import validate_mcqs
from modules.exporter import export_to_pdf, export_to_word

app = Flask(__name__)
CORS(app)

app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()
app.config['ALLOWED_EXTENSIONS'] = {'pdf'}
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'mcq-system-secret-key')


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    try:
        difficulty = request.form.get('difficulty', 'medium')
        num_questions = int(request.form.get('num_questions', 5))
        text_input = request.form.get('text', '').strip()

        extracted_text = ''

        if 'file' in request.files and request.files['file'].filename != '':
            file = request.files['file']
            if not allowed_file(file.filename):
                return jsonify({"error": "Only PDF files are allowed."}), 400

            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            extracted_text = extract_text_from_pdf(filepath)
            os.remove(filepath)

        elif text_input:
            extracted_text = text_input
        else:
            return jsonify({"error": "Please provide text or upload a PDF file."}), 400

        if len(extracted_text.split()) < 50:
            return jsonify({"error": "Text is too short. Please provide at least 50 words."}), 400

        raw_mcqs = generate_mcqs(
            text=extracted_text,
            difficulty=difficulty,
            num_questions=num_questions
        )

        validated_mcqs = validate_mcqs(raw_mcqs)

        return jsonify({
            "success": True,
            "mcqs": validated_mcqs,
            "count": len(validated_mcqs),
            "difficulty": difficulty
        }), 200

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 422
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/export/pdf', methods=['POST'])
def export_pdf():
    try:
        data = request.get_json(force=True, silent=False)
        if data is None:
            return jsonify({"error": "Invalid JSON in request body"}), 400

        mcqs = data.get('mcqs', [])
        title = data.get('title', 'MCQ Assessment')

        if not mcqs:
            return jsonify({"error": "No MCQs to export."}), 400

        pdf_path = export_to_pdf(mcqs, title)
        return send_file(pdf_path, as_attachment=True,
                         download_name='mcqs.pdf',
                         mimetype='application/pdf')
    except json.JSONDecodeError as je:
        return jsonify({"error": str(je)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/export/word', methods=['POST'])
def export_word():
    try:
        data = request.get_json(force=True, silent=False)
        if data is None:
            return jsonify({"error": "Invalid JSON in request body"}), 400

        mcqs = data.get('mcqs', [])
        title = data.get('title', 'MCQ Assessment')

        if not mcqs:
            return jsonify({"error": "No MCQs to export."}), 400

        word_path = export_to_word(mcqs, title)
        return send_file(word_path, as_attachment=True,
                         download_name='mcqs.docx',
                         mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    except json.JSONDecodeError as je:
        return jsonify({"error": str(je)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("  Intelligent MCQ Generation System")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 60)

    from waitress import serve
    serve(app, host='0.0.0.0', port=5000)
