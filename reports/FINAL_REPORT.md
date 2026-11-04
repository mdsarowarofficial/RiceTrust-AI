# RiceTrust AI: An Explainable, Uncertainty-Aware and Robust Tabular AI System for Rice Variety Verification

AI Lab Project - 5-member team - November 2026  
Team members: [fill in names and IDs] - Course: [fill in] - Instructor: [fill in]

> Every number in this report comes from `reports/results/` (CSV/JSON files produced by notebooks 01-12). The test set was used once, in notebook 12. Figures are in `reports/figures/`.

---

## 1. Introduction

Rice is sold under many variety names, and a buyer usually cannot tell varieties apart by eye. A classifier that reads grain measurements can help, but accuracy alone is not enough for a real checking tool. A model that is 99% accurate still has to answer three more questions: why did it answer this way, how sure is it (and is that number honest), and what does it do with a grain it has never seen?

This project builds **RiceTrust AI**, a tabular system that looks at 10 shape measurements of one rice grain and answers *Jasmine*, *Gonen*, *Needs Inspection* or *Unknown*. Around the classifier we add five trust layers: SHAP explanation, probability calibration, conformal prediction (abstain when unsure), out-of-distribution (OOD) detection, and a controlled robustness test. We also test the system on four rice varieties it was never trained on (Basmati, Arborio, Ipsala, Karacadag), using image data, to check whether it really says "Unknown".

## 2. Problem Statement and Objectives

**Problem.** Standard classifiers on the Jasmine/Gonen data reach about 99% accuracy easily, so accuracy does not separate good work from average work. What is missing is a system that knows when it should not answer.

**Research questions**

| RQ | Question |
|---|---|
| RQ1 | Which model family works best on D1, and do the differences matter? |
| RQ2 | Is the model's probability trustworthy, and does calibration help? |
| RQ3 | Can conformal prediction give a guaranteed coverage and let the system abstain? |
| RQ4 | Can the system detect samples from varieties it has not seen? |
| RQ5 | Which features drive the decision (SHAP)? |
| RQ6 | How stable is the answer under measurement noise and camera-scale change? |
| RQ7 | How few features are enough? |

**Scope: what we do not do.** We do not claim "world first". We do not detect adulteration, freshness or quality, because the data has no such labels. We do not claim to work on Bangladeshi rice varieties, because we have no data for them.

## 3. Literature Review

*Citations below are from the authors' background knowledge and must be checked against the original papers (title, year, venue, numbers) before submission.*

**Rice classification.** Cinar and Koklu (2019) classified Jasmine-like and Gonen-like rice with morphological features and several classical models, and Koklu, Cinar and Taspinar (2021) classified five varieties (Arborio, Basmati, Ipsala, Jasmine, Karacadag) from images with CNNs and feature-based models. These works report high accuracy, which matches our finding that D1 is an easy dataset. They do not study uncertainty or unseen varieties.

**Explainability.** Lundberg and Lee (2017) introduced SHAP, which assigns each feature a contribution to a single prediction; Lundberg et al. (2020) gave a fast exact version for tree models. We use TreeSHAP for the XGBoost model.

**Calibration.** Platt (1999) and Zadrozny and Elkan (2002) proposed sigmoid and isotonic calibration. Guo et al. (2017) showed that modern models are often over-confident and popularised expected calibration error (ECE). Niculescu-Mizil and Caruana (2005) compared calibration methods for boosted trees and others.

**Conformal prediction.** Vovk, Gammerman and Shafer (2005) developed conformal prediction; Angelopoulos and Bates (2021) give a gentle introduction to the split (inductive) version we use, with a marginal coverage guarantee under exchangeability.

**Out-of-distribution detection.** Liu, Ting and Zhou (2008) proposed Isolation Forest, which scores a point by how quickly random splits isolate it. Hendrycks and Gimpel (2017) is the usual baseline for detecting OOD inputs from model confidence. Ovadia et al. (2019) showed that predictive uncertainty degrades under dataset shift.

