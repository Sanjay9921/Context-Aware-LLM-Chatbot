# ./app/routes/rag_routes.py

from flask import Blueprint, request, jsonify, send_from_directory, current_app
from werkzeug.utils import secure_filename
from app.modules.rag.pipeline import get_rag_chain

rag_bp = Blueprint("rag", __name__)
rag_chain = None  # Lazy init

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

def init_rag_chain():
    """Initialize RAG chain once app starts"""
    global rag_chain
    if rag_chain is None:
        rag_chain = get_rag_chain(
            current_app.config["VECTOR_DB_DIR"],
            current_app.config["API_KEY"]
        )
    return rag_chain

@rag_bp.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy", 
        "db_path": str(current_app.config["VECTOR_DB_DIR"]),
        "rag_ready": rag_chain is not None
    })

@rag_bp.route("/query", methods=["POST"])
def query_rag():
    data = request.get_json()
    question = data.get("question", "").strip()
    
    if not question:
        return jsonify({"error": "Missing 'question' field"}), 400
    
    chain = init_rag_chain()
    answer = chain.invoke(question)
    return jsonify({"question": question, "answer": answer})

@rag_bp.route("/upload", methods=["POST"])
def upload_pdf():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        upload_dir = current_app.config["PDF_UPLOAD_DIR"]
        
        # Fix: str() for Path objects
        filepath = str(upload_dir / filename)
        file.save(filepath)
        
        return jsonify({
            "message": f"Uploaded {filename}",
            "path": filename
        })
    
    return jsonify({"error": "Only PDF files allowed"}), 400

@rag_bp.route("/uploads/<filename>", methods=["GET"])
def uploaded_file(filename):
    return send_from_directory(current_app.config["PDF_UPLOAD_DIR"], filename)
