"""Generate a clean, 10-slide widescreen PowerPoint deck for the AI Internship presentation.

Follows the Mandatory Guidelines for Internship Presentation:
- Slide 1: Internship Title, USN, Student Name, Organization Name, & Guide Name
- Slide 2: Organization Profile & Role / Department Overview
- Slide 3: Problem Statement & Objectives of the Internship
- Slide 4-5: System Architecture / Workflow / Tools & Technologies Used
- Slide 6-7: Tasks Executed, Modules Developed, & Key Contributions
- Slide 8-9: Results, Testing, & Performance Outcomes
- Slide 10: Key Learnings, Challenges Faced, & Conclusion
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# Visual Identity: Navy + Emerald Teal + Warm Amber (matching Alpha Innovation POC)
NAVY = RGBColor(15, 23, 42)        # #0F172A
SLATE = RGBColor(51, 65, 85)       # #334155
MUTED = RGBColor(100, 116, 139)    # #64748B
BG_LIGHT = RGBColor(244, 246, 249) # #F4F6F9
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(226, 232, 240)   # #E2E8F0
TEAL = RGBColor(15, 118, 110)      # #0F766E
TEAL_SOFT = RGBColor(230, 247, 244)
AMBER = RGBColor(217, 119, 6)      # #D97706
AMBER_SOFT = RGBColor(254, 243, 199)
GREEN = RGBColor(21, 128, 61)      # #15803D
GREEN_SOFT = RGBColor(220, 252, 231)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int) -> None:
    set_bg(slide, BG_LIGHT)
    # Top thin accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(11.2), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_HEAD
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Subtitle
    sb = slide.shapes.add_textbox(Inches(0.65), Inches(0.84), Inches(11.2), Inches(0.35))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = FONT_BODY
    sp.font.size = Pt(13)
    sp.font.color.rgb = MUTED

    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(12.03), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.0), Inches(0.3))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = "Alpha Innovation Private Limited  |  Intelligent Document Classification System (Educational Prototype)"
    fp.font.name = FONT_BODY
    fp.font.size = Pt(10)
    fp.font.color.rgb = MUTED

    pg = slide.shapes.add_textbox(Inches(11.6), Inches(7.05), Inches(1.08), Inches(0.3))
    ptf = pg.text_frame
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.RIGHT
    pp.text = f"{slide_num} / 10"
    pp.font.name = FONT_BODY
    pp.font.size = Pt(10)
    pp.font.bold = True
    pp.font.color.rgb = TEAL


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    title: str | None = None,
    fill_color: RGBColor = WHITE,
    accent_color: RGBColor | None = None,
    border_color: RGBColor = BORDER,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1)

    if accent_color is not None:
        strip = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.12), Inches(0.07), Inches(height - 0.24)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()

    if title:
        tb = slide.shapes.add_textbox(
            Inches(left + 0.22), Inches(top + 0.14), Inches(width - 0.36), Inches(0.4)
        )
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEAD
        p.font.size = Pt(14.5)
        p.font.bold = True
        p.font.color.rgb = NAVY
    return card


def add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[tuple[str, str] | str],
    font_size: int = 13,
    space_after: int = 7,
    text_color: RGBColor = SLATE,
) -> None:
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = f"▪  {lead}: "
            r1.font.name = FONT_BODY
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_BODY
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = text_color
        else:
            r = p.add_run()
            r.text = f"▪  {item}"
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = text_color


def set_notes(slide, text: str) -> None:
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


def build_deck(output_path: Path) -> None:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # ------------------------------------------------------------------
    # SLIDE 1: Title, USN, Student Name, Organization Name & Guide Name
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, NAVY)

    # Left decorative accent bars
    b1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.18), SLIDE_H)
    b1.fill.solid()
    b1.fill.fore_color.rgb = TEAL
    b1.line.fill.background()

    b2 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.18), Inches(0), Inches(0.06), SLIDE_H)
    b2.fill.solid()
    b2.fill.fore_color.rgb = AMBER
    b2.line.fill.background()

    # University / Milestone pill
    pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(0.75), Inches(5.3), Inches(0.42))
    pill.adjustments[0] = 0.5
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(30, 41, 59)
    pill.line.color.rgb = TEAL
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = "GARDEN CITY UNIVERSITY  •  B.TECH COMPUTER SCIENCE"
    pp.font.name = FONT_BODY
    pp.font.size = Pt(11.5)
    pp.font.bold = True
    pp.font.color.rgb = RGBColor(94, 234, 212)

    # Main Title
    tbox = s1.shapes.add_textbox(Inches(0.9), Inches(1.45), Inches(11.5), Inches(1.5))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "Artificial Intelligence Internship at\nAlpha Innovation Private Limited"
    tp.font.name = FONT_HEAD
    tp.font.size = Pt(38)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    # Project Subtitle
    sub = s1.shapes.add_textbox(Inches(0.9), Inches(3.25), Inches(11.2), Inches(0.8))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = "Project: Intelligent Document Classification System (Educational Prototype)"
    sp.font.name = FONT_BODY
    sp.font.size = Pt(19)
    sp.font.color.rgb = RGBColor(251, 191, 36)

    # Info cards grid at bottom
    details = [
        ("STUDENT & USN", "Abhishek Siddanna Badiger\nReg. No. / USN: 23BTCE103"),
        ("ORGANIZATION", "Alpha Innovation Private Limited\nK R Puram, Bengaluru (Onsite)"),
        ("EXTERNAL GUIDE", "Nosina Moses\nHead of Operations"),
        ("INTERNSHIP PERIOD", "1 Sep 2026 – 1 Mar 2027\n(3-Month Progress Review)"),
    ]
    for i, (lbl, val) in enumerate(details):
        x = 0.9 + i * 2.95
        card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(4.55), Inches(2.75), Inches(1.65))
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(30, 41, 59)
        card.line.color.rgb = RGBColor(51, 65, 85)
        tb = s1.shapes.add_textbox(Inches(x + 0.2), Inches(4.75), Inches(2.35), Inches(1.3))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p1 = tf.paragraphs[0]
        p1.text = lbl
        p1.font.name = FONT_BODY
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = RGBColor(94, 234, 212)
        p1.space_after = Pt(8)
        p2 = tf.add_paragraph()
        p2.text = val
        p2.font.name = FONT_BODY
        p2.font.size = Pt(13)
        p2.font.color.rgb = WHITE

    set_notes(
        s1,
        "Good morning respected panel members. I am Abhishek Siddanna Badiger (USN: 23BTCE103) from B.Tech CSE, Garden City University. "
        "Today I am presenting my 3-month progress report on my Artificial Intelligence internship at Alpha Innovation Private Limited, "
        "under the guidance of Mr. Nosina Moses, Head of Operations, focusing on the Intelligent Document Classification System prototype.",
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Organization Profile & Role / Department Overview
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "Organization Profile & Role Overview",
        "Host organization details, internship domain, and project-based training structure",
        2,
    )

    add_card(s2, 0.65, 1.5, 5.8, 5.2, "Alpha Innovation Private Limited", WHITE, TEAL)
    add_bullets(
        s2,
        0.92,
        2.15,
        5.25,
        4.3,
        [
            ("Company", "Alpha Innovation Private Limited (www.alphainnovation.in)"),
            ("Office Address", "Featherlite Evoma, K R Puram, 14 Old Madras Road, Bengaluru – 560049"),
            ("Mentor & Signatory", "Nosina Moses, Head of Operations"),
            ("Core AI Practices", "Project-based learning, evidence-driven model comparison, and strict ethical AI & data privacy"),
            ("Duration & Mode", "6 Months Onsite (1 Sep 2026 – 1 Mar 2027); current report covers Months 1–3"),
        ],
        font_size=13.5,
        space_after=12,
    )

    add_card(s2, 6.8, 1.5, 5.88, 5.2, "Intern Role & Department Focus", WHITE, AMBER)
    add_bullets(
        s2,
        7.07,
        2.15,
        5.35,
        4.3,
        [
            ("Domain", "Artificial Intelligence & Natural Language Processing (NLP)"),
            ("Primary Assignment", "Build an end-to-end Intelligent Document Classification prototype"),
            ("Responsibilities", "Dataset preparation, text cleaning, TF-IDF feature engineering, model training, evaluation & unit testing"),
            ("Documentation", "Maintain reproducible experiment logs (seed=42) and code under version control for mentor review"),
            ("Ethical Scope", "Educational prototype using only public/synthetic datasets; no confidential or personal data"),
        ],
        font_size=13.5,
        space_after=12,
    )

    set_notes(
        s2,
        "I am doing my 6-month onsite internship at Alpha Innovation Private Limited in Bengaluru, mentored by Head of Operations Nosina Moses. "
        "My role is in the AI/ML domain, following a guided project-based workflow: preparing datasets, building NLP preprocessing pipelines, "
        "evaluating multiple classifiers objectively, and maintaining clean documentation and tests.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3: Problem Statement & Objectives of the Internship
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "Problem Statement & Internship Objectives",
        "Why automated document classification matters and what this prototype aims to achieve",
        3,
    )

    # Problem Banner
    add_card(s3, 0.65, 1.48, 12.03, 1.5, "Problem Statement", TEAL_SOFT, TEAL, TEAL)
    pb = s3.shapes.add_textbox(Inches(0.92), Inches(2.02), Inches(11.5), Inches(0.85))
    ptf = pb.text_frame
    ptf.word_wrap = True
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
    pp = ptf.paragraphs[0]
    pp.text = (
        "Organizations receive large volumes of text documents (emails, invoices, resumes, legal contracts, support tickets). "
        "Manual sorting is slow, inconsistent, and hard to scale. This project builds an AI system that automatically routes "
        "documents into predefined categories based on their text content."
    )
    pp.font.name = FONT_BODY
    pp.font.size = Pt(14)
    pp.font.color.rgb = NAVY

    # 4 Objective Cards (2x2)
    objectives = [
        ("1. AI, ML & NLP Foundations", "Understand supervised machine learning concepts and how machines clean, interpret, and vectorize human text.", TEAL),
        ("2. Data Cleaning & Features", "Apply lowercasing, URL/digit removal, stop-word filtering, stemming, and TF-IDF / Bag-of-Words feature extraction.", AMBER),
        ("3. Multi-Model Classification", "Train and compare 4 distinct algorithms (Naive Bayes, Logistic Regression, Linear SVM, Random Forest) on a 75/25 split.", TEAL),
        ("4. Evaluation & Ethics", "Measure Accuracy, Precision, Recall & F1-Score, optimize with GridSearchCV, and enforce authorized-data ethics.", AMBER),
    ]
    positions = [(0.65, 3.25), (6.8, 3.25), (0.65, 5.05), (6.8, 5.05)]
    for (title, desc, col), (x, y) in zip(objectives, positions):
        add_card(s3, x, y, 5.88, 1.55, title, WHITE, col)
        tb = s3.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.58), Inches(5.45), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = desc
        p.font.name = FONT_BODY
        p.font.size = Pt(13)
        p.font.color.rgb = SLATE

    set_notes(
        s3,
        "The core problem is manual document sorting—invoices, resumes, legal contracts, and support tickets pile up quickly and get misrouted. "
        "Our objective is to build an automated NLP pipeline that cleans raw text, turns words into numbers via TF-IDF, compares four ML models "
        "using standard metrics, and follows ethical data practices.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4: System Architecture & 8-Step Workflow
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "System Architecture & Classification Workflow",
        "End-to-end 8-stage supervised text classification pipeline (Figure 2.1 & Table 2.2)",
        4,
    )

    steps = [
        ("1", "Data Collection", "Load CSV, folder tree, or smoke dataset"),
        ("2", "Text Cleaning", "Lowercase; strip URLs, digits & symbols"),
        ("3", "Tokenization", "Remove stop words; light rule stemming"),
        ("4", "Feature Extraction", "TF-IDF / BoW vectors + n-grams"),
        ("5", "Train / Test Split", "Stratified 75% train / 25% test (seed 42)"),
        ("6", "Model Training", "Fit NB, Logistic Reg., Linear SVM & RF"),
        ("7", "Evaluation", "Accuracy, Precision, Recall & F1-Score"),
        ("8", "Optimization", "3-Fold GridSearchCV & error analysis"),
    ]

    for idx, (num, title, desc) in enumerate(steps):
        row = idx // 4
        col = idx % 4
        x = 0.65 + col * 3.08
        y = 1.6 + row * 2.0
        add_card(s4, x, y, 2.75, 1.55, None, WHITE, None, TEAL if row == 0 else AMBER)

        badge = s4.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.18), Inches(y + 0.16), Inches(0.36), Inches(0.36))
        badge.fill.solid()
        badge.fill.fore_color.rgb = TEAL if row == 0 else AMBER
        badge.line.fill.background()
        btf = badge.text_frame
        btf.margin_left = btf.margin_top = btf.margin_right = btf.margin_bottom = 0
        bp = btf.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        bp.text = num
        bp.font.name = FONT_HEAD
        bp.font.size = Pt(12)
        bp.font.bold = True
        bp.font.color.rgb = WHITE

        tb = s4.shapes.add_textbox(Inches(x + 0.64), Inches(y + 0.18), Inches(1.95), Inches(0.35))
        tf = tb.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEAD
        p.font.size = Pt(13.5)
        p.font.bold = True
        p.font.color.rgb = NAVY

        db = s4.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.68), Inches(2.4), Inches(0.75))
        dtf = db.text_frame
        dtf.word_wrap = True
        dtf.margin_left = dtf.margin_top = dtf.margin_right = dtf.margin_bottom = 0
        dp = dtf.paragraphs[0]
        dp.text = desc
        dp.font.name = FONT_BODY
        dp.font.size = Pt(12)
        dp.font.color.rgb = SLATE

        # Arrow between boxes in same row
        if col < 3:
            ar = s4.shapes.add_textbox(Inches(x + 2.76), Inches(y + 0.55), Inches(0.32), Inches(0.4))
            atf = ar.text_frame
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "→"
            ap.font.size = Pt(18)
            ap.font.bold = True
            ap.font.color.rgb = MUTED

    # Key Architecture Note
    add_card(s4, 0.65, 5.65, 12.03, 1.05, "Why Unified scikit-learn Pipeline?", TEAL_SOFT, TEAL, TEAL)
    nt = s4.shapes.add_textbox(Inches(0.92), Inches(6.14), Inches(11.5), Inches(0.45))
    ntf = nt.text_frame
    ntf.word_wrap = True
    ntf.margin_left = ntf.margin_top = ntf.margin_right = ntf.margin_bottom = 0
    np_ = ntf.paragraphs[0]
    np_.text = (
        "Wrapping TfidfVectorizer(tokenizer=tokenize) and the classifier in one Pipeline prevents data leakage "
        "and guarantees identical preprocessing during training, joblib saving, and live prediction."
    )
    np_.font.name = FONT_BODY
    np_.font.size = Pt(12.5)
    np_.font.color.rgb = NAVY

    set_notes(
        s4,
        "This diagram shows our complete 8-stage pipeline. First, raw documents are loaded, cleaned, tokenized, and converted to TF-IDF vectors. "
        "Next, we do a stratified 75/25 split with fixed seed 42, train 4 models, evaluate with Precision/Recall/F1, and tune parameters with GridSearchCV. "
        "Crucially, wrapping vectorizer and model in one scikit-learn Pipeline ensures training and live prediction apply the exact same cleaning.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5: Tools & Technologies Used
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "Tools & Technologies Used",
        "Core Python ML stack from the report plus interactive POC web demonstration layer",
        5,
    )

    tools = [
        ("Python 3", "Core Language", "Implements preprocessing, dataset loaders, evaluation metrics, CLI, and automated unit tests."),
        ("NLTK & Regex", "NLP Preprocessing", "Handles text cleaning, English stop-word filtering, tokenization, and rule-based stemming."),
        ("scikit-learn", "ML & Vectorization", "Provides TF-IDF / Bag-of-Words, NB, LR, Linear SVM, Random Forest, Pipeline, and GridSearchCV."),
        ("pandas & NumPy", "Data Handling", "Loads CSV datasets cleanly and performs fast array/probability calculations."),
        ("joblib & unittest", "Reliability", "Serializes trained pipelines to disk (.joblib) and runs 8 automated unit tests."),
        ("Flask & Batch (.bat)", "POC Demo Layer", "Wraps the trained model in an auto-loading web dashboard launched via start_dev_server.bat."),
    ]
    for i, (name, role, desc) in enumerate(tools):
        row = i // 3
        col = i % 3
        x = 0.65 + col * 4.1
        y = 1.55 + row * 2.55
        add_card(s5, x, y, 3.82, 2.25, name, WHITE, TEAL if row == 0 else AMBER)

        tag = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + 0.22), Inches(y + 0.58), Inches(1.8), Inches(0.32))
        tag.adjustments[0] = 0.5
        tag.fill.solid()
        tag.fill.fore_color.rgb = TEAL_SOFT if row == 0 else AMBER_SOFT
        tag.line.fill.background()
        ttf = tag.text_frame
        ttf.margin_left = ttf.margin_top = ttf.margin_right = ttf.margin_bottom = 0
        tp = ttf.paragraphs[0]
        tp.alignment = PP_ALIGN.CENTER
        tp.text = role
        tp.font.name = FONT_BODY
        tp.font.size = Pt(11)
        tp.font.bold = True
        tp.font.color.rgb = TEAL if row == 0 else AMBER

        tb = s5.shapes.add_textbox(Inches(x + 0.22), Inches(y + 1.02), Inches(3.38), Inches(1.05))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = desc
        p.font.name = FONT_BODY
        p.font.size = Pt(12.5)
        p.font.color.rgb = SLATE

    set_notes(
        s5,
        "Slide 5 summarizes our technology stack. The core engine uses Python 3, NLTK, scikit-learn, pandas, NumPy, joblib, and unittest as "
        "documented in Table 2.1 of the report. As an added practical extension for demonstration, I wrapped the model in a Flask web dashboard "
        "with a one-click Windows .bat launcher.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Tasks Executed & 6-Month Timeline
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "Tasks Executed & 6-Month Internship Roadmap",
        "Completed progress during Months 1–3 and planned work for Months 4–6 (Table 5.1)",
        6,
    )

    add_card(s6, 0.65, 1.5, 5.85, 5.2, "Completed: Months 1–3 (Sep – Nov 2026)", WHITE, GREEN)
    add_bullets(
        s6,
        0.92,
        2.15,
        5.3,
        4.3,
        [
            ("Month 1 (Sep 2026)", "Orientation, AI/ML fundamentals, Python for data science, and introduction to NLP."),
            ("Month 2 (Oct 2026)", "Dataset preparation, text cleaning, tokenization, stop-word removal, stemming, and BoW/TF-IDF extraction."),
            ("Month 3 (Nov 2026)", "Built doc_classifier.py, trained & compared 4 models, wrote 8 unit tests, and built the Flask POC dashboard."),
        ],
        font_size=13.5,
        space_after=14,
    )

    add_card(s6, 6.82, 1.5, 5.85, 5.2, "Planned: Months 4–6 (Dec 2026 – Feb 2027)", WHITE, AMBER)
    add_bullets(
        s6,
        7.09,
        2.15,
        5.3,
        4.3,
        [
            ("Month 4 (Dec 2026)", "Model optimization, deeper hyperparameter tuning, and misclassified document error analysis."),
            ("Month 5 (Jan 2027)", "Validation on larger, balanced multi-source public datasets and experiment logging; explore OCR/transformers."),
            ("Month 6 (Feb 2027)", "Final end-to-end testing, mentor review, final presentation, and final internship completion report."),
        ],
        font_size=13.5,
        space_after=14,
    )

    set_notes(
        s6,
        "Here is our 6-month roadmap from Table 5.1. During the first three months—September through November 2026—I completed AI/NLP "
        "foundations, text preprocessing, TF-IDF vectorization, 4-model training and evaluation, automated unit tests, and the POC web demo. "
        "Months 4 to 6 will focus on tuning, larger public datasets, OCR/transformer exploration, and final mentor sign-off.",
    )

    # ------------------------------------------------------------------
    # SLIDE 7: Modules Developed & Key Contributions
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7,
        "Modules Developed & Key Contributions",
        "Modular architecture implemented in doc_classifier.py, app.py, and start_dev_server.bat",
        7,
    )

    modules = [
        ("1. Preprocessing Module", "clean_text(), simple_stem(), tokenize() — lowercases, removes URLs/digits/symbols, filters stop words & stems tokens.", TEAL),
        ("2. Dataset Loaders", "load_folder_dataset(), load_csv_dataset(), sample_dataset() — reads directory trees, CSVs, or smoke-test data.", TEAL),
        ("3. Feature & Model Pipeline", "build_pipeline() — combines TF-IDF/BoW vectorizer with NB, LR, Linear SVM, or Random Forest.", TEAL),
        ("4. Evaluation & Tuning", "evaluate(), compare_models(), tune_logistic_regression() — computes P/R/F1, confusion matrices, and 3-fold CV.", AMBER),
        ("5. Reproducible CLI", "compare, train, predict commands with seed=42 and joblib model persistence across runs.", AMBER),
        ("6. Auto-Loaded POC Dashboard", "Flask REST API + Web UI + start_dev_server.bat — auto-runs live sample classification, benchmarks & tests.", AMBER),
    ]
    for i, (m_title, m_desc, m_col) in enumerate(modules):
        row = i // 2
        col = i % 2
        x = 0.65 + col * 6.15
        y = 1.5 + row * 1.75
        add_card(s7, x, y, 5.88, 1.52, m_title, WHITE, m_col)
        tb = s7.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.56), Inches(5.45), Inches(0.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = m_desc
        p.font.name = FONT_BODY
        p.font.size = Pt(12.5)
        p.font.color.rgb = SLATE

    set_notes(
        s7,
        "Slide 7 breaks down the exact modules developed. The core Python module doc_classifier.py covers text preprocessing, folder/CSV dataset "
        "loading, unified TF-IDF pipelines, multi-model evaluation, 3-fold GridSearchCV tuning, and CLI commands. On top of that, I built the "
        "Flask web dashboard and double-click .bat launcher so evaluators can test everything interactively.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8: Results & Performance Outcomes (Native Chart + Analysis)
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8,
        "Results & Model Performance Outcomes",
        "Benchmark across 4 classifiers on 75%/25% stratified split (seed = 42)",
        8,
    )

    # Left Card: Native PowerPoint Chart (Both series on consistent 0-100% scale)
    add_card(s8, 0.65, 1.5, 6.2, 5.2, None, WHITE, None)
    chart_data = CategoryChartData()
    chart_data.categories = ["Multinomial NB", "Logistic Reg.", "Linear SVM", "Random Forest"]
    chart_data.add_series("Held-Out Test F1 (%)", (100.0, 100.0, 100.0, 100.0))
    chart_data.add_series("3-Fold CV F1 (%)", (100.0, 100.0, 100.0, 98.98))

    chart_frame = s8.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.85),
        Inches(1.75),
        Inches(5.8),
        Inches(4.7),
        chart_data,
    )
    chart = chart_frame.chart
    chart.has_title = True
    chart.chart_title.text_frame.text = "Weighted F1-Score (%) — Held-Out Split vs 3-Fold CV"
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(12)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.font.size = Pt(10)
    chart.value_axis.minimum_scale = 90.0
    chart.value_axis.maximum_scale = 102.0

    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.size = Pt(9.5)
    plot.series[0].format.fill.solid()
    plot.series[0].format.fill.fore_color.rgb = TEAL
    plot.series[1].format.fill.solid()
    plot.series[1].format.fill.fore_color.rgb = AMBER

    # Right Card: Key Findings & Why 4 Models
    add_card(s8, 7.15, 1.5, 5.53, 5.2, "Key Observations & Honest Reporting", WHITE, TEAL)
    add_bullets(
        s8,
        7.42,
        2.15,
        5.0,
        4.3,
        [
            ("Smoke Test (120 docs)", "4 classes (90 train / 30 test) — all 4 models scored 1.0000, verifying end-to-end pipeline execution."),
            ("Benchmark CSV (200 docs)", "5 classes (150 train / 50 test) — all 4 models reached 1.0000 test F1; 3-fold GridSearchCV achieved 0.9661 CV F1 (best C=0.1)."),
            ("Speed Trade-off", "Linear SVM & Naive Bayes ran in ~14.5 ms and Logistic Regression in ~21 ms, vs ~186 ms for Random Forest."),
            ("Why Compare 4 Models?", "Each represents a different ML family; we choose Logistic Regression for calibrated confidence scores."),
            ("Important Caveat", "Synthetic/structured test metrics confirm pipeline correctness, not real-world accuracy on noisy unseen documents."),
        ],
        font_size=12.5,
        space_after=10,
    )

    set_notes(
        s8,
        "Slide 8 presents our evaluation outcomes. Both the 120-document smoke dataset and 200-document benchmark achieved 100% test F1 on the 75/25 split, "
        "and 3-fold GridSearchCV scored 96.61% CV F1. Notice the execution time difference: linear and Naive Bayes models run in 14 to 21 milliseconds "
        "compared to 186 milliseconds for Random Forest. As noted in the report, we state honestly that synthetic results verify pipeline logic rather than "
        "guaranteeing real-world accuracy.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9: Testing, Verification & Live Proof
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9,
        "Testing, Verification & Live Demonstration",
        "All 8 automated unit tests (Table 2.4) and CLI smoke test executed and verified locally",
        9,
    )

    # Left: 8-row unit test table
    rows_data = [
        ("1", "clean_text() removes URL, digits & punctuation", "PASSED"),
        ("2", "tokenize() removes stop words, keeps content words", "PASSED"),
        ("3", "sample_dataset(10) generates 40 docs (10/class)", "PASSED"),
        ("4", "load_folder_dataset() loads two-category temp dir", "PASSED"),
        ("5", "Train LR, save with joblib, reload & predict 3 classes", "PASSED"),
        ("6", "evaluate() returns 1.0 for perfect predictions", "PASSED"),
        ("7", "evaluate() returns 0.5 accuracy for half-correct", "PASSED"),
        ("8", "compare_models() returns all 4 model results", "PASSED"),
    ]
    tbl_shape = s9.shapes.add_table(9, 3, Inches(0.65), Inches(1.5), Inches(7.75), Inches(5.1))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(0.55)
    tbl.columns[1].width = Inches(5.85)
    tbl.columns[2].width = Inches(1.35)

    headers = ["#", "Automated Unit Test Case (test_doc_classifier.py)", "Local Status"]
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_HEAD
        p.font.size = Pt(11.5)
        p.font.bold = True
        p.font.color.rgb = WHITE
        if c_idx in (0, 2):
            p.alignment = PP_ALIGN.CENTER

    for r_idx, (num, desc, status) in enumerate(rows_data, start=1):
        bg_c = WHITE if r_idx % 2 == 1 else BG_LIGHT
        for c_idx, val in enumerate((num, desc, status)):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = GREEN_SOFT if c_idx == 2 else bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = FONT_BODY
            p.font.size = Pt(11.5)
            p.font.bold = c_idx == 2
            p.font.color.rgb = GREEN if c_idx == 2 else NAVY
            if c_idx in (0, 2):
                p.alignment = PP_ALIGN.CENTER

    # Right: Live Proof / Demo Readiness card
    add_card(s9, 8.65, 1.5, 4.03, 5.1, "Live Verification Proof", WHITE, GREEN)
    add_bullets(
        s9,
        8.9,
        2.15,
        3.55,
        4.2,
        [
            ("Unit Tests", "8 / 8 passed in 0.288s via Python unittest."),
            ("CLI Smoke Test", "doc_classifier.py compare --sample exited 0."),
            ("Model Persistence", "Verified cross-process save & predict via joblib."),
            ("One-Click Demo", "start_dev_server.bat launches Flask on 127.0.0.1:5000 with auto-loaded sample demo & live APIs."),
        ],
        font_size=12.5,
        space_after=14,
    )

    set_notes(
        s9,
        "Slide 9 shows the local execution evidence requested in the report. All 8 unit tests in test_doc_classifier.py pass locally in under 0.3 seconds, "
        "the CLI smoke test passes, and our live Flask web interface is ready via start_dev_server.bat for immediate demonstration during Q&A.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10: Key Learnings, Challenges Faced & Conclusion
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header(
        s10,
        "Key Learnings, Challenges & Conclusion",
        "Technical growth, practical engineering challenges overcome, and next steps",
        10,
    )

    cols = [
        (
            "Key Learnings",
            TEAL,
            [
                ("Full NLP Lifecycle", "Built end-to-end flow from noisy text to serialized ML models."),
                ("Beyond Accuracy", "Learned why Precision, Recall & F1 matter for imbalanced classes."),
                ("Reproducibility", "Fixed seed=42, stratified splits, and unit tests ensure consistent runs."),
                ("Ethical AI Practice", "Use only authorized/public data, avoid PII, and report limitations honestly."),
            ],
        ),
        (
            "Challenges & Fixes",
            AMBER,
            [
                ("Sparse High-Dim Text", "Handled large TF-IDF vocabularies using regularization & n-grams."),
                ("Train/Predict Drift", "Eliminated mismatch by bundling vectorizer + classifier in one Pipeline."),
                ("Pickle Serialization", "Resolved __main__ module reference issues for reliable joblib reload."),
                ("TF-IDF Limitations", "Recognized BoW/TF-IDF ignores word order; requires OCR for scans."),
            ],
        ),
        (
            "Future Scope",
            NAVY,
            [
                ("Transformer Models", "Explore BERT / transformer embeddings for deeper context understanding."),
                ("OCR Integration", "Add OCR preprocessing to classify scanned PDFs and image documents."),
                ("Larger Real Datasets", "Validate generalization on larger multi-source public benchmarks."),
                ("API Deployment", "Extend the Flask POC dashboard into a production microservice."),
            ],
        ),
    ]

    for idx, (c_title, c_col, c_items) in enumerate(cols):
        x = 0.65 + idx * 4.1
        add_card(s10, x, 1.5, 3.82, 4.25, c_title, WHITE, c_col)
        add_bullets(s10, x + 0.22, 2.12, 3.38, 3.5, c_items, font_size=12, space_after=10)

    # Bottom Conclusion Strip
    add_card(s10, 0.65, 5.95, 12.03, 0.92, None, TEAL_SOFT, TEAL, TEAL)
    cb = s10.shapes.add_textbox(Inches(0.92), Inches(6.14), Inches(11.5), Inches(0.55))
    ctf = cb.text_frame
    ctf.word_wrap = True
    ctf.margin_left = ctf.margin_top = ctf.margin_right = ctf.margin_bottom = 0
    cp = ctf.paragraphs[0]
    r1 = cp.add_run()
    r1.text = "Conclusion: "
    r1.font.name = FONT_HEAD
    r1.font.size = Pt(13)
    r1.font.bold = True
    r1.font.color.rgb = TEAL
    r2 = cp.add_run()
    r2.text = (
        "Successfully delivered a verified Intelligent Document Classification POC with 8/8 passing unit tests and a live demo UI; "
        "internship continues through 1 March 2027. Thank you — ready for live demonstration & Q&A."
    )
    r2.font.name = FONT_BODY
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = NAVY

    set_notes(
        s10,
        "To conclude, this internship taught me the full NLP pipeline, multi-model evaluation, reproducibility, and ethical AI practices. "
        "We overcame challenges around sparse TF-IDF features, pipeline consistency, and joblib serialization. Future work includes transformers, "
        "OCR for scanned documents, and larger public datasets. Thank you—I am ready to demonstrate the live prototype and take questions.",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Saved 10-slide presentation to {output_path}")


if __name__ == "__main__":
    build_deck(Path(__file__).parent / "Internship_Presentation_Alpha_Innovation.pptx")