**Gradient boosting.** Chen and Guestrin (2016) is the XGBoost paper.

**Gap.** Rice work in the literature focuses on accuracy, mostly with image CNNs. We combine calibration, conformal abstention, OOD detection and robustness testing in one tabular rice system, and we evaluate it on real unseen varieties, reporting where it fails.

## 4. Dataset

**D1 - Rice Type Classification (Kaggle, `mssmartypants/rice-type-classification`).** File `riceClassification.csv`, 18,185 rows, 12 columns: `id`, `Class` and 10 numeric features (Area, MajorAxisLength, MinorAxisLength, Eccentricity, ConvexArea, EquivDiameter, Extent, Perimeter, Roundness, AspectRation - the spelling "AspectRation" is the original). Checks (notebook 01): no missing values, no duplicate rows (excluding id), no non-positive Area, Eccentricity inside [0, 1]. Class 1 has 9,985 rows (54.9%) and class 0 has 8,200 (45.1%). The dataset page lists Jasmine = 9,985 and Gonen = 8,200, so we map 1 = Jasmine and 0 = Gonen; this is inferred from counts and should be confirmed. The way the measurements were taken is not documented.

**D2 - Rice Image Dataset (Koklu, Kaggle `muratkokludataset/rice-image-dataset`).** 75,000 images, five varieties (15,000 each). We sampled 1,500 images per variety (seed 42) and extracted the same 10 shape features with OpenCV (`src/image_features.py`, segmentation checked in `d2_segmentation_check.png`). Basmati, Arborio, Ipsala and Karacadag are used as unseen varieties; D2 Jasmine is used as a different measurement source of a known class.

**Split.** Stratified 60/20/20, seed 42: train 10,911, Val-A 1,818, Val-B 1,819, test 3,637. Val-A fits the calibrator; Val-B fits the conformal threshold and the OOD threshold; the test set is touched only in notebook 12.

## 5. Exploratory Data Analysis

Figures: `eda_class_balance.png`, `eda_histograms.png`, `eda_boxplots.png`, `eda_correlation.png`.

- Classes are mildly imbalanced (54.9% / 45.1%), so we use stratified splits and report F1 as well as accuracy.
- Several features are strongly related (Area, ConvexArea and EquivDiameter are all size measures; MajorAxisLength, Eccentricity and AspectRation are all elongation measures). This explains why SHAP gives zero weight to some of them (section 10).
- The two classes differ clearly in grain width and roundness, which is why a very simple model already reaches about 98.4% (RQ7).

![Figure 5.1 Class balance of D1.](figures/eda_class_balance.png)

*Figure 5.1 Class balance of D1.*

![Figure 5.2 Feature histograms by class.](figures/eda_histograms.png)

*Figure 5.2 Feature histograms by class.*

## 6. Methodology

**Pipeline** (`src/pipeline.py`, class `TrustPipeline`):

1. Validate input (all 10 columns present, numeric, Area > 0).
2. XGBoost gives a raw probability of class 1 (Jasmine).
3. A Platt calibrator (fit on Val-A) turns it into a calibrated probability.
4. Split conformal prediction (fit on Val-B, alpha = 0.01) produces a prediction set: {Gonen}, {Jasmine}, {both} or empty. The score is 1 minus the probability of the true class.
5. An Isolation Forest (300 trees, on standardised features, fit on train) scores how unusual the sample is; the threshold is the 99th percentile of Val-B scores.
6. Decision rule, in this order: OOD flag -> **Unknown**; empty set -> **Unknown**; both classes in the set -> **Needs Inspection**; single class -> that variety.

Seed 42 everywhere. Thresholds are set on validation data only.

## 7. Model Development

Six model families were compared with 5-fold stratified CV on the training set: Logistic Regression, KNN, SVM, Random Forest, XGBoost and an MLP (scaling inside the pipeline so CV folds do not leak). Random Forest and XGBoost were tuned with randomised search; the chosen XGBoost settings are n_estimators 150, max_depth 4, learning_rate 0.1, subsample 0.8 (`best_model.json`). XGBoost was kept as the main model because it has the best ROC-AUC and is fast (0.7 s to train); the accuracy differences between models are not meaningful (section 9, RQ1). Logistic Regression is kept as the simple baseline.

