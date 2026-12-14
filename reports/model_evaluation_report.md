# Model Evaluation Report

## 1. Purpose

This report summarises how the classification model was evaluated and what the results indicate. The task is a two-class problem: identify whether a scan belongs to the **DOTATOC** or the **PSMA** radiopharmaceutical class.

## 2. Experimental setup

| Item | Description |
|---|---|
| Task | Binary classification (DOTATOC vs PSMA) |
| Input | Single 2D slice selected from each DICOM file, grey-scale, normalised |
| Validation | Five-fold cross-validation |
| Samples evaluated | 5,823 (DOTATOC 2,321; PSMA 3,502) |
| Experimental architecture | CNN with three convolution blocks (32, 64 and 128 filters, 3 x 3 kernels, each followed by 2 x 2 max-pooling), a 128-unit dense layer, dropout of 0.5 and a softmax output layer, on 512 x 512 x 1 inputs |

> The cross-validation experiments in the thesis used the three-block architecture above (thesis Figure 3). The lightweight model shipped for the web demo (`app/radiopharma_model.h5`, produced by `training/main.py`) uses 128 x 128 inputs and a single convolution block. The metrics below describe the experimental model. They should not be assumed to transfer unchanged to the deployed demo model.

## 3. Results

### 3.1 Cross-validation accuracy

| Fold | Accuracy |
|---|---|
| 1 | 90.21% |
| 2 | 91.16% |
| 3 | 92.79% |
| 4 | 90.72% |
| 5 | 92.44% |
| **Mean** | **91.46%** |

![Cross-validation accuracy](../visuals/cross_validation_accuracy.png)

The difference between the best and worst fold is about 2.6 percentage points. Performance is therefore consistent across subsets of the data, and there is no sign of strong over-fitting to any one partition.

### 3.2 Classification report

| Class | Precision | Recall | F1-score | Support |
|---|---|---|---|---|
| DOTATOC | 1.00 | 0.79 | 0.88 | 2,321 |
| PSMA | 0.88 | 1.00 | 0.93 | 3,502 |
| Accuracy | | | 0.91 | 5,823 |
| Macro average | 0.94 | 0.89 | 0.91 | 5,823 |
| Weighted average | 0.93 | 0.91 | 0.91 | 5,823 |

![Per-class metrics](../visuals/per_class_metrics.png)

## 4. Interpretation

- **DOTATOC:** precision of 1.00 means that every scan predicted as DOTATOC was DOTATOC. A recall of 0.79 means that roughly one in five DOTATOC scans was missed.
- **PSMA:** recall of 1.00 means that PSMA scans were detected almost without exception. A precision of 0.88 follows from the missed DOTATOC scans being assigned to PSMA. With the reported support, this corresponds to roughly 490 DOTATOC samples predicted as PSMA, an estimate derived from the rounded recall value.
- **Balance:** macro and weighted F1-scores are both 0.91. The model favours the larger PSMA class slightly, which is consistent with the class sizes (3,502 vs 2,321).

## 5. Recommendations

1. Address the DOTATOC recall gap with class weighting, oversampling or additional DOTATOC data.
2. Report a confusion matrix alongside precision and recall for each fold.
3. Split folds by patient so that slices from the same patient never appear in both training and test sets.
4. Re-evaluate the deployed lightweight model with the same protocol and report its metrics separately.
5. Add confidence intervals or per-fold standard deviation to support comparison with future models.
