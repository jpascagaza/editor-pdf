from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app
)

from werkzeug.utils import secure_filename

from services.file_service import delete_file

import fitz
import zipfile
import io
import os

image_bp = Blueprint("image", __name__)


@image_bp.route('/pdf_to_image', methods=['GET', 'POST'])
def pdf_to_image():

    if request.method == 'POST':

        if 'pdf' not in request.files:

            return "No se ha subido ningún archivo.", 400

        file = request.files['pdf']

        choice = request.form.get('choice')

        if not file.filename.lower().endswith('.pdf'):

            return "El archivo no es un PDF.", 400

        filename = secure_filename(file.filename)

        filepath = os.path.join(
            current_app.config['UPLOAD_FOLDER'],
            filename
        )

        file.save(filepath)

        try:

            doc = fitz.open(filepath)

            zip_buffer = io.BytesIO()

            zip_filename = (
                f"{os.path.splitext(filename)[0]}_imagenes.zip"
            )

            with zipfile.ZipFile(
                zip_buffer,
                'w',
                zipfile.ZIP_DEFLATED
            ) as zip_file:

                if choice == 'all_pages':

                    for i in range(doc.page_count):

                        page = doc.load_page(i)

                        pix = page.get_pixmap(dpi=300)

                        img_bytes = pix.tobytes("png")

                        img_filename = f"pagina_{i+1}.png"

                        zip_file.writestr(
                            img_filename,
                            img_bytes
                        )

                elif choice == 'embedded_images':

                    image_list = doc.get_images(full=True)

                    if not image_list:

                        doc.close()

                        delete_file(filepath)

                        return (
                            "No se encontraron imágenes en el PDF.",
                            400
                        )

                    for i, img in enumerate(image_list):

                        xref = img[0]

                        base_image = doc.extract_image(xref)

                        img_bytes = base_image["image"]

                        ext = base_image["ext"]

                        img_filename = (
                            f"imagen_extraida_{i+1}.{ext}"
                        )

                        zip_file.writestr(
                            img_filename,
                            img_bytes
                        )

                else:

                    doc.close()

                    delete_file(filepath)

                    return (
                        "Opción de conversión no válida.",
                        400
                    )

            doc.close()

            # Eliminar PDF original
            delete_file(filepath)

            zip_buffer.seek(0)

            return send_file(
                zip_buffer,
                as_attachment=True,
                download_name=zip_filename
            )

        except Exception as e:

            print(
                f"Error al procesar el PDF a imagen: {e}"
            )

            delete_file(filepath)

            return (
                "Ocurrió un error al procesar el archivo. "
                "Asegúrate de que no está dañado.",
                500
            )

    return render_template('pdf_to_image.html')