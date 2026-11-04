# RiceTrust AI

An Explainable, Uncertainty-Aware and Robust Tabular AI System for Rice Variety Verification.

Predicts Jasmine vs Gonen from 10 grain measurements, explains why (SHAP), reports calibrated
confidence, abstains ("Needs Inspection" / "Unknown") when unsure or out-of-distribution, and
is stress-tested against measurement error.

## Setup
```bash
pip install -r requirements.txt
```
Notebook 00 also needs `pip install kagglehub` (and a Kaggle login). Run notebooks in order `notebooks/00` → `13` (13 = photo-in variety detector: train + `analyze_photo()` + variety information) (Colab or local). All paths/seed live in `src/config.py`.

## Data
- D1: Kaggle `mssmartypants/rice-type-classification` (downloaded by notebook 00 into `data/raw/`)
- D2 (upgrade): Kaggle `muratkokludataset/rice-image-dataset`; place images in `data/external/images/<Variety>/` (1,500 per variety used; notebook 10 builds `data/external/d2_features.csv`)

## Rules
Seed 42 everywhere; test set touched only in notebook 12; thresholds come from validation data only.
No "world first" or adulteration-detection claims.

## Run
```bash
pip install -r requirements.txt
python -m pytest tests -q
streamlit run app/app.py
```
Notebooks 01-12 are executed with saved outputs. Test set was used only in notebook 12.

## Status
- [x] Notebooks 00-13 (executed; 13 = photo-in variety detector), `src/`, tests
- [x] Streamlit app (dark theme, custom SVG icons, Plotly charts): Home, Predict, Batch CSV, Results, Robustness Lab, Photo Analyzer (experimental)
- [x] D2 unseen-variety experiments, scale-free model
- [x] Final report draft: `reports/FINAL_REPORT.md`; viva practice: `reports/VIVA_QA.md`
- [x] Slides: `presentation/RiceTrust_Proposal.pptx`, `presentation/RiceTrust_Final.pptx` (rebuild with `python presentation/build_slides.py`)
- [x] PDFs: `reports/FINAL_REPORT.pdf` (rebuild: `python reports/build_report_pdf.py`), slides PDF, `reports/FINAL_CHECKLIST.md`
- [ ] Team names, verify references, GitHub link, demo backup video (see `reports/FINAL_CHECKLIST.md`)
