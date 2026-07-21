from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app
)

from services.file_service import (
    save_multiple_files,
    delete_files,
    delete_file_delayed,
    get_output_path
)

from services.pdf_service import merge_documents

import os

merge_bp = Blueprint("merge", __name__)


@merge_bp.route("/merge_pdfs", methods=["GET", "POST"])
def merge_pdfs():

    if request.method == "POST":

        files = request.files.getlist("pdfFiles")

        if len(files) < 2:

            return "Debes subir al menos dos archivos.", 400

        file_paths = save_multiple_files(
            files,
            current_app.config["UPLOAD_FOLDER"]
        )

        try:

            merged_doc = merge_documents(file_paths)

            output_path = get_output_path(
                current_app.config["PROCESSED_FOLDER"],
                "merge"
            )

            output_name = os.path.basename(output_path)

            merged_doc.save(output_path)

            merged_doc.close()

            # Eliminar PDFs originales
            delete_files(file_paths)

            # Eliminar PDF generado después de 5 minutos
            delete_file_delayed(
                output_path,
                delay=300
            )

            return send_file(
                output_path,
                as_attachment=True,
                download_name=output_name
            )

        except Exception as e:

            print(f"Error uniendo PDFs: {e}")

            # Limpiar archivos subidos si ocurre un error
            delete_files(file_paths)

            return (
                "Ocurrió un error al unir los archivos PDF.",
                500
            )

    return render_template("merge_pdfs.html")