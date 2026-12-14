# Data

The imaging data used in this project is **not distributed** with the repository.

## Source
The data was taken from IRNUM Hospital,Peshawar under the Authorization of Principle Scientist Dr.Iftikhar Ahmad 

## Dataset description

- **Format:** DICOM (`.dcm`) nuclear-medicine and CT images.
- **Classes:** two radiopharmaceutical types, **DOTATOC** and **PSMA**.
- **Size reported in the thesis:** 5,823 samples evaluated in cross-validation (2,321 DOTATOC and 3,502 PSMA).
- **Content used by the code:** pixel data, plus the DICOM attributes `BitsStored`, `Modality`, `BodyPartExamined`, `PatientSex` and `RadiopharmaceuticalInformationSequence`.

## Expected layout for training

`training/main.py` reads one folder per class. Create the folders locally and set the `directories` list in `training/main.py` to their paths:

```
path/to/data/
├── DOTATOC/    # .dcm files for the DOTATOC class
└── PSMA/       # .dcm files for the PSMA class
```

If a file does not carry a radiopharmaceutical entry in its metadata, the script uses the **folder name** as the class label.

## Handling policy

- Keep DICOM files outside the repository, or inside `data/` (which is excluded by `.gitignore`).
- De-identify files before sharing them with anyone outside the approved research team.
- See [`docs/data_governance.md`](../docs/data_governance.md) for details.
