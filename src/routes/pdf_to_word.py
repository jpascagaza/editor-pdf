from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app,
    jsonify
)

from werkzeug.utils import secure_filename

from pdf2docx import Converter

from services.file_service import (
    delete_file,
    delete_file_delayed
)

import os

word_bp = Blueprint("word", __name__)


@word_bp.route("/pdf_to_word", methods=["GET", "POST"])
def pdf_to_word():

    if request.method == "POST":

        try:

            if "pdf" not in request.files:

                return jsonify({
                    "error": "No se ha subido ningún archivo."
                }), 400

            file = request.files["pdf"]

            if file.filename == "":

                return jsonify({
                    "error": "No se seleccionó ningún archivo."
                }), 400

            filename = secure_filename(file.filename)

            filepath = os.path.join(
                current_app.config["UPLOAD_FOLDER"],
                filename
            )

            file.save(filepath)

            output_path = os.path.join(
                current_app.config["PROCESSED_FOLDER"],
                f"{os.path.splitext(filename)[0]}.docx"
            )

            cv = Converter(filepath)

            cv.convert(output_path)

            cv.close()

            # Eliminar PDF original
            delete_file(filepath)

            # Eliminar DOCX generado después de 5 minutos
            delete_file_delayed(
                output_path,
                delay=300
            )

            return send_file(
                output_path,
                as_attachment=True,
                download_name=f"{os.path.splitext(filename)[0]}.docx"
            )

        except Exception as e:

            print(f"Error convirtiendo PDF a Word: {e}")

            if 'filepath' in locals():
                delete_file(filepath)

            return jsonify({
                "error": "Ocurrió un error al convertir el PDF."
            }), 500

    return render_template("pdf_to_word.html")