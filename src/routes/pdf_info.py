from flask import Blueprint, request, jsonify, current_app
from services.file_service import save_uploaded_file
import fitz
import os
import base64
info_bp = Blueprint("info", __name__)

@info_bp.route('/get_pdf_info', methods=['POST'])
def get_pdf_info():
    if 'pdf' not in request.files:
        return jsonify({"error": "No se subió ningún archivo."}), 400
    
    file = request.files['pdf']
    
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({"error": "El archivo no es un PDF."}), 400

    filename, filepath = save_uploaded_file(
    file,
    current_app.config["UPLOAD_FOLDER"]
)

    try:
        doc = fitz.open(filepath)
        page = doc[0]  # Obtener la primera página
        
        # Generar la imagen de la primera página
        pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72)) # Aumentar la resolución para la previsualización
        img_buffer = pix.tobytes("png")
        img_base64 = base64.b64encode(img_buffer).decode('utf-8')
        
        # Obtener información del PDF
        metadata = doc.metadata

        info = {
            "title": metadata.get("title") or "Sin título",
            "author": metadata.get("author") or "Desconocido",
            "subject": metadata.get("subject") or "-",
            "creator": metadata.get("creator") or "-",
            "producer": metadata.get("producer") or "-",
            "page_count": doc.page_count,
            "size": round(
                os.path.getsize(filepath) / (1024 * 1024),
                2
            )
        }
        
        doc.close()
        os.remove(filepath)
        
        return jsonify({
            "success": True,
            "preview_image": f"data:image/png;base64,{img_base64}",
            "info": info
        })

    except Exception as e:
        print(f"Error al procesar el PDF: {e}")
        return jsonify({"error": "No se pudo procesar el PDF. Asegúrate de que no está dañado."}), 500