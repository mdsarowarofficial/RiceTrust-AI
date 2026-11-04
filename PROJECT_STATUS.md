# RiceTrust AI - Project Status (updated 2026-11-04)

Plan source: `RiceTrust_AI_Complete_Guide.pdf`. Say "continue" to resume from the TODO list below.

## Done
- Notebooks 00-12 executed with saved outputs (test set used only in nb 12).
- `src/`: config, data, models, reliability, ood, explain, robustness, evaluation, pipeline, **image_features** (OpenCV).
- Streamlit app: Home, Predict (demo samples incl. real D2 Basmati + scale-free shape check), Batch CSV, Results (incl. D2 tables), Robustness Lab. All pages smoke-tested; 5 tests pass.
- D2: 1,500 images per variety (seed 42) in `data/external/images/`; features in `data/external/d2_features.csv`; `models/scale_free.joblib`.
- Results: `reports/results/` (cross_dataset_full_model.csv, cross_dataset_scale_free.csv, d1_vs_d2_jasmine.csv, ...), `reports/RESULTS_SUMMARY.md`.

## Key findings (be honest in report and viva)
- Final test: accuracy 98.98%, F1 0.9907, ROC-AUC 0.9987; system answers 98.4% of samples at 99.27% accuracy.
- Camera scale x1.1 drops accuracy to 0.848; decision rule barely reacts.
- Real unseen varieties: 10-feature system rarely says Unknown (Basmati -> Jasmine 98.5%, Ipsala -> Gonen 100%).
- Scale-free model: D2 Jasmine 99.7% correct; flags Basmati 94.7%, Karacadag 90.6%, but not Arborio 3.1% / Ipsala 0%.
- D1 vs D2 Jasmine distributions differ (KS 0.2-0.76), OpenCV measurement is not identical to D1's.

## TODO (suggested order)
1. ~~Final report~~ DONE draft: `reports/FINAL_REPORT.md` (fill names, screenshots, verify references, SHAP wrong/borderline sentence).
2. Slides: proposal (5 slides) and final (14 slides, 12-15 min) in `presentation/`.
3. Photo Analyzer page (stretch) using `src/image_features.py`.
4. Demo backup video (screen recording), rehearse demo twice, viva Q&A practice (guide Section 14).
5. `versions.txt` (library versions), init git and push to GitHub (folder is not a git repo yet).
6. Final checklist (guide Section 16).

## Rules
Seed 42; thresholds from validation only; no "world first" or adulteration claims; every number from `reports/results/`.

## Run
```
pip install -r requirements.txt
python -m pytest tests -q
streamlit run app/app.py
```
(`opencv-python-headless` is needed for notebook 10 and `src/image_features.py`; add it to requirements.txt if missing.)
