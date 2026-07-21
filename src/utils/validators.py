def validate_pdf(file):

    if file.filename == "":

        return False

    return file.filename.lower().endswith(".pdf")


def validate_multiple_pdfs(files):

    if len(files) == 0:

        return False

    for file in files:

        if not validate_pdf(file):

            return False

    return True