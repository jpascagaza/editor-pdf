import os
import time
import uuid
import threading
from werkzeug.utils import secure_filename


def ensure_directories(*directories):
    """
    Crea las carpetas si no existen.
    """
    for directory in directories:
        os.makedirs(directory, exist_ok=True)


def save_uploaded_file(file, upload_folder):
    """
    Guarda un archivo conservando su nombre.
    """
    filename = secure_filename(file.filename)

    filepath = os.path.join(upload_folder, filename)

    file.save(filepath)

    return filename, filepath


def save_uploaded_file_unique(file, upload_folder):
    """
    Guarda un archivo con un nombre único.
    """
    extension = os.path.splitext(file.filename)[1]

    filename = f"{uuid.uuid4().hex}{extension}"

    filepath = os.path.join(upload_folder, filename)

    file.save(filepath)

    return filename, filepath


def save_multiple_files(files, upload_folder):
    """
    Guarda varios archivos.
    """
    paths = []

    for file in files:

        _, filepath = save_uploaded_file_unique(
            file,
            upload_folder
        )

        paths.append(filepath)

    return paths


def delete_file(filepath):
    """
    Elimina un archivo.
    """
    try:

        if os.path.exists(filepath):

            os.remove(filepath)

    except Exception as e:

        print(f"Error eliminando archivo {filepath}: {e}")


def delete_files(file_paths):
    """
    Elimina varios archivos.
    """
    for path in file_paths:

        delete_file(path)


def delete_file_delayed(filepath, delay=60):
    """
    Elimina un archivo después de algunos segundos.
    """

    def remove():

        time.sleep(delay)

        delete_file(filepath)

    threading.Thread(
        target=remove,
        daemon=True
    ).start()


def get_output_path(processed_folder, prefix, extension=".pdf"):
    """
    Genera un nombre único para el archivo de salida.
    """
    filename = f"{prefix}_{uuid.uuid4().hex}{extension}"

    return os.path.join(processed_folder, filename)


def clean_directory(folder):
    """
    Elimina todos los archivos de una carpeta.
    """
    if not os.path.exists(folder):
        return

    for filename in os.listdir(folder):

        filepath = os.path.join(folder, filename)

        try:

            if os.path.isfile(filepath):

                os.remove(filepath)

        except Exception as e:

            print(f"Error eliminando {filepath}: {e}")


def clean_directories(upload_folder, processed_folder):
    """
    Limpia las carpetas temporales.
    """
    clean_directory(upload_folder)

    clean_directory(processed_folder)


def clean_old_files(folder, max_age_hours=1):
    """
    Elimina archivos más antiguos que el tiempo indicado.
    """
    now = time.time()

    if not os.path.exists(folder):
        return

    for filename in os.listdir(folder):

        filepath = os.path.join(folder, filename)

        if not os.path.isfile(filepath):
            continue

        age_seconds = now - os.path.getmtime(filepath)

        if age_seconds > (max_age_hours * 3600):

            delete_file(filepath)