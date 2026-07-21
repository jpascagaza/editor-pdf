from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app,
    jsonify
)

from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from services.file_service import (
    delete_file,
    delete_file_delayed
)

import fitz
import os

compress_bp = Blueprint("compress", __name__)


@compress_bp.route('/compress_pdf', methods=['GET', 'POST'])
def compress_pdf():

    if request.method == 'POST':

        try:

            if 'pdf' not in request.files:

                return jsonify({
                    "error": "No se ha subido ningún archivo PDF."
                }), 400

            file = request.files['pdf']

            if file.filename == '':

                return jsonify({
                    "error": "No se seleccionó ningún archivo."
                }), 400

            filename = secure_filename(file.filename)

            filepath = os.path.join(
                current_app.config['UPLOAD_FOLDER'],
                filename
            )

            file.save(filepath)

            output_path = os.path.join(
                current_app.config['PROCESSED_FOLDER'],
                f"compressed_{filename}"
            )

            compression_level = request.form.get(
                'compression_level',
                'medium'
            )

            doc = fitz.open(filepath)

            save_options = {
                "garbage": 4,
                "clean": True,
                "deflate": True
            }

            if compression_level == "low":

                save_options.update({
                    "deflate_images": False,
                    "deflate_fonts": False
                })

            elif compression_level == "medium":

                save_options.update({
                    "deflate_images": True,
                    "deflate_fonts": True
                })

            elif compression_level == "high":

                save_options.update({
                    "deflate_images": True,
                    "deflate_fonts": True,
                    "ascii": False
                })

            doc.save(
                output_path,
                **save_options
            )

            doc.close()

            # Obtener tamaños antes de eliminar el original
            original_size = os.path.getsize(filepath)
            compressed_size = os.path.getsize(output_path)

            reduction = round(
                (
                    (original_size - compressed_size)
                    / original_size
                ) * 100,
                2
            )

            print(
                f"Original: {original_size / 1024 / 1024:.2f} MB"
            )

            print(
                f"Comprimido: {compressed_size / 1024 / 1024:.2f} MB"
            )

            print(
                f"Reducción: {reduction}%"
            )

            # Eliminar PDF original inmediatamente
            delete_file(filepath)

            # Eliminar PDF comprimido después de 5 minutos
            delete_file_delayed(
                output_path,
                delay=300
            )

            return send_file(
                output_path,
                as_attachment=True,
                download_name=f"compressed_{filename}"
            )

        except RequestEntityTooLarge:

            return jsonify({
                "error": "El archivo excede el tamaño máximo permitido."
            }), 413

        except Exception as e:

            print(
                f"Error comprimiendo PDF: {e}"
            )

            return jsonify({
                "error": "Ocurrió un error al comprimir el PDF."
            }), 500

    return render_template('compress_pdf.html')