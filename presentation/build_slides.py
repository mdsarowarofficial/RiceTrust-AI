"""Builds presentation/RiceTrust_Proposal.pptx and RiceTrust_Final.pptx. Numbers come from reports/results/."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
BG = RGBColor(0x0A, 0x10, 0x0D)
PANEL = RGBColor(0x11, 0x1A, 0x15)
GREEN = RGBColor(0x34, 0xD3, 0x99)
WHITE = RGBColor(0xF4, 0xFA, 0xF6)
TEXT = RGBColor(0xCF, 0xE0, 0xD4)
MUTED = RGBColor(0x6D, 0x82, 0x74)


def new():
    p = Presentation()
    p.slide_width = Inches(13.333)
    p.slide_height = Inches(7.5)
    return p


def _text(slide, x, y, w, h, text, size, color, bold=False, font="Segoe UI"):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    r = tf.paragraphs[0].add_run()
    r.text = text
    r.font.size, r.font.bold, r.font.name = Pt(size), bold, font
    r.font.color.rgb = color
    return tb


def slide(p, title, bullets=None, fig=None, notes=""):
    s = p.slides.add_slide(p.slide_layouts[6])
    n = len(p.slides)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = BG
    cover = n == 1
    if cover:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.0), Inches(0.12), Inches(1.6))
        bar.fill.solid(); bar.fill.fore_color.rgb = GREEN; bar.line.fill.background()
        _text(s, 1.1, 1.85, 11, 1.2, title, 60, WHITE, True)
        _text(s, 1.1, 3.0, 11, 0.8, "Trustworthy rice variety verification", 26, GREEN)
        if bullets:
            bx = s.shapes.add_textbox(Inches(1.1), Inches(4.3), Inches(11), Inches(2.4))
            tf = bx.text_frame; tf.word_wrap = True
            for i, b in enumerate(bullets):
                para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                para.space_after = Pt(8)
                r = para.add_run(); r.text = b; r.font.size = Pt(20); r.font.color.rgb = TEXT; r.font.name = "Segoe UI"
        s.notes_slide.notes_text_frame.text = notes
        return s
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.5), Inches(0.09), Inches(0.62))
    bar.fill.solid(); bar.fill.fore_color.rgb = GREEN; bar.line.fill.background()
    _text(s, 0.85, 0.38, 11.8, 0.9, title, 32, WHITE, True)
    _text(s, 0.6, 7.0, 6, 0.3, "RiceTrust AI", 11, MUTED)
    _text(s, 11.8, 7.0, 1, 0.3, str(n), 11, MUTED)
    left_w = 12 if fig is None else 5.5
    if bullets:
        bx = s.shapes.add_textbox(Inches(0.75), Inches(1.7), Inches(left_w), Inches(5.1))
        tf = bx.text_frame
        tf.word_wrap = True
        for i, b in enumerate(bullets):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.space_after = Pt(14)
            m = para.add_run(); m.text = "▸  "; m.font.size = Pt(18); m.font.color.rgb = GREEN
            r = para.add_run(); r.text = b; r.font.size = Pt(22 if fig is None else 19); r.font.color.rgb = TEXT; r.font.name = "Segoe UI"
    if fig:
        shot = "screenshots" in fig
        x0, y0, bw, bh = 6.4, 1.6, 6.5, 5.2
        panel = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x0), Inches(y0), Inches(bw), Inches(bh))
        panel.adjustments[0] = 0.04
        panel.fill.solid(); panel.fill.fore_color.rgb = PANEL if shot else RGBColor(255, 255, 255)
        panel.line.color.rgb = GREEN if shot else RGBColor(0xCF, 0xE8, 0xD8)
        pic = s.shapes.add_picture(str(FIG / fig), Inches(x0 + 0.15), Inches(y0 + 0.15))
        maxw, maxh = Inches(bw - 0.3), Inches(bh - 0.3)
        ratio = min(maxw / pic.width, maxh / pic.height)
        pic.width, pic.height = int(pic.width * ratio), int(pic.height * ratio)
        pic.left = int(Inches(x0) + (Inches(bw) - pic.width) / 2)
        pic.top = int(Inches(y0) + (Inches(bh) - pic.height) / 2)
    s.notes_slide.notes_text_frame.text = notes
    return s


# ---------------- Proposal (6 slides) ----------------
p = new()
slide(p, "RiceTrust AI", ["An explainable, uncertainty-aware and robust tabular AI system for rice variety verification",
                          "AI Lab Project - 5-member team - November 2026",
                          "Team: [names and IDs]   Course: [course]   Instructor: [name]"],
      notes="Introduce project name and team.")
slide(p, "Problem", ["Rice variety is hard to judge by eye; a wrong label has a cost",
                     "A model with about 99% accuracy can still be over-confident and wrong on a grain it has never seen",
                     "A good system must say: why, how sure, and I do not know"],
      notes="A good doctor says this is not my specialty. Our system should know when it does not know.")
slide(p, "Datasets", ["D1: Kaggle Rice Type Classification - 18,185 grains, 10 shape features, Jasmine vs Gonen",
                      "D2: Kaggle Rice Image Dataset (Koklu) - Arborio, Basmati, Ipsala, Jasmine, Karacadag; used for unseen varieties",
                      "Split 60/20/20, seed 42; test set used once"],
      notes="Be honest: D1 is easy, many people reach about 99%.")
slide(p, "Proposed system", ["Input: 10 grain measurements",
                             "XGBoost, Platt calibration, conformal set, Isolation Forest OOD",
                             "Output: Jasmine / Gonen / Needs Inspection / Unknown, with probability and SHAP explanation",
                             "Streamlit app plus stress tests"],
      notes="Walk through the pipeline left to right.")
slide(p, "What is extra", ["Explanation (SHAP)", "Calibrated confidence", "Abstain when unsure (conformal)",
                           "Unknown-variety check on real other varieties", "Robustness to noise and camera scale",
                           "We do NOT claim world first or adulteration detection"],
      notes="State the honest position clearly.")
slide(p, "Plan (6 weeks)", ["W1 data and EDA", "W2 models and comparison", "W3 calibration, conformal, OOD",
                            "W4 SHAP, robustness, D2 test", "W5 app and report", "W6 slides, demo rehearsal, submission"],
      notes="Assign members to each block: [fill in].")
p.save(ROOT / "presentation" / "RiceTrust_Proposal.pptx")

# ---------------- Final (14 slides) ----------------
p = new()
slide(p, "RiceTrust AI", ["Explainable, uncertainty-aware, robust rice variety verification",
                          "Team: [names]   Course: [course]   Instructor: [name]"], notes="30 sec. Title.")
slide(p, "Problem and goal", ["High accuracy is easy here; trust is the hard part",
                              "Goal: explain, give honest confidence, abstain, flag unknown grains, survive noise",
                              "7 research questions (RQ1-RQ7)"], notes="1 min.")
slide(p, "Data", ["D1: 18,185 grains, 10 features (Jasmine 54.9%, Gonen 45.1%), no missing, no duplicates",
                  "Split: train 10,911 / Val-A 1,818 / Val-B 1,819 / test 3,637",
                  "D2: 1,500 images per variety, same 10 features via OpenCV"],
      fig="eda_class_balance.png", notes="1 min. Mention data checks.")
slide(p, "System architecture", ["XGBoost, Platt, conformal (alpha 0.01), Isolation Forest (99th percentile)",
                                 "Rule: OOD -> Unknown; empty set -> Unknown; both classes -> Needs Inspection; one class -> label",
                                 "Thresholds from validation data only"], notes="1.5 min. Draw the pipeline on the board.")
slide(p, "RQ1: Models", ["Six models, 5-fold CV: all 98.85-98.95% accuracy",
                         "Differences within one standard deviation: no clear winner",
                         "XGBoost kept (best ROC-AUC 0.9992); Logistic Regression is the baseline"],
      fig="model_comparison.png", notes="1 min.")
slide(p, "RQ2 and RQ3: Calibration and conformal", [
    "Brier 0.01091 to 0.01057 (Platt); ECE 0.00818 to 0.00705: small gain, model already calibrated",
    "Conformal mean coverage matches target (0.951 at alpha 0.05, 0.901 at 0.10)",
    "One split can miss by 3-4 points; the guarantee is on average", "Chosen alpha = 0.01"],
      fig="reliability_diagram.png", notes="1.5 min.")
slide(p, "RQ5: Explainability (SHAP)", ["MinorAxisLength is the top feature, then Roundness, ConvexArea, Area",
                                        "EquivDiameter and AspectRation get 0: redundant, not unimportant",
                                        "SHAP shows what the model used, not causation"],
      fig="shap_beeswarm.png", notes="1 min.")
slide(p, "RQ6: Robustness", ["Noise up to 2%: stable (flip rate under 1%)", "10% noise: accuracy 0.936",
                             "Camera scale x1.1: accuracy 0.85, flip rate 15%",
                             "Weakness: relies on absolute size; decision rule barely reacts"],
      fig="robustness_curves.png", notes="1.5 min. Be honest about this weakness.")
slide(p, "RQ4: Real unseen varieties", [
    "10-feature system: Basmati to Jasmine 98.5%, Ipsala to Gonen 100%, Arborio to Gonen 95.3%",
    "OOD scores separate them (AUROC 0.86-0.98) but the 99th-percentile threshold is too strict",
    "Scale-free shape check flags Basmati 94.7%, Karacadag 90.6%; misses Arborio 3.1%, Ipsala 0%"],
      fig="cross_dataset_ood.png", notes="2 min. Our most honest and most useful finding.")
slide(p, "RQ7: Few features are enough", ["1 feature (MinorAxisLength): 98.4% vs 98.85% with all 10",
                                          "2 features: about 98.7-98.8%",
                                          "A cheap two-measurement device would lose under 0.5 points"],
      fig="feature_subsets.png", notes="45 sec.")
slide(p, "Final test result (evaluated once)", ["Forced accuracy 98.98%, F1 0.9907, ROC-AUC 0.9987",
                                                "Answers 98.4% of samples at 99.27% accuracy",
                                                "24 Needs Inspection, 33 Unknown (0.9% in-distribution flag rate)",
                                                "Abstaining on 1.6% raises accuracy by 0.3 points"], notes="1 min.")
slide(p, "Live demo", ["streamlit run app/app.py",
                       "1 Normal Jasmine, 2 Normal Gonen, 3 Borderline, 4 Real Basmati (shape check warns)",
                       "5 Robustness Lab slider, 6 Photo Analyzer with demo photo (data/demo_photos)",
                       "Notebook 13: rice photo in, variety + information out",
                       "Backup: screen recording"], fig="../screenshots/03_predict_basmati_warning.jpg",
      notes="2-3 min. If the model says Jasmine for Basmati, say: this is the limitation, see RQ4.")
slide(p, "Limitations", ["Easy dataset, 2 classes; D1 measurement process unknown",
                         "D1 and D2 measured differently (KS up to 0.76)", "Camera-scale sensitivity",
                         "Unseen-variety detection incomplete; Unknown is not adulteration",
                         "Class names 0/1 inferred from counts; no Bangladeshi varieties"], notes="1 min.")
slide(p, "Conclusion and future work", ["Built: predict, explain, calibrate, abstain, OOD, stress test, app",
                                        "Learned: accuracy alone is not enough; check thresholds on real unseen data",
                                        "Next: scale normalisation, tuned OOD, local varieties, robust photo analysis",
                                        "Thank you - questions?"], notes="45 sec.")
p.save(ROOT / "presentation" / "RiceTrust_Final.pptx")
print("ok")
