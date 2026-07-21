from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    jsonify,
    current_app
)

from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

from services.file_service import (
    delete_file,
    delete_file_delayed
)

import os
import fitz

delete_bp = Blueprint("delete", __name__)


@delete_bp.route('/delete_pages', methods=['GET', 'POST'])
def delete_pages():

    if request.method == 'POST':

        try:

            if 'pdf' not in request.files:

                return jsonify({
                    "error": "No se ha subido ningún archivo PDF."
                }), 400

            file = request.files['pdf']

            pages_to_delete_str = request.form.getlist('pages[]')

            filename = secure_filename(file.filename)

            filepath = os.path.join(
                current_app.config['UPLOAD_FOLDER'],
                filename
            )

            file.save(filepath)

            doc = fitz.open(filepath)

            if not pages_to_delete_str:

                doc.close()

                delete_file(filepath)

                return jsonify({
                    "error": "No se seleccionaron páginas para eliminar."
                }), 400

            pages_to_delete_int = [
                int(p)
                for p in pages_to_delete_str
            ]

            new_doc = fitz.open()

            for i in range(len(doc)):

                if i not in pages_to_delete_int:

                    new_doc.insert_pdf(
                        doc,
                        from_page=i,
                        to_page=i
                    )

            output_path = os.path.join(
                current_app.config['PROCESSED_FOLDER'],
                f"deleted_{filename}"
            )

            if new_doc.page_count == 0:

                new_doc.close()

                doc.close()

                delete_file(filepath)

                return jsonify({
                    "error": "No puedes eliminar todas las páginas del PDF."
                }), 400

            new_doc.save(output_path)

            new_doc.close()

            doc.close()

            # Eliminar PDF original inmediatamente
            delete_file(filepath)

            # Eliminar PDF generado después de 5 minutos
            delete_file_delayed(
                output_path,
                delay=300
            )

            return send_file(
                output_path,
                as_attachment=True,
                download_name=f"deleted_{filename}"
            )

        except RequestEntityTooLarge:

            return jsonify({
                "error": "El archivo es demasiado grande."
            }), 413

        except ValueError:

            return jsonify({
                "error": "Los datos de las páginas no son válidos."
            }), 400

        except Exception as e:

            print(f"Error eliminando páginas: {e}")

            return jsonify({
                "error": "Ocurrió un error inesperado."
            }), 500

    return render_template("delete_pages.html")