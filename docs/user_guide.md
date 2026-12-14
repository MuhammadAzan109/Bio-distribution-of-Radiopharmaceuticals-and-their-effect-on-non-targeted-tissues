# User Guide

## 1. Installation

**Requirements:** Python 3.10 or later and `pip`.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

For model training, install the additional packages:

```bash
pip install -r requirements-training.txt
```

## 2. Running the web application

```bash
cd app
python app.py
```

The application starts on **http://127.0.0.1:5051**. The command must be run from inside `app/` because the model file and the `uploads/` and `static/` folders are resolved relative to the working directory.

## 3. Analysing a scan

1. Open the upload page and choose a `.dcm` file.
2. Select **Analyze DICOM**.
3. The results page shows:
   - the image with labelled boxes for the **liver**, **pancreas** and **kidney** regions;
   - the summed pixel-intensity value for each region;
   - a metadata summary: modality, body part and patient sex.

Region values are relative intensity indicators for comparison within the interface. They are not calibrated activity or dose values.

## 4. Training the model

1. Organise your data with one folder per class (see [`data/README.md`](../data/README.md)).
2. Open `training/main.py` and set the `directories` list near the bottom of the file to the paths of your class folders.
3. Run:

   ```bash
   cd training
   python main.py
   ```

4. The script prints the test accuracy and saves `radiopharma_model.h5` in the working directory. Copy this file into `app/` to use it in the web application.

## 5. Troubleshooting

| Symptom | Likely cause and remedy |
|---|---|
| `OSError: Unable to open file (radiopharma_model.h5)` | The application was started from the wrong folder. Run it from inside `app/`. |
| TensorFlow fails to install | Use a supported Python version (3.10 to 3.12 is a safe choice) and upgrade `pip`. |
| Port 5051 already in use | Stop the other process, or change the `port` value at the bottom of `app/app.py`. |
| The uploaded file is rejected or fails to read | Confirm it is a valid DICOM file with pixel data. |
| No data found during training | Check that the paths in `directories` exist and contain `.dcm` files. |
