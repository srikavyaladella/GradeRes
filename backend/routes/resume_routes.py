from flask import Blueprint, request, jsonify, current_app
import os
from utils.text_extractor import extract_text_from_pdf, extract_text_from_docx
from utils.resume_parser import analyze_resume

# Define Blueprint
resume_bp = Blueprint('resume', __name__)

def allowed_file(filename):
    """Check if uploaded file has an allowed extension"""
    allowed_ext = current_app.config['ALLOWED_EXTENSIONS']
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_ext


@resume_bp.route('/upload', methods=['POST'])
def upload_resume():
    """Handle resume file upload and analysis"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part in request'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = file.filename
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)

        # Extract text depending on file type
        ext = filename.rsplit('.', 1)[1].lower()
        if ext == 'pdf':
            text = extract_text_from_pdf(upload_path)
        elif ext == 'docx':
            text = extract_text_from_docx(upload_path)
        else:
            with open(upload_path, 'r', encoding='utf-8') as f:
                text = f.read()

        # Analyze resume text (NLP)
        analysis_result = analyze_resume(text)

        # Return analysis directly (not nested)
        return jsonify(analysis_result), 200

    return jsonify({'error': 'Invalid file type'}), 400


@resume_bp.route('/', methods=['GET'])
def home():
    """Simple test route"""
    return jsonify({'message': 'Resume Analyzer Backend Running ✅'})
