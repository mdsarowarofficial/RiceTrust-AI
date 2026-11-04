# RiceTrust AI - results summary (all numbers from reports/results/)

Data: D1 riceClassification.csv, 18,185 rows, 10 features, no missing/duplicates. Class 1 (Jasmine) 54.9%, class 0 (Gonen) 45.1%.
Split 60/20/20 stratified (seed 42): train 10,911 / Val-A 1,818 / Val-B 1,819 / test 3,637.

## RQ1 Model comparison (5-fold CV on train, mean +- std)
All six models land at 98.85-98.95% accuracy; differences are within one std, so no model is clearly better.
XGBoost has the best ROC-AUC (0.9992) and was kept as the main model; Logistic Regression is the simple baseline.
See `model_comparison.csv`.

## RQ2 Calibration (Val-B)
Brier 0.01091 raw -> 0.01057 Platt; ECE 0.00818 -> 0.00705. The raw model was already well calibrated, so gains are small.
On the test set: Brier 0.00855 -> 0.00851, ECE 0.0047 -> 0.0033.

## RQ3 Conformal / selective prediction
Mean coverage over 200 random Val-B splits matches the target (alpha 0.05: 0.951, alpha 0.10: 0.901).
A single split can miss the target by 3-4 points (min 0.857 at alpha 0.10), so do not read one split as a failure.
At alpha 0.05 sets are never {both classes} (empty sets instead), so alpha = 0.01 was chosen for the final rule.
Test: coverage 0.993, 0.7% both-class sets.

## RQ4 OOD
Synthetic only: column-shuffled grains AUROC 0.87 (0% flagged at the 99th-percentile threshold - weak);
all features x1.5 AUROC 0.99 (60% flagged). This does NOT show real unseen-variety detection; see the D2 section below.

## RQ5 SHAP
Mean |SHAP| ranking: MinorAxisLength (3.99), Roundness, ConvexArea, Area, Eccentricity. EquivDiameter and AspectRation get 0 for XGBoost
(redundant with other features, not "unimportant" in general).

## RQ6 Robustness (Val-B; test numbers in final_test_results.json)
Gaussian noise: stable to 2% (flip rate <1%), 10% noise -> accuracy 0.936, flip 6.4%.
Camera scale is the real weakness: x0.9 -> 0.945 acc, x1.1 -> 0.848 acc (flip rate 15%). The model is sensitive to absolute size, not just shape.
The decision rule barely reacts to this (Unknown rate 0.2% at x1.1), so the system is NOT protected against a camera-distance shift.
A scale-free-feature model (Eccentricity, Roundness, AspectRation, Extent) is the natural fix and has not been tried.

## RQ7 Minimal features
1 feature (MinorAxisLength) gives 98.4% CV (LR) vs 98.85% with all 10; 2 features reach ~98.7-98.8%.

## Final test set (evaluated once, notebook 12)
Forced accuracy 98.98%, F1 0.9907, ROC-AUC 0.9987. With the decision rule the system answers 98.4% of samples at 99.27% accuracy;
24 are "Needs Inspection", 33 "Unknown" (0.9% in-distribution OOD flag rate, as designed).

## Limitations
Two classes, easy dataset, measurement process unknown, no adulteration labels, real unseen varieties not yet tested,
camera-scale sensitivity, class names 0/1 -> Gonen/Jasmine inferred from class counts (verify).

## RQ4 with real unseen varieties (D2, notebooks 10-11; 1,500 images/variety, OpenCV features, thresholds from D1 Val-B)
Deployed 10-feature system (share of grains per decision; see `cross_dataset_full_model.csv`):
Basmati -> Jasmine 98.5%, Unknown 0.8%; Ipsala -> Gonen 100%, Unknown 0%; Arborio -> Gonen 95.3%, Unknown 0%; Karacadag -> Gonen 92.1%, Unknown 5.1%.
So the system does NOT reliably answer "Unknown" for real unseen varieties, although OOD AUROC is 0.86-0.98: the 99th-percentile threshold is too strict for them.
D2 Jasmine (a different measurement source of a known class): 80.3% Jasmine, 15.1% Gonen, 3.9% Needs Inspection, 0.7% Unknown.
D1 vs D2 Jasmine: medians within about 12%, but KS statistics 0.2-0.76 (Roundness 0.76), so the two sources differ (`d1_vs_d2_jasmine.csv`).
Scale-free model (Eccentricity, Roundness, AspectRation, Extent; D1 Val-B accuracy 0.956; `cross_dataset_scale_free.csv`):
D2 Jasmine recognised as Jasmine 99.7%; OOD flag rate Basmati 94.7%, Karacadag 90.6%, but Arborio 3.1% and Ipsala 0% (shapes resemble Gonen).
The app's Predict page shows this shape check next to the main decision. Limits: single image source, OpenCV measurement differs from D1's, "Unknown" is not adulteration.
