# Limitations and Future Work

This project is an academic prototype. The table lists known limitations and the improvement each suggests.

| # | Area | Observation | Suggested improvement |
|---|---|---|---|
| 1 | Organ regions | Liver, pancreas and kidney are fixed rectangular regions, not segmented organs. Anatomy varies between patients and slices. | Use organ segmentation (for example a U-Net) so regions follow each patient's anatomy. |
| 2 | Preprocessing consistency | Training selects the slice with the strongest ROI signal and normalises with `BitsStored`. The web application uses the third-last slice and normalises by the image maximum, and its model input is not scaled to the 0 to 1 range used in training. | Share one preprocessing module between training and inference so both apply identical steps. |
| 3 | Model variants | The cross-validation experiments used a deeper CNN on 512 x 512 inputs. The shipped demo model is a single-convolution-block network on 128 x 128 inputs. | Retrain and re-evaluate the deployed architecture with the same cross-validation protocol, and report its metrics. |
| 4 | Class labels | The model has one output per class found in the data, and the application reports `Class N`. The class-to-name mapping is not stored with the model, and the results page does not display the predicted class. | Save the label encoder with the model, show the predicted radiopharmaceutical name and a confidence score. |
| 5 | Features not used by the model | ROI statistics and encoded metadata are computed, but the CNN receives only the image. ROI coordinates are defined for the original image size but applied after resizing to 128 x 128. | Fuse the ROI and metadata features with the CNN, and define ROI coordinates in the resized image space. |
| 6 | Evaluation protocol | Splits are made per image. Several slices or series from one patient can fall in both training and test sets, which can inflate accuracy. | Split by patient and report a confusion matrix, per-fold statistics and confidence intervals. |
| 7 | Class balance | DOTATOC recall (0.79) is lower than PSMA recall (1.00), and the PSMA class is larger. | Apply class weights, oversampling or collect more DOTATOC data. |
| 8 | Training setup | The training script runs for five epochs, perturbs 5% of training labels deliberately, and the data paths are set inside the script. | Add early stopping and a validation schedule, make paths configurable through arguments, and document the label-noise choice. |
| 9 | Simulation | The simulation results are normalised relative values and are not linked to real-time dosimetry or individual patients. The simulation tooling is not included here. | Validate against measured dosimetry (MIRD/OLINDA workflows) and publish the simulation configuration. |
| 10 | Application hardening | The app runs on Flask's development server with debug mode enabled, with no authentication or upload-size limits, and it stores uploads on disk. | Use a production server, authentication, input validation, file-size limits and automatic deletion of uploads. |
| 11 | Clinical use | The software has not been clinically validated. | Keep for research and education only; any clinical use would require validation and regulatory approval. |

## Roadmap

1. Unify preprocessing and re-evaluate the deployed model.
2. Add organ segmentation and use it for ROI measurements.
3. Evaluate with patient-level splits and a larger, multi-centre dataset.
4. Extend the interface with prediction names, confidence scores and exportable reports.
5. Integrate dosimetry calculations for absorbed-dose estimation.
