"""
app.py — Flask REST API

Endpoints:
  GET  /health         → status check
  POST /extract-text   → parse PDF or DOCX, return plain text
  POST /analyze        → full resume vs JD analysis
"""

from flask import Flask, request, jsonify, send_from_directory
from src.scorer import analyze
import traceback
import io

app = Flask(__name__, static_folder='frontend')


# ── File parsing helpers ──────────────────────────────────────────────────────

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract plain text from a PDF using pypdf."""
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(file_bytes))
    return "\n".join(
        page.extract_text() or "" for page in reader.pages
    ).strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract plain text from a DOCX using python-docx."""
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    return "\n".join(
        p.text for p in doc.paragraphs if p.text.strip()
    ).strip()


# ── Routes ────────────────────────────────────────────────────────────────────


@app.route("/")
def index():
    return send_from_directory('frontend', 'index.html')


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "online", "service": "Resume-JD Match Scorer"})


@app.route("/extract-text", methods=["POST"])
def extract_text_route():
    """
    POST /extract-text  (multipart/form-data)
    Field : file  — a .pdf or .docx resume file
    Returns: { "text": "...", "char_count": int }
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file received. Use field name 'file'."}), 400

        f = request.files['file']
        filename = (f.filename or "").lower()

        if filename.endswith('.pdf'):
            text = extract_text_from_pdf(f.read())
        elif filename.endswith('.docx'):
            text = extract_text_from_docx(f.read())
        else:
            return jsonify({"error": "Unsupported type. Upload a .pdf or .docx file."}), 400

        if not text:
            return jsonify({"error": (
                "No text could be extracted. The PDF may be image-based (scanned). "
                "Try copy-pasting the text instead."
            )}), 422

        return jsonify({"text": text, "char_count": len(text)}), 200

    except Exception as e:
        return jsonify({
            "error":  "File parsing failed",
            "detail": str(e),
            "trace":  traceback.format_exc()
        }), 500


@app.route("/analyze", methods=["POST"])
def analyze_route():
    """
    POST /analyze
    Body: { "resume": "full resume text...", "jd": "job description text..." }
    Returns: complete analysis result
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400

        resume_text = data.get("resume", "").strip()
        jd_text     = data.get("jd", "").strip()

        if not resume_text:
            return jsonify({"error": "Resume text is required"}), 400
        if not jd_text:
            return jsonify({"error": "Job description text is required"}), 400

        if len(resume_text) < 50:
            return jsonify({"error": "Resume text is too short (min 50 characters)"}), 400
        if len(jd_text) < 50:
            return jsonify({"error": "Job description text is too short (min 50 characters)"}), 400

        result = analyze(resume_text, jd_text)
        return jsonify(result), 200

    except Exception as e:
        return jsonify({
            "error":  "Analysis failed",
            "detail": str(e),
            "trace":  traceback.format_exc()
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
