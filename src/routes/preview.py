from flask import (
    Blueprint,
    request,
    jsonify,
    send_file,
    current_app
)

from services.file_service import (
    save_uploaded_file,
    delete_file,
    delete_file_delayed
)

import fitz
import os
import uuid

preview_bp = Blueprint("preview", __name__)


@preview_bp.route('/preview_pages', methods=['POST'])
def preview_pages():
    """
    Genera miniaturas PNG para cada página del PDF.
    """

    if 'pdf' not in request.files:

        return jsonify({
            "error": "No se recibió ningún PDF"
        }), 400

    file = request.files['pdf']

    filename, filepath = save_uploaded_file(
        file,
        current_app.config["UPLOAD_FOLDER"]
    )

    try:

        doc = fitz.open(filepath)

        previews = []

        preview_id = uuid.uuid4().hex

        for i in range(doc.page_count):

            page = doc.load_page(i)

            pix = page.get_pixmap()

            image_name = (
                f"{preview_id}_page_{i}.png"
            )

            image_path = os.path.join(
                current_app.config["PROCESSED_FOLDER"],
                image_name
            )

            pix.save(image_path)

            delete_file_delayed(
                image_path,
                delay=300
            )

            previews.append(
                f"/processed/{image_name}"
            )

        doc.close()

        delete_file(filepath)

        return jsonify(previews)

    except Exception as e:

        delete_file(filepath)

        return jsonify({
            "error": str(e)
        }), 500


@preview_bp.route('/processed/<path:filename>')
def processed_file(filename):
    """
    Devuelve una miniatura PNG.
    """

    filepath = os.path.join(
        current_app.config["PROCESSED_FOLDER"],
        filename
    )

    if not os.path.exists(filepath):

        return jsonify({
            "error": "Imagen no encontrada"
        }), 404

    return send_file(
        filepath,
        mimetype="image/png"
    )