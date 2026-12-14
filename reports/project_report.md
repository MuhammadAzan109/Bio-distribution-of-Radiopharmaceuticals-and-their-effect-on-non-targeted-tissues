# Project Report

**Title:** Bio-distribution of Radiopharmaceuticals and Their Effect on Non-Targeted Tissues
**Authors:** Ayesha Jamil, Muhammad Azan
**Supervisors:** Dr. Imran Khalil (Department of Computer Science, UET Peshawar); Dr. Iftikhar Ahmad (Principal Scientist, IRNUM Hospital Peshawar)
**Institutions:** Department of Computer Science, University of Engineering & Technology, Peshawar; IRNUM Hospital Peshawar
**Programme:** BS Data Science, 2025

---

## 1. Abstract

This project investigates the bio-distribution of radiopharmaceuticals and their effect on non-targeted tissues, with the aim of improving diagnostic accuracy and therapeutic safety in nuclear medicine. Radiopharmaceuticals are designed to target diseased tissue, yet they also accumulate in organs such as the liver, kidneys and pancreas, which can lead to radiotoxicity. The study combines image preprocessing, region-of-interest (ROI) analysis and deep learning. A Convolutional Neural Network (CNN) classifies the radiopharmaceutical type from DICOM images, and a Flask web application makes the analysis interactive. Five-fold cross-validation gave a mean accuracy of 91.46%. A complementary simulation study compares relative uptake across target and non-target organs.

## 2. Background and Motivation

**Radiopharmaceuticals** combine a radioactive isotope with a pharmaceutical that directs it to a particular organ, tissue or receptor. Diagnostic agents (for example those labelled with Technetium-99m or Fluorine-18) are imaged with SPECT or PET. Therapeutic agents (for example Lutetium-177 or Actinium-225) deliver cytotoxic radiation to diseased tissue.

**Bio-distribution** describes how a radiopharmaceutical spreads through the body over time. It is shaped by molecular size and charge, lipophilicity, binding affinity, blood clearance and the routes of excretion. Two targeting modes are distinguished: passive targeting, which uses physiological differences such as the enhanced permeability and retention effect in tumours, and active targeting, which uses ligands that bind receptors or antigens on diseased cells.

**Non-targeted uptake** matters for two reasons. In diagnostics it reduces the contrast between target and background tissue. In therapy it exposes healthy organs to radiation. The kidneys are exposed through glomerular filtration and tubular reabsorption of peptide-based agents, the liver through metabolism and hepatobiliary clearance, and the pancreas through its radiosensitivity. Dosimetry frameworks such as the MIRD schema and software such as OLINDA/EXM quantify absorbed dose, and regulatory agencies expect bio-distribution and dosimetry studies as part of drug approval.

## 3. Objectives

1. Build a pipeline that preprocesses DICOM images and extracts ROI-based features for the liver, pancreas and kidneys.
2. Train a CNN to classify scans by radiopharmaceutical type.
3. Provide a web interface for uploading scans, viewing annotated regions and reading a metadata summary.
4. Study, through simulation, how relative uptake differs between target and non-target tissues.

## 4. Data

The dataset consists of DICOM images belonging to two radiopharmaceutical classes, **DOTATOC** and **PSMA**. The cross-validation evaluation reported in the thesis covers 5,823 samples (2,321 DOTATOC and 3,502 PSMA). The data is not distributed with this repository; see [`data/README.md`](../data/README.md) and [`docs/data_governance.md`](../docs/data_governance.md).

## 5. Methodology

### 5.1 DICOM preprocessing

Files are read with `pydicom`. Many files contain 3D volumes, so the slice with the highest summed intensity (pixels above a threshold of 30) inside the defined ROIs is selected. The slice is resized to 128 x 128 pixels. Pixel values are scaled using the number of stored bits (`BitsStored`, typically 12 or 16) to the range 0 to 255 so that intensities are comparable across files.

### 5.2 ROI features and metadata

Three organs are defined by fixed pixel-coordinate regions: liver, pancreas and kidney. For each ROI the pipeline computes the count of pixels above the threshold, the mean intensity, the standard deviation and the GLCM contrast (distance 1, angle 0, 256 grey levels). Metadata (radiopharmaceutical information, body part examined and modality) is extracted, with fallback values when a field is missing, and one-hot encoded.

### 5.3 Why a CNN

Bio-distribution images vary in intensity, location and pattern because of patient metabolism, injected dose, imaging time and scanner calibration. Non-targeted uptake can resemble disease signal, and noise and artefacts obscure features. Classical classifiers such as logistic regression, SVMs, random forests and k-nearest neighbours need hand-engineered texture or intensity descriptors. A CNN learns hierarchical features directly from pixels: early layers capture low-level patterns, middle layers capture shapes and boundaries, and deeper layers combine them into higher-level representations.

