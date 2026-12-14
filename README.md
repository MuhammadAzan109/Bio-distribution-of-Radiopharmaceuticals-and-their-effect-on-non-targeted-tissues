# Bio-distribution of Radiopharmaceuticals and Their Effect on Non-Targeted Tissues

A deep-learning and web-based framework for analysing nuclear-medicine DICOM images. The system classifies the radiopharmaceutical type from a scan with a Convolutional Neural Network (CNN), highlights the liver, pancreas and kidney regions where unintended (non-targeted) uptake is of concern, and presents the results through a Flask web interface.

> **Final Year Project, BS Data Science (2025)**
> Department of Computer Science, University of Engineering & Technology, Peshawar, in association with IRNUM Hospital Peshawar
> **Authors:** Ayesha Jamil, Muhammad Azan | **Supervisors:** Dr. Imran Khalil, Dr. Iftikhar Ahmad

![System architecture](visuals/system_architecture.png)

## Background

Radiopharmaceuticals are designed to accumulate in diseased tissue, but they also collect in healthy organs such as the kidneys, liver and pancreas. This non-targeted uptake lowers imaging contrast and can cause radiotoxicity in therapy. Studying how a tracer distributes through the body (its *bio-distribution*) is therefore central to diagnostic accuracy and treatment safety. This project combines medical-image preprocessing, region-of-interest (ROI) analysis and a CNN classifier to support that analysis.

## Key Features

- **DICOM preprocessing**: reads DICOM volumes with `pydicom`, selects the most informative slice, resizes and normalises it for the model.
- **ROI analysis**: evaluates liver, pancreas and kidney regions using intensity statistics (pixel count, mean, standard deviation and GLCM contrast).
- **CNN classification**: classifies scans by radiopharmaceutical type (DOTATOC and PSMA) using a model built with TensorFlow/Keras.
- **Web interface**: upload a `.dcm` file and receive an annotated image, organ intensity values and a metadata summary (modality, body part, patient sex).
- **Simulation study**: the thesis also reports a simulated comparison of relative organ uptake (see [reports](reports/project_report.md)).

## Results

Five-fold cross-validation, as reported in the thesis:

| Metric | Value |
|---|---|
| Mean accuracy | **91.46%** |
| Accuracy range across folds | 90.21% to 92.79% |
| DOTATOC precision / recall / F1 | 1.00 / 0.79 / 0.88 |
| PSMA precision / recall / F1 | 0.88 / 1.00 / 0.93 |
| Macro-average F1 | 0.91 |

<p align="center">
  <img src="visuals/cross_validation_accuracy.png" width="48%" alt="Cross-validation accuracy">
  <img src="visuals/per_class_metrics.png" width="48%" alt="Per-class metrics">
</p>

The experimental setup behind these figures is described in [`reports/model_evaluation_report.md`](reports/model_evaluation_report.md).

## Web Interface

![Upload page of the DICOM Analyzer](visuals/web_interface_upload.png)

## Repository Structure

```
.
├── app/                         # Flask web application
│   ├── app.py                   # Routes, inference and image annotation
│   ├── radiopharma_model.h5     # Trained CNN used by the application
│   ├── templates/               # index.html (upload), result.html (results)
│   ├── static/                  # Background image; annotated outputs are written here
│   └── uploads/                 # Uploaded files are stored here (not tracked by Git)
├── training/
│   └── main.py                  # Preprocessing, feature extraction, CNN training
├── data/
│   └── README.md                # Dataset description and data-handling policy
├── docs/
│   ├── architecture.md          # System design and data flow
│   ├── user_guide.md            # Installation, usage and training
│   ├── data_governance.md       # Handling of medical imaging data
│   └── limitations_and_future_work.md
├── reports/
│   ├── project_report.md        # Full project report
│   └── model_evaluation_report.md
├── visuals/                     # Figures (and the script that generates them)
├── requirements.txt
├── requirements-training.txt
├── CITATION.cff
├── LICENSE
└── README.md
```

## Getting Started

**Requirements:** Python 3.10 or later.

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the web application
cd app
python app.py
```

Open **http://127.0.0.1:5051** in a browser, upload a DICOM file and select **Analyze DICOM**.

To retrain the model, see the training section of the [user guide](docs/user_guide.md).

## Technology Stack

| Area | Tools |
|---|---|
| Language | Python |
| Deep learning | TensorFlow / Keras |
| Medical imaging | pydicom, OpenCV, Pillow, scikit-image |
| Machine learning utilities | scikit-learn, NumPy |
| Web | Flask, HTML/CSS |

## Data and Privacy

The imaging data used in this project is **not included** in the repository. DICOM files can carry patient-identifying information in their headers, so they must never be committed. The `.gitignore` excludes DICOM files and the application's upload and output folders. See [`docs/data_governance.md`](docs/data_governance.md).

## Disclaimer

This software is an academic research prototype. It is **not a medical device** and must not be used for clinical diagnosis, treatment planning or dosimetry.

## Limitations and Future Work

Key limitations include fixed ROI coordinates, a lightweight deployed model, and differences between training-time and application-time preprocessing. Each is listed with a proposed improvement in [`docs/limitations_and_future_work.md`](docs/limitations_and_future_work.md).

## Authors

- **Ayesha Jamil**
- **Muhammad Azan**

Supervised by:

- **Dr. Imran Khalil**, Department of Computer Science, University of Engineering & Technology, Peshawar
- **Dr. Iftikhar Ahmad**, Principal Scientist, IRNUM Hospital Peshawar

## License

Released under the MIT License. See [`LICENSE`](LICENSE).

## Citation

If you use this work, please cite it using the metadata in [`CITATION.cff`](CITATION.cff).
