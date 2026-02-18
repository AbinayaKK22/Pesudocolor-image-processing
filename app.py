from flask import Flask, render_template, request, redirect, url_for
import cv2
import numpy as np
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
PROCESSED_FOLDER = "static/processed"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

def apply_pseudocolor(image_path):
    gray = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if gray is None:
        return None
    # Normalize and apply pseudocolor
    normalized = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    colored = cv2.applyColorMap(normalized, cv2.COLORMAP_JET)
    return colored

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return "No file part", 400

        file = request.files['file']
        if file.filename == '':
            return "No selected file", 400

        filename = secure_filename(file.filename)
        upload_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(upload_path)

        processed_image = apply_pseudocolor(upload_path)
        if processed_image is None:
            return "Failed to process image", 400

        processed_filename = "pseudo_" + filename
        processed_path = os.path.join(PROCESSED_FOLDER, processed_filename)
        cv2.imwrite(processed_path, processed_image)

        # Pass URLs to template to show images
        return render_template('index.html', 
                               original_image=url_for('static', filename=f'uploads/{filename}'),
                               pseudocolor_image=url_for('static', filename=f'processed/{processed_filename}'))

    return render_template('index.html', original_image=None, pseudocolor_image=None)

if __name__ == "__main__":
    app.run(debug=True)
