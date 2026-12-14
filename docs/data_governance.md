# Data Governance

## Why this matters

Medical images stored as DICOM files carry a header with many attributes. Depending on how a file was exported, these can include patient name, identifier, birth date, study dates and the name of the institution. Images may also contain identifying information in the pixels. Publishing such files, even by accident, can breach patient privacy and institutional or legal requirements.

## Rules for this repository

1. **No imaging data is committed.** DICOM files (`*.dcm`) and the `data/` folder contents are excluded by `.gitignore`.
2. **No derived patient images are committed.** The `app/uploads/` and `app/static/annotated/` folders are excluded, because annotated outputs are produced from patient scans.
3. **Figures in this repository** are charts generated from aggregate results and a screenshot of the empty upload page. They contain no patient data.
4. **Check before every commit.** Run `git status` and confirm that no `.dcm` files or scan images are staged.

## Recommendations for anyone reusing this code

- Obtain the ethical approval and data-use permissions required by your institution before working with clinical images.
- De-identify files before sharing them. For example, with `pydicom` you can blank patient attributes and remove private tags.
- Treat the web application as handling sensitive data: it stores every uploaded file in `app/uploads/`. Delete uploads after use and do not expose the development server to a network.
- Do not use the application with real patient data on a shared or public server.
- When adding example screenshots to this repository, use only synthetic or properly de-identified images that you are permitted to publish.
