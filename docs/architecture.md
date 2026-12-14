# System Architecture

![System architecture](../visuals/system_architecture.png)

## 1. Components

| Component | File | Responsibility |
|---|---|---|
| Training pipeline | `training/main.py` | Loads DICOM files, selects and preprocesses slices, extracts ROI features and metadata, trains and saves the CNN |
| Web application | `app/app.py` | Handles uploads, loads the saved model, runs inference, annotates the image and renders results |
| Upload page | `app/templates/index.html` | Landing page with the file-upload form |
| Results page | `app/templates/result.html` | Displays the annotated image, organ values and metadata |
| Trained model | `app/radiopharma_model.h5` | Keras model loaded when the application starts |

## 2. Training pipeline (`training/main.py`)

1. **Load**: reads every `.dcm` file in the configured class folders (DOTATOC and PSMA).
2. **Slice selection**: for 3D volumes, chooses the slice with the highest summed intensity (pixels above 30) inside the liver, pancreas and kidney ROIs.
3. **Resize and normalise**: resizes to 128 x 128 with area interpolation and scales values using `BitsStored` to 0 to 255, then to the 0 to 1 range.
4. **Features and metadata**: computes ROI statistics (count, mean, standard deviation, GLCM contrast) and extracts radiopharmaceutical information, body part and modality, falling back to the class-folder name where metadata is missing.
5. **Split and augment**: 70/30 train/test split (`random_state=42`), 5% random label perturbation on the training labels, and rotation, shift and zoom augmentation.
6. **Train and save**: trains for 5 epochs (batch size 32) with Adam and categorical cross-entropy, evaluates on the held-out split and saves `radiopharma_model.h5`.

### CNN used by the training script

| Layer | Configuration |
|---|---|
| Input | 128 x 128 x 1 |
| Conv2D | 8 filters, 3 x 3, ReLU |
| MaxPooling2D | 2 x 2 |
| Flatten | |
| Dense | 32 units, ReLU |
| Dropout | 0.5 |
| Dense (output) | softmax, one unit per class found in the data |

The cross-validation experiments in the thesis used a deeper variant (three convolution blocks with 32, 64 and 128 filters, a 128-unit dense layer and 512 x 512 inputs). See the [model evaluation report](../reports/model_evaluation_report.md).

## 3. Web application (`app/app.py`)

| Route | Method | Behaviour |
|---|---|---|
| `/` | GET | Shows the upload form |
| `/` | POST | Saves the uploaded file (sanitised filename) to `uploads/` and redirects to the analysis route |
| `/analyze/<filename>` | GET | Reads the DICOM file, prepares the image, predicts, annotates and renders the results page |

**Inference steps**

1. Read the file with `pydicom`; for a 3D volume use the third-last slice.
2. Resize to 512 x 512 for display and normalise by the maximum value.
3. Resize to 128 x 128 for the model and run `model.predict`.
4. Draw a labelled bounding box for the LIVER, PANCREAS and KIDNEY regions on the 512 x 512 image and compute the sum of normalised pixel values in each region.
5. Save the annotated PNG to `static/annotated/`.
6. Read modality, body part (default `WHOLE BODY` when missing) and patient sex from the DICOM header and render `result.html`.

The organ values are relative intensity indicators within a fixed box. They are not calibrated activity concentrations and must not be read as dosimetry.

## 4. Runtime notes

- The application listens on port **5051** and runs with Flask's built-in development server (`debug=True`). It is intended for local use and demonstration.
- `radiopharma_model.h5` is loaded relative to the working directory, so start the application from inside `app/`.
- Uploaded files and annotated images are written to `app/uploads/` and `app/static/annotated/`. Both folders are excluded from version control.
