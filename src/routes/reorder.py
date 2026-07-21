from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app,
    jsonify
)

from werkzeug.utils import secure_filename

from services.file_service import (
    delete_file,
    delete_file_delayed
)

import fitz
import os

reorder_bp = Blueprint("reorder", __name__)


@reorder_bp.route('/reorder_pdf', methods=['GET', 'POST'])
def reorder_pdf():

    if request.method == 'POST':

        try:

            if 'pdf' not in request.files:

                return jsonify({
                    "error": "No se recibió ningún PDF."
                }), 400

            if 'page_order' not in request.form:

                return jsonify({
                    "error": "No se recibió el orden de páginas."
                }), 400

            file = request.files['pdf']

            if file.filename == '':

                return jsonify({
                    "error": "No se seleccionó ningún archivo."
                }), 400

            page_order_str = request.form['page_order']

            filename = secure_filename(file.filename)

            filepath = os.path.join(
                current_app.config['UPLOAD_FOLDER'],
                filename
            )

            file.save(filepath)

            doc = fitz.open(filepath)

            new_doc = fitz.open()

            page_order = [
                int(p)
                for p in page_order_str.split(',')
            ]

            for page_index in page_order:

                if page_index < 0 or page_index >= doc.page_count:

                    raise ValueError(
                        f"Página inválida: {page_index}"
                    )

                new_doc.insert_pdf(
                    doc,
                    from_page=page_index,
                    to_page=page_index
                )

            output_filename = f"reordenado_{filename}"

            output_path = os.path.join(
                current_app.config['PROCESSED_FOLDER'],
                output_filename
            )

            new_doc.save(output_path)

            doc.close()

            new_doc.close()

            # Eliminar PDF original
            delete_file(filepath)

            # Eliminar PDF generado después de 5 minutos
            delete_file_delayed(
                output_path,
                delay=300
            )

            return send_file(
                output_path,
                as_attachment=True,
                download_name=output_filename
            )

        except ValueError as e:

            if 'filepath' in locals():
                delete_file(filepath)

            return jsonify({
                "error": str(e)
            }), 400

        except Exception as e:

            print(
                f"Error al reordenar el PDF: {e}"
            )

            if 'filepath' in locals():
                delete_file(filepath)

            return jsonify({
                "error":
                "Ocurrió un error al reordenar el PDF."
            }), 500

    return render_template(
        'reorder_pdf.html'
    )