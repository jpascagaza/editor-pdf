from flask import Flask, render_template, request, send_file, jsonify
from waitress import serve
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import os
import fitz  # PyMuPDF
from pdf2docx import Converter
import zipfile
import shutil
import fitz
from PIL import Image
import os
import io
import base64
from config import *
from routes.home import home_bp
from routes.preview import preview_bp
from routes.pdf_info import info_bp
from utils.pdf_utils import parse_page_ranges
from routes.merge import merge_bp
from routes.delete_pages import delete_bp
from routes.split import split_bp
from routes.compress import compress_bp
from routes.pdf_to_word import word_bp
from routes.pdf_to_image import image_bp
from routes.reorder import reorder_bp
app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["PROCESSED_FOLDER"] = PROCESSED_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

print(f"MAX_CONTENT_LENGTH configurado a: {app.config['MAX_CONTENT_LENGTH']} bytes")

app.register_blueprint(home_bp)
app.register_blueprint(preview_bp)
app.register_blueprint(info_bp)
app.register_blueprint(merge_bp)
app.register_blueprint(delete_bp)
app.register_blueprint(split_bp)
app.register_blueprint(compress_bp)
app.register_blueprint(word_bp)
app.register_blueprint(image_bp)
app.register_blueprint(reorder_bp)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['PROCESSED_FOLDER'], exist_ok=True)
progress_tracker = {}

if __name__ == "__main__":

    if os.getenv("FLASK_ENV") == "development":

        app.run(
            host="0.0.0.0",
            port=5000,
            debug=True
        )

    else:

        serve(
            app,
            host="0.0.0.0",
            port=int(os.environ.get("PORT", 5000)),
            threads=8
        )