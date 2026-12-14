import os
import numpy as np
import pydicom
import cv2
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image, ImageDraw, ImageFont
from tensorflow.keras.models import load_model

# Initialize Flask app
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ANNOTATED_FOLDER'] = 'static/annotated'

# Ensure folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['ANNOTATED_FOLDER'], exist_ok=True)

# Load trained model
model = load_model("radiopharma_model.h5")

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        dicom_file = request.files['dicom']
        if dicom_file:
            filename = secure_filename(dicom_file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            dicom_file.save(filepath)
            return redirect(url_for('analyze', filename=filename))
    return render_template('index.html')

@app.route('/analyze/<filename>')
def analyze(filename):
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    dicom_data = pydicom.dcmread(filepath)
    img = dicom_data.pixel_array

    # Use 3rd last slice if 3D
    if img.ndim == 3:
        img = img[-3] if img.shape[0] >= 3 else img[-1]

    # Resize and normalize for display and annotation
    img_display = cv2.resize(img, (512, 512))
    img_normalized = (img_display / np.max(img_display) * 255).astype(np.uint8)
    color_img = cv2.cvtColor(img_normalized, cv2.COLOR_GRAY2RGB)

    # Prepare image for model prediction
    img_for_model = cv2.resize(img, (128, 128))
    img_for_model = np.expand_dims(img_for_model, axis=-1)
    img_for_model = np.expand_dims(img_for_model, axis=0)

    prediction = model.predict(img_for_model)
    predicted_class = np.argmax(prediction, axis=1)
    predicted_label = f"Class {predicted_class[0]}"  # Update mapping if needed

    # Organ regions for annotation (on 512x512)
    organ_regions = {
        "LIVER": {"coords": (30, 400), "box": (30, 350, 120, 100)},
        "PANCREAS": {"coords": (200, 300), "box": (200, 250, 100, 80)},
        "KIDNEY": {"coords": (350, 400), "box": (350, 350, 100, 100)},
    }

    organ_pixel_sums = {}
    annotated_img = Image.fromarray(color_img)
    draw = ImageDraw.Draw(annotated_img)
    font = ImageFont.load_default()

    for organ, data in organ_regions.items():
        x, y, w, h = data["box"]
        region = img_normalized[y:y + h, x:x + w]
        region_sum = np.sum(region)
        organ_pixel_sums[organ] = region_sum

        label = f"{organ}: {region_sum:.0f} counts"
        draw.rectangle([x, y, x + w, y + h], outline="red", width=2)
        draw.text(data["coords"], label, fill=(255, 255, 0), font=font)

    # Save annotated image
    output_filename = f"{os.path.splitext(filename)[0]}_annotated.png"
    output_path = os.path.join(app.config['ANNOTATED_FOLDER'], output_filename)
    annotated_img.save(output_path)

    # Simplified metadata
    modality = getattr(dicom_data, 'Modality', 'N/A')
    body_part = getattr(dicom_data, 'BodyPartExamined', '').upper()
    gender = getattr(dicom_data, 'PatientSex', 'N/A')

    if not body_part or body_part in ['UNKNOWN', '']:
        body_part = "WHOLE BODY"

    return render_template(
        'result.html',
        image_path=output_path,
        predicted_label=predicted_label,
        organ_pixel_sums=organ_pixel_sums,
        modality=modality,
        body_part=body_part,
        gender=gender
    )

if __name__ == '__main__':
    app.run(debug=True, port=5051)