### 5.4 Model and training

The model is implemented with the TensorFlow Keras API using Conv2D (3 x 3 filters), MaxPooling2D, Flatten, Dense with Dropout, and a softmax output layer. Training uses an adaptive-moment (Adam) optimiser with categorical cross-entropy, a 70/30 train/test split, image augmentation (rotation up to 10 degrees, shifts and zoom up to 10%) and a 5% random label perturbation on the training set to encourage robustness. Details of the architectures are in [`docs/architecture.md`](../docs/architecture.md).

### 5.5 Web application

A Flask application lets a user upload a DICOM file. The application reads the file, prepares the image, runs the saved model and draws a labelled bounding box for the liver, pancreas and kidney regions with their summed pixel intensity. The results page lists organ values and metadata (modality, body part and patient sex).

## 6. Results

### 6.1 Classification performance

![Cross-validation accuracy](../visuals/cross_validation_accuracy.png)

Fold accuracies ranged from 90.21% to 92.79% with a mean of **91.46%**. The spread of about 2.6 percentage points indicates stable behaviour across data subsets.

| Class | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| DOTATOC | 1.00 | 0.79 | 0.88 | 2,321 |
| PSMA | 0.88 | 1.00 | 0.93 | 3,502 |
| Macro average | 0.94 | 0.89 | 0.91 | 5,823 |
| Weighted average | 0.93 | 0.91 | 0.91 | 5,823 |

DOTATOC predictions were always correct, but some DOTATOC scans were assigned to PSMA. PSMA scans were found almost without exception, at the cost of a lower PSMA precision. A fuller discussion is in [`model_evaluation_report.md`](model_evaluation_report.md).

### 6.2 Simulation study

The thesis includes a simulation phase in which virtual models were subjected to hypothetical radiopharmaceutical administration to predict spatial distribution and to identify unintended accumulation. Values were normalised relative to the target tissue, so the comparison does not depend on absolute dosimetry.

![Simulated relative uptake](../visuals/simulated_relative_uptake.png)

| Organ / tissue | Relative uptake | Interpretation |
|---|---|---|
| Target tissue | 100 | Primary purpose of localisation |
| Liver | 65 | Secondary metabolic processing |
| Kidneys | 48 | Clearance-related accumulation |
| Pancreas | 35 | Involvement of the immune system |
| Bone marrow | 25 | Potential haematological exposure |

Findings reported in the thesis:

- Uptake in the target tissue is high, but metabolic and clearance organs retain a substantial share.
- Higher lipophilicity broadens distribution into lipid-rich tissue such as the liver. Smaller molecules clear faster through the kidneys but raise renal accumulation, whereas larger molecules show more hepatic uptake. Strong plasma-protein binding prolongs circulation and raises uptake in secondary organs.
- In hypothetical scenarios, increased hydrophobicity lowered liver uptake but raised kidney accumulation; an altered targeting ligand increased specificity with slightly higher spleen uptake; an alternative radionuclide reduced bone-marrow exposure while preserving target uptake.

The simulation results are reported in the thesis and are not linked to real-time dosimetry or individual patients. The simulation tooling is not part of this repository.

## 7. Discussion

High target specificity does not remove off-target exposure: the clearance and metabolic pathways of a compound determine much of the dose to healthy organs. Combining a classification model with ROI-level visualisation gives a practical way to inspect these distributions, and the web interface makes that inspection available without programming. The cross-validated accuracy shows that radiopharmaceutical type can be recognised from image content with good stability across folds.

## 8. Limitations

The ROIs are fixed rectangles rather than segmented organs, the simulation is not tied to real-time dosimetry, and the deployed model is intentionally lightweight. These and other points, with proposed remedies, are listed in [`docs/limitations_and_future_work.md`](../docs/limitations_and_future_work.md).

## 9. Conclusion

The project delivers an end-to-end pipeline from DICOM preprocessing to CNN classification and web-based visualisation, evaluated with five-fold cross-validation at a mean accuracy of 91.46%. The simulation study supports the principle that optimising molecular properties, such as lipophilicity, size and binding, can reduce unwanted distribution. Future work should add organ segmentation, patient-level evaluation and clinically validated dosimetry (see the limitations document).

## 10. Acknowledgement

The authors thank their supervisor, Dr. Imran Khalil and Dr.Iftikhar Ahmad , for his guidance, and their families and friends for their support.

*Complete references and the full text are available in the project thesis.*