## 8. Experimental Setup

- Metrics: accuracy, F1, ROC-AUC; Brier score and ECE (10 bins) for calibration; coverage and set size for conformal; AUROC and flag rate for OOD; flip rate (share of predictions that change) for robustness.
- Seed 42; 5-fold CV; test set used once.
- Software: Python 3.12.10, numpy 2.5.4, pandas 3.1.0, scikit-learn 1.9.1, xgboost 3.4.1, shap 0.54.1, streamlit 1.66.1, opencv-python-headless 5.0.0.93 (see `requirements.txt`).
- Hardware: AMD 12-thread laptop CPU, Windows 11; no GPU needed.

## 9. Results

### RQ1 - Model comparison (5-fold CV, train set)

| Model | Accuracy | F1 | ROC-AUC |
|---|---|---|---|
| XGBoost | 0.9885 +- 0.0007 | 0.9895 | 0.9992 +- 0.0002 |
| Random Forest | 0.9886 +- 0.0016 | 0.9897 | 0.9991 |
| MLP | 0.9894 +- 0.0005 | 0.9903 | 0.9991 |
| Logistic Regression | 0.9885 +- 0.0015 | 0.9896 | 0.9986 |
| SVM | 0.9895 +- 0.0018 | 0.9904 | 0.9985 |
| KNN | 0.9888 +- 0.0014 | 0.9898 | 0.9975 |

All six models lie between 98.85% and 98.95%, within about one standard deviation of each other. **No model is clearly better**; the task is easy. (`model_comparison.png`)

![Figure 9.1 Cross-validated accuracy of the six models.](figures/model_comparison.png)

*Figure 9.1 Cross-validated accuracy of the six models.*

### RQ2 - Calibration (Val-B)

| Method | Brier | ECE |
|---|---|---|
| Raw XGBoost | 0.01091 | 0.00818 |
| Platt | 0.01057 | 0.00705 |
| Isotonic | 0.01128 | 0.00664 |

The raw model was already well calibrated; Platt gives a small gain (isotonic has lower ECE but a worse Brier score, so we chose Platt). On the test set: Brier 0.00855 -> 0.00851, ECE 0.0047 -> 0.0033. (`reliability_diagram.png`)

![Figure 9.2 Reliability diagram on Val-B.](figures/reliability_diagram.png)

*Figure 9.2 Reliability diagram on Val-B.*

### RQ3 - Conformal prediction and selective prediction (Val-B, 200 random splits)

| alpha | Target coverage | Mean coverage | Min coverage | Both-class sets | Empty sets |
|---|---|---|---|---|---|
| 0.01 | 0.99 | 0.9913 | 0.9791 | 1.29% | 0% |
| 0.05 | 0.95 | 0.9508 | 0.9176 | 0% | 4.69% |
| 0.10 | 0.90 | 0.9009 | 0.8571 | 0% | 9.76% |

Average coverage matches the target. A single split can miss it by 3-4 points (minimum 0.857 at alpha 0.10), so one split should not be read as a failure of the guarantee, which is marginal and holds on average. At alpha 0.05 and 0.10 the model is so confident that sets are empty rather than containing both classes, which would give "Unknown" instead of "Needs Inspection". We therefore chose **alpha = 0.01**. On the test set: coverage 0.993, 0.7% both-class sets. (`coverage_error_curve.png`, `selective_valB.csv`)

![Figure 9.3 Selective prediction: error against coverage.](figures/coverage_error_curve.png)

*Figure 9.3 Selective prediction: error against coverage.*

### RQ4 - OOD detection

*Synthetic (D1 only, `ood_synthetic.csv`).* Column-shuffled grains: AUROC 0.87 but 0% flagged at the 99th-percentile threshold (weak). All features x1.5: AUROC 0.99, 60% flagged. This does not show detection of real unseen varieties.

*Real unseen varieties (D2, `cross_dataset_full_model.csv`).* Share of grains per decision, full 10-feature system:

| Variety | Gonen | Jasmine | Needs Insp. | Unknown | OOD AUROC |
|---|---|---|---|---|---|
| Basmati | 0.3% | **98.5%** | 0.4% | 0.8% | 0.978 |
| Arborio | **95.3%** | 2.2% | 2.5% | 0% | 0.856 |
| Ipsala | **100%** | 0% | 0% | 0% | 0.979 |
| Karacadag | **92.1%** | 0.6% | 2.3% | 5.1% | 0.980 |
| Jasmine (D2) | 15.1% | 80.3% | 3.9% | 0.7% | 0.813 |

**The deployed system does not reliably say "Unknown" for real unseen varieties.** The OOD scores separate them well (AUROC 0.86-0.98), but the 99th-percentile threshold is far too strict, so almost nothing is flagged. Also, D2 Jasmine, a known class measured from images, is recognised as Jasmine only 80.3% of the time, because the two data sources differ (largest difference: Roundness, KS statistic 0.76; `d1_vs_d2_jasmine.csv`).

*Scale-free shape model (Eccentricity, Roundness, AspectRation, Extent; `cross_dataset_scale_free.csv`).* Accuracy on D1 Val-B drops to 0.956, but D2 Jasmine is recognised as Jasmine 99.7% of the time, and the shape-based OOD check flags Basmati 94.7% and Karacadag 90.6%. It does **not** flag Arborio (3.1%) or Ipsala (0%), whose shapes resemble Gonen. So shape alone catches some unseen varieties and misses others. The app shows this check next to the main decision. (`cross_dataset_ood.png`)

![Figure 9.4 OOD scores on D2 varieties.](figures/cross_dataset_ood.png)

*Figure 9.4 OOD scores on D2 varieties.*

### RQ5 - Feature importance (SHAP)

Mean absolute SHAP: MinorAxisLength 3.99, Roundness 1.49, ConvexArea 1.19, Area 0.81, Eccentricity 0.55, MajorAxisLength 0.32, Perimeter 0.23, Extent 0.21, EquivDiameter 0, AspectRation 0. The two zeros mean XGBoost found them redundant given other features, not that they are unimportant in general. Individual waterfall plots for a correct, a wrong and a borderline sample are in `shap_waterfall_*.png`; the beeswarm is `shap_beeswarm.png`.

![Figure 9.5 SHAP beeswarm (global importance).](figures/shap_beeswarm.png)

*Figure 9.5 SHAP beeswarm (global importance).*

### RQ6 - Robustness (Val-B)

| Condition | Accuracy | Flip rate |
|---|---|---|
| Clean | 0.9846 | 0 |
| Gaussian noise 1% | 0.9868 | 0.0066 |
| Gaussian noise 2% | 0.9890 | 0.0066 |
| Gaussian noise 5% | 0.9797 | 0.0181 |
| Gaussian noise 10% | 0.9362 | 0.066 |
| Scale x0.9 | 0.9302 | 0.0709 |
| Scale x0.95 | 0.9736 | 0.022 |
| Scale x1.05 | 0.9582 | 0.0374 |
| Scale x1.1 | 0.8494 | 0.1484 |

The model is stable to small random noise (up to 2%). **Camera scale is the real weakness**: a 10% size change cuts accuracy to 0.85, because the model relies on absolute size, not only on shape. The decision rule barely reacts: on the test set the Unknown rate at x1.1 is 0.2%. So the system is not protected against a change of camera distance. (`robustness_curves.png`; test-set numbers in `final_test_results.json`)

![Figure 9.6 Accuracy and flip rate under noise and camera scale.](figures/robustness_curves.png)

*Figure 9.6 Accuracy and flip rate under noise and camera scale.*

### RQ7 - Minimal features (5-fold CV, features added in SHAP order)

One feature (MinorAxisLength) gives 98.41% with Logistic Regression and 98.37% with XGBoost, against 98.85% and 98.83% with all ten. Two features (adding Roundness) reach 98.65% (LR) and 98.82% (XGBoost). A cheap two-measurement device would lose under half a percentage point. (`feature_subsets.png`)

![Figure 9.7 Accuracy against number of features.](figures/feature_subsets.png)

*Figure 9.7 Accuracy against number of features.*

### Final test set (notebook 12, evaluated once)

| Metric | Value |
|---|---|
| Forced accuracy / F1 / ROC-AUC | 98.98% / 0.9907 / 0.9987 |
| Share of samples answered | 98.4% |
| Accuracy on answered samples | 99.27% |
| "Needs Inspection" | 24 |
| "Unknown" | 33 (0.9% in-distribution flag rate, as designed) |

Abstaining on 1.6% of samples raises accuracy from 98.98% to 99.27%: a small but real benefit.

### Photo-in variety detector (notebook 13)

To answer "give a rice photo, get the variety and information" in a notebook, `notebooks/13_rice_detector_demo.ipynb` trains a 5-variety detector (Arborio, Basmati, Ipsala, Jasmine, Karacadag) on the D2 grain measurements, using the same split rules (60/20/20, seed 42; thresholds from validation; test used once). Four model families were compared with 5-fold CV on the training split: KNN 0.972, Random Forest 0.972, XGBoost 0.970 and Logistic Regression 0.965 accuracy, all within about one standard deviation, so Random Forest was chosen for its probabilities and simplicity, not because it is clearly best (`variety5_cv.csv`).

On the held-out test split (1,500 grains) the detector reaches 97.87% forced accuracy. With the trust layer ("Not sure" below a confidence threshold of 0.80 chosen on validation, plus "Unknown" from an Isolation Forest) it answers 95.0% of grains at 99.30% accuracy (`variety5_results.json`, `variety5_confusion.png`). A shape-only mode that ignores absolute size (for photos from other cameras) reaches 86.73% forced accuracy, and answers 71.1% of grains at 95.0% accuracy.

`analyze_photo()` segments the grains in a photo with OpenCV, skips blobs that look like touching grains, classifies each grain, and prints the variety, the share of grains that agree, the confidence, measured grain statistics, and short background text. On five photos built from held-out test images (6 grains each) the verdict was correct for all five varieties (`variety5_photo_demo.csv`). The background text is general knowledge written for this report, not dataset content, and should be checked before citing.

**Unseen variety, again.** Leaving one variety out and training on the other four, the share of the unseen variety that the system refused to name was 0% for Arborio, 24% for Karacadag, 72% for Jasmine, 82% for Basmati and 99% for Ipsala (`variety5_leave_one_out.csv`). Arborio was always confidently named as a known variety. So this detector, like the Jasmine-vs-Gonen system, cannot be trusted to flag every unseen variety.

## 10. Explainability and Reliability in Depth

**Explanation.** TreeSHAP shows which measurements pushed a prediction toward Jasmine or Gonen. Grain width (MinorAxisLength) dominates; roundness and area-type features come next. In the wrong-prediction example (true class Jasmine, P(Jasmine) = 0.185) Eccentricity, ConvexArea and Extent all push toward Gonen, so the grain simply looks like a Gonen grain in several measurements; the error is a hard sample, not a bug. In the borderline example (true class Gonen, P(Jasmine) = 0.522) large positive and negative contributions (Area +0.62 against ConvexArea -0.56) nearly cancel, which is exactly the situation where the system should answer "Needs Inspection" rather than guess. Because Area and ConvexArea are almost the same measurement, such opposite contributions are an artefact of correlated features and should not be over-interpreted.

**Calibration.** The reliability diagram stays close to the diagonal both before and after Platt scaling. We report the improvement honestly as small.

**Conformal.** The guarantee is marginal (on average over random calibration sets), not per grain and not under distribution shift. This is why D2 results matter: coverage is only guaranteed for data like D1.

**OOD.** Isolation Forest is trained on D1 only. Its threshold was set from in-distribution data, so by construction it flags about 1% of normal samples; it was never tuned to catch specific unseen varieties. The D2 experiment shows this choice is too conservative for real varieties. A lower-quantile threshold would flag more unseen grains but also more genuine ones; we did not tune this on D2, to avoid leaking evaluation data into the design.

## 11. Application

Streamlit app (`streamlit run app/app.py`):

- **Home** - project summary and the decision rule.
- **Predict** - sliders or demo samples (normal Jasmine, normal Gonen, borderline, real D2 Basmati); shows decision, calibrated probability, conformal set, OOD score, SHAP waterfall, and the scale-free shape check.
- **Batch CSV** - upload a CSV, column check, decision per row, summary counts, download.
- **Results** - model comparison, reliability, coverage curve, OOD and D2 tables.
- **Robustness Lab** - choose noise or scale and see accuracy and flip rate live.
- **Photo Analyzer** - grain photo to per-grain decisions (experimental).

The app has a dark theme with custom SVG icons and interactive Plotly charts. Twenty automated tests pass (`python -m pytest tests -q`), covering page loading, demo grains, invalid input and the touching-grain guard; the pages were also exercised in Chrome (uploads, sliders, tabs, a 390 px mobile layout).

![Home page: headline results and the decision pipeline](screenshots/01_home.jpg)

*Figure 11.1 Home page.*

![Predict page: decision card, calibrated probability gauge and chips](screenshots/02_predict_jasmine.jpg)

*Figure 11.2 Predict page for a normal Jasmine grain.*

![Predict page for a real Basmati grain: still labelled Jasmine, but the shape check warns](screenshots/03_predict_basmati_warning.jpg)

*Figure 11.3 A real unseen variety (Basmati). The main model answers Jasmine, and only the scale-free shape check raises a warning. This is the RQ4 limitation shown live.*

![Results page, RQ4 tab](screenshots/04_results_rq4.jpg)

*Figure 11.4 Results page, unseen varieties.*

![Robustness Lab at camera scale 1.10: accuracy 0.849](screenshots/05_robustness_lab.jpg)

*Figure 11.5 Robustness Lab at scale 1.10: accuracy 0.849, flip rate 0.148.*

![Photo Analyzer with 12 grains outlined and classified](screenshots/06_photo_analyzer.jpg)

*Figure 11.6 Photo Analyzer on a 12-grain photo built from real D2 Jasmine images.*

![Batch CSV results for 200 validation grains](screenshots/07_batch_csv.jpg)

*Figure 11.7 Batch CSV: 200 validation grains (98 Jasmine, 101 Gonen, 1 Unknown).* **Photo Analyzer** (experimental): upload a photo of separated grains; each grain is segmented with OpenCV, measured in pixels and given a decision, with per-decision percentages and a CSV download. Tested in the browser with a tiled photo of 12 real D2 Basmati grains: all 12 were labelled Jasmine by the main model, and the shape check flagged all 12, which reproduces the RQ4 finding. Blobs that look like two or more touching grains (low solidity, or area above 1.6 times the 25th-percentile area) are skipped and reported, because a merged blob would otherwise be classified as one oversized grain. On synthetic touching-grain photos built from real D2 images this guard caught the one merged blob in a partly touching photo and 2 of the 3 merged blobs in a fully merged photo, with no false alarms on 12-grain clean photos (the third merged blob was still labelled Unknown by the main system); it is a heuristic, not a segmentation fix. Measurements are in pixels, so results depend on camera distance.

## 12. Limitations and Future Work

1. **Easy dataset, two classes (for the main system); the photo detector covers 5 varieties from a single lab-style image source.** High accuracy is expected and is not evidence of a better method (RQ1).
2. **Unknown measurement process.** We do not know how D1 features were measured, and OpenCV measurements on D2 differ from them (KS up to 0.76), so cross-dataset results mix variety effects with measurement effects.
3. **Unseen-variety detection is incomplete.** The deployed system answers confidently on Basmati (as Jasmine) and Ipsala (as Gonen). The scale-free check helps for Basmati and Karacadag only.
4. **Camera-scale sensitivity** (accuracy 0.85 at x1.1) and a decision rule that does not react to it.
5. **No adulteration, freshness or quality labels.** "Unknown" means "unlike the training data", not "adulterated".
6. **Class names inferred** from class counts.
7. **No Bangladeshi varieties.** Collecting local data is the most useful next step.

**Future work:** train on measurements taken consistently with the deployment device; add scale normalisation using a reference object in the photo; tune the OOD threshold with a few labelled examples of other varieties; combine the scale-free and full OOD detectors; add more classes; make the Photo Analyzer robust to touching grains and lighting, and calibrate pixel scale with a reference object.

## 13. Conclusion

We built a tabular rice-variety system that explains, calibrates, abstains, flags unusual inputs and is stress-tested. On the held-out test set it reaches 98.98% accuracy, and 99.27% on the 98.4% of samples it answers. The main lessons: (1) accuracy on this dataset does not separate models; (2) calibration and conformal prediction work as designed, with modest gains because the base model is already well calibrated; (3) the system is robust to small noise but not to a camera-scale shift; and (4) testing on real unseen varieties showed that a 99th-percentile Isolation Forest does not make the system say "Unknown" for Basmati or Ipsala. Finding and reporting this limit is the most useful result of the project, and it points directly to the next steps.

---

## References (verify every entry before submission)

1. Cinar, I. and Koklu, M. (2019). Classification of rice varieties using artificial intelligence methods. *International Journal of Intelligent Systems and Applications in Engineering*, 7(3).
2. Koklu, M., Cinar, I. and Taspinar, Y. S. (2021). Classification of rice varieties with deep learning methods. *Computers and Electronics in Agriculture*, 187.
3. Lundberg, S. and Lee, S.-I. (2017). A unified approach to interpreting model predictions. *NeurIPS*.
4. Lundberg, S. et al. (2020). From local explanations to global understanding with explainable AI for trees. *Nature Machine Intelligence*, 2.
5. Platt, J. (1999). Probabilistic outputs for support vector machines. *Advances in Large Margin Classifiers*.
6. Zadrozny, B. and Elkan, C. (2002). Transforming classifier scores into accurate multiclass probability estimates. *KDD*.
7. Niculescu-Mizil, A. and Caruana, R. (2005). Predicting good probabilities with supervised learning. *ICML*.
8. Guo, C., Pleiss, G., Sun, Y. and Weinberger, K. (2017). On calibration of modern neural networks. *ICML*.
9. Vovk, V., Gammerman, A. and Shafer, G. (2005). *Algorithmic Learning in a Random World*. Springer.
10. Angelopoulos, A. and Bates, S. (2021). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. arXiv:2107.07511.
11. Liu, F. T., Ting, K. M. and Zhou, Z.-H. (2008). Isolation Forest. *ICDM*.
12. Hendrycks, D. and Gimpel, K. (2017). A baseline for detecting misclassified and out-of-distribution examples in neural networks. *ICLR*.
13. Ovadia, Y. et al. (2019). Can you trust your model's uncertainty? Evaluating predictive uncertainty under dataset shift. *NeurIPS*.
14. Chen, T. and Guestrin, C. (2016). XGBoost: a scalable tree boosting system. *KDD*.

Datasets: Kaggle `mssmartypants/rice-type-classification`; Kaggle `muratkokludataset/rice-image-dataset`.

## Appendix

- Code: `src/`, `notebooks/00-12`, `app/`, `tests/`. Repository link: [add after GitHub push].
- Result files: `reports/results/*.csv|json`; figures: `reports/figures/*.png`.
- Reproduce: `pip install -r requirements.txt`, then run notebooks 00-12 in order.
