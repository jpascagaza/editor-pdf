from flask import (
    Blueprint,
    render_template,
    request,
    send_file,
    current_app
)

from werkzeug.utils import secure_filename

from services.file_service import (
    delete_file,
    delete_files
)

import fitz
import zipfile
import io
import os

from utils.pdf_utils import parse_page_ranges

split_bp = Blueprint("split", __name__)


@split_bp.route('/split_pdf', methods=['GET', 'POST'])
def split_pdf():

    if request.method == 'POST':

        split_filenames = []

        try:

            if 'pdf' not in request.files:

                return "No se ha subido ningún archivo.", 400

            file = request.files['pdf']

            split_option = request.form.get('split_option')

            filename = secure_filename(file.filename)

            filepath = os.path.join(
                current_app.config['UPLOAD_FOLDER'],
                filename
            )

            file.save(filepath)

            doc = fitz.open(filepath)

            total_pages = doc.page_count

            # -------------------------------------------------
            # DIVIDIR POR PÁGINAS
            # -------------------------------------------------

            if split_option == 'parts':

                for i in range(total_pages):

                    new_doc = fitz.open()

                    new_doc.insert_pdf(
                        doc,
                        from_page=i,
                        to_page=i
                    )

                    output_name = (
                        f"{os.path.splitext(filename)[0]}"
                        f"_parte_{i + 1}.pdf"
                    )

                    output_path = os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        output_name
                    )

                    new_doc.save(output_path)

                    split_filenames.append(output_name)

                    new_doc.close()

            # -------------------------------------------------
            # DIVIDIR POR RANGOS
            # -------------------------------------------------

            elif split_option == 'ranges':

                page_ranges_str = request.form.get(
                    'page_ranges'
                )

                if not page_ranges_str:

                    doc.close()

                    delete_file(filepath)

                    return (
                        "Error: Debes especificar los rangos de páginas.",
                        400
                    )

                page_sets = parse_page_ranges(
                    page_ranges_str,
                    total_pages
                )

                for i, page_set in enumerate(page_sets):

                    if not page_set:
                        continue

                    new_doc = fitz.open()

                    current_range_start = page_set[0]

                    for j in range(len(page_set)):

                        current_page = page_set[j]

                        if (
                            j + 1 < len(page_set)
                            and page_set[j + 1] == current_page + 1
                        ):
                            continue

                        new_doc.insert_pdf(
                            doc,
                            from_page=current_range_start,
                            to_page=current_page
                        )

                        if j + 1 < len(page_set):

                            current_range_start = (
                                page_set[j + 1]
                            )

                    output_name = (
                        f"{os.path.splitext(filename)[0]}"
                        f"_rango_{i + 1}.pdf"
                    )

                    output_path = os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        output_name
                    )

                    new_doc.save(output_path)

                    split_filenames.append(output_name)

                    new_doc.close()

            # -------------------------------------------------
            # DIVIDIR CADA N PÁGINAS
            # -------------------------------------------------

            elif split_option == 'fixed':

                fixed_range_size = int(
                    request.form.get(
                        'fixed_range_size',
                        0
                    )
                )

                if fixed_range_size <= 0:

                    doc.close()

                    delete_file(filepath)

                    return (
                        "Error: El número de páginas debe ser mayor a 0.",
                        400
                    )

                for i in range(
                    0,
                    total_pages,
                    fixed_range_size
                ):

                    start_page = i

                    end_page = min(
                        i + fixed_range_size,
                        total_pages
                    )

                    new_doc = fitz.open()

                    new_doc.insert_pdf(
                        doc,
                        from_page=start_page,
                        to_page=end_page - 1
                    )

                    output_name = (
                        f"{os.path.splitext(filename)[0]}"
                        f"_parte_{int(i / fixed_range_size) + 1}.pdf"
                    )

                    output_path = os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        output_name
                    )

                    new_doc.save(output_path)

                    split_filenames.append(output_name)

                    new_doc.close()

            # -------------------------------------------------
            # DIVIDIR POR TAMAÑO
            # -------------------------------------------------

            elif split_option == 'size':

                max_size_mb = float(
                    request.form.get(
                        'max_size',
                        0
                    )
                )

                if max_size_mb <= 0:

                    doc.close()

                    delete_file(filepath)

                    return (
                        "Error: El tamaño máximo debe ser mayor a 0.",
                        400
                    )

                max_size_bytes = (
                    max_size_mb * 1024 * 1024
                )

                new_doc = fitz.open()

                page_count = 0

                part_number = 1

                for i in range(total_pages):

                    new_doc.insert_pdf(
                        doc,
                        from_page=i,
                        to_page=i
                    )

                    page_count += 1

                    if (
                        len(new_doc.tobytes())
                        > max_size_bytes
                        and page_count > 1
                    ):

                        new_doc.delete_page(
                            page_count - 1
                        )

                        output_name = (
                            f"{os.path.splitext(filename)[0]}"
                            f"_parte_{part_number}.pdf"
                        )

                        output_path = os.path.join(
                            current_app.config['PROCESSED_FOLDER'],
                            output_name
                        )

                        new_doc.save(output_path)

                        split_filenames.append(
                            output_name
                        )

                        new_doc.close()

                        new_doc = fitz.open()

                        new_doc.insert_pdf(
                            doc,
                            from_page=i,
                            to_page=i
                        )

                        page_count = 1

                        part_number += 1

                if len(new_doc) > 0:

                    output_name = (
                        f"{os.path.splitext(filename)[0]}"
                        f"_parte_{part_number}.pdf"
                    )

                    output_path = os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        output_name
                    )

                    new_doc.save(output_path)

                    split_filenames.append(
                        output_name
                    )

                new_doc.close()

            else:

                doc.close()

                delete_file(filepath)

                return (
                    "Opción de división no válida.",
                    400
                )

            # -------------------------------------------------
            # CREAR ZIP EN MEMORIA
            # -------------------------------------------------

            zip_buffer = io.BytesIO()

            zip_filename = (
                f"partes_{os.path.splitext(filename)[0]}.zip"
            )

            with zipfile.ZipFile(
                zip_buffer,
                'w',
                zipfile.ZIP_DEFLATED
            ) as zip_file:

                for split_file in split_filenames:

                    file_path = os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        split_file
                    )

                    zip_file.write(
                        file_path,
                        os.path.basename(file_path)
                    )

            zip_buffer.seek(0)

            # -------------------------------------------------
            # LIMPIEZA
            # -------------------------------------------------

            temp_files = [

                os.path.join(
                    current_app.config['PROCESSED_FOLDER'],
                    split_file
                )

                for split_file in split_filenames

            ]

            delete_files(temp_files)

            doc.close()

            delete_file(filepath)

            return send_file(
                zip_buffer,
                as_attachment=True,
                download_name=zip_filename
            )

        except Exception as e:

            print(
                f"Error al dividir PDF: {e}"
            )

            try:

                if 'doc' in locals():
                    doc.close()

                if 'filepath' in locals():
                    delete_file(filepath)

                temp_files = [

                    os.path.join(
                        current_app.config['PROCESSED_FOLDER'],
                        split_file
                    )

                    for split_file in split_filenames

                ]

                delete_files(temp_files)

            except Exception:
                pass

            return (
                "Ocurrió un error al dividir el PDF. "
                "Asegúrate de que los rangos o el tamaño son válidos.",
                500
            )

    return render_template('split_pdf.html')