import fitz


def open_document(filepath):
    """
    Abre un documento PDF.
    """
    return fitz.open(filepath)


def create_document():
    """
    Crea un PDF vacío.
    """
    return fitz.open()


def save_document(document, output_path):
    """
    Guarda y cierra un documento.
    """
    document.save(output_path)
    document.close()


def close_document(document):
    """
    Cierra un documento.
    """
    if document:
        document.close()


def merge_documents(file_paths):
    """
    Une varios documentos PDF.
    """

    merged = create_document()

    for path in file_paths:

        doc = open_document(path)

        merged.insert_pdf(doc)

        close_document(doc)

    return merged
    