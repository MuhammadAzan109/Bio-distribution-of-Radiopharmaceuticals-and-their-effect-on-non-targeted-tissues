import os
import numpy as np
import pydicom
import cv2
import matplotlib.pyplot as plt
import seaborn as sns
from skimage.feature import graycomatrix, graycoprops
from sklearn.preprocessing import LabelEncoder, OneHotEncoder
from sklearn.model_selection import train_test_split
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import random

# Define ROI coordinates
roi_definitions = {
    "Liver": (100, 200, 50, 150),
    "Pancreas": (250, 350, 100, 200),
    "Kidney": (150, 250, 300, 400)
}

def preprocess_dicom_image(dicom_data, roi_definitions, threshold=30):
    img = dicom_data.pixel_array

    # If 3D, pick slice with highest ROI signal
    if len(img.shape) == 3:
        max_sum = -1
        best_slice = img.shape[0] // 2  # Default to middle if nothing found

        for i in range(img.shape[0]):
            slice_img = img[i]
            roi_sum = 0
            for _, (x1, x2, y1, y2) in roi_definitions.items():
                roi = slice_img[y1:y2, x1:x2]
                roi_sum += np.sum(roi[roi > threshold])
            if roi_sum > max_sum:
                max_sum = roi_sum
                best_slice = i

        img = img[best_slice]  # Select best slice

    img = cv2.resize(img, (128, 128), interpolation=cv2.INTER_AREA)
    return img

def normalize_image(img, bits_stored):
    max_pixel_value = 2**bits_stored - 1
    img = (img / max_pixel_value) * 255
    return img.astype(np.uint8)

def extract_roi_features(img, roi_definitions, threshold=30):
    features = []
    for roi_name, (x1, x2, y1, y2) in roi_definitions.items():
        roi = img[y1:y2, x1:x2]
        mask = roi > threshold
        roi_vals = roi[mask]
        if roi_vals.size == 0:
            count = mean = std = contrast = 0
        else:
            count = roi_vals.size
            mean = np.mean(roi_vals)
            std = np.std(roi_vals)
            glcm = graycomatrix(roi, [1], [0], 256, symmetric=True, normed=True)
            contrast = graycoprops(glcm, 'contrast')[0, 0]
        features.extend([count, mean, std, contrast])
    return features

def extract_metadata(dicom_data, fallback_label=None):
    try:
        if 'RadiopharmaceuticalInformationSequence' in dicom_data:
            radiopharm_info = dicom_data.RadiopharmaceuticalInformationSequence[0].Radiopharmaceutical
        else:
            radiopharm_info = fallback_label or "Unknown"
    except:
        radiopharm_info = fallback_label or "Unknown"
    body_part = dicom_data.BodyPartExamined if 'BodyPartExamined' in dicom_data else "Unknown"
    modality = dicom_data.Modality if 'Modality' in dicom_data else "Unknown"
    return radiopharm_info, body_part, modality

def visualize_biodistribution(img, roi_counts, roi_coords):
    plt.figure(figsize=(8, 8))
    plt.imshow(img, cmap='gray')
    for roi_name, (x1, x2, y1, y2) in roi_coords.items():
        plt.gca().add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1,
                                          edgecolor='red', facecolor='none', linewidth=2))
        plt.text(x1, y1 - 5, f"{roi_name}: {roi_counts[roi_name]}",
                 color='yellow', fontsize=10, backgroundcolor='black')
    plt.title("ROI Biodistribution Overlay")
    plt.axis('off')
    plt.show()

def encode_metadata(metadata_array):
    encoder = OneHotEncoder(sparse_output=False)
    return encoder.fit_transform(metadata_array.reshape(-1, 1)), encoder

def load_and_preprocess_dicom(directories):
    processed_images = []
    roi_features = []
    labels = []
    metadata_features = []
    modalities = []

    for directory in directories:
        dicom_files = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.dcm')]

        for f in dicom_files:
            dicom_data = pydicom.dcmread(f)
            try:
                img = preprocess_dicom_image(dicom_data, roi_definitions)
                img = normalize_image(img, dicom_data.BitsStored)
                processed_images.append(img)

                # Extract ROI features
                affected_counts = extract_roi_features(img, roi_definitions)
                roi_features.append(affected_counts)

                # Extract metadata
                radiopharm, body_part, modality = extract_metadata(dicom_data, fallback_label=os.path.basename(directory))
                labels.append(radiopharm)
                metadata_features.append(body_part)
                modalities.append(modality)

                print(f"Processed {f} - Shape: {img.shape} - Radiopharm: {radiopharm} - Body Part: {body_part} - Modality: {modality}")

            except AttributeError:
                print(f"Skipping {f} (No pixel data)")

    return (np.array(processed_images),
            np.array(roi_features),
            np.array(labels),
            np.array(metadata_features),
            np.array(modalities))

# Directories
directories = [r"D:\\FYp\\DOTATOC", r"D:\\FYp\\PSMA"]

# Load data
X_images, X_roi, y_labels, X_metadata, X_modality = load_and_preprocess_dicom(directories)

# Encode metadata
metadata_encoded, metadata_encoder = encode_metadata(X_metadata)
modality_encoded, modality_encoder = encode_metadata(X_modality)

# Encode labels
y_encoded = LabelEncoder().fit_transform(y_labels)
y_categorical = to_categorical(y_encoded)

# Normalize and reshape images
X_images = X_images.astype('float32') / 255.0
X_images = X_images[..., np.newaxis]  # Add channel dimension

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X_images, y_categorical, test_size=0.3, random_state=42)

# Add noise to labels (5% of training data)
for i in range(len(y_train)):
    if random.random() < 0.05:
        y_train[i] = y_train[random.randint(0, len(y_train) - 1)]

# Define CNN model
model = Sequential([
    Conv2D(8, (3, 3), activation='relu', input_shape=(128, 128, 1)),
    MaxPooling2D((2, 2)),
    Flatten(),
    Dense(32, activation='relu'),
    Dropout(0.5),
    Dense(y_categorical.shape[1], activation='softmax')
])

model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Image augmentation
datagen = ImageDataGenerator(
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1
)

# Train model
model.fit(datagen.flow(X_train, y_train, batch_size=32),
          validation_data=(X_test, y_test),
          epochs=5)

# Evaluate
loss, acc = model.evaluate(X_test, y_test)
print(f"Test Accuracy: {acc * 100:.2f}%")



# Save the entire model
model.save("radiopharma_model.h5")
print("Model saved successfully!")