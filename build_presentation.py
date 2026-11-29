"""Generate a simple, easy-to-explain 10-slide widescreen PowerPoint deck.

Follows the Mandatory Guidelines for Internship Presentation:
- Slide 1: Internship Title, USN, Student Name, Organization Name, & Guide Name
- Slide 2: Organization Profile & Role / Department Overview
- Slide 3: Problem Statement & Objectives of the Internship
- Slide 4-5: System Architecture / Workflow / Tools & Technologies Used
- Slide 6-7: Tasks Executed, Modules Developed, & Key Contributions
- Slide 8-9: Results, Testing, & Performance Outcomes
- Slide 10: Key Learnings & Challenges Faced (simple wrap-up, no conclusion box)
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

NAVY = RGBColor(15, 23, 42)
SLATE = RGBColor(51, 65, 85)
MUTED = RGBColor(100, 116, 139)
BG_LIGHT = RGBColor(244, 246, 249)
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(226, 232, 240)
TEAL = RGBColor(15, 118, 110)
TEAL_SOFT = RGBColor(230, 247, 244)
AMBER = RGBColor(217, 119, 6)
AMBER_SOFT = RGBColor(254, 243, 199)
GREEN = RGBColor(21, 128, 61)
GREEN_SOFT = RGBColor(220, 252, 231)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str, slide_num: int) -> None:
    set_bg(slide, BG_LIGHT)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = TEAL
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.28), Inches(11.5), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_HEAD
    p.font.size = Pt(25)
    p.font.bold = True
    p.font.color.rgb = NAVY

    sb = slide.shapes.add_textbox(Inches(0.65), Inches(0.84), Inches(11.5), Inches(0.35))
    stf = sb.text_frame
    stf.word_wrap = True
    stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
    sp = stf.paragraphs[0]
    sp.text = subtitle
    sp.font.name = FONT_BODY
    sp.font.size = Pt(13.5)
    sp.font.color.rgb = MUTED

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.24), Inches(12.03), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(10.0), Inches(0.3))
    ftf = ft.text_frame
    ftf.margin_left = ftf.margin_top = ftf.margin_right = ftf.margin_bottom = 0
    fp = ftf.paragraphs[0]
    fp.text = "Alpha Innovation Private Limited  |  Intelligent Document Classification System"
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
            MSO_SHAPE.RECTANGLE, Inches(left), Inches(top + 0.14), Inches(0.07), Inches(height - 0.28)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = accent_color
        strip.line.fill.background()

    if title:
        tb = slide.shapes.add_textbox(
            Inches(left + 0.24), Inches(top + 0.16), Inches(width - 0.38), Inches(0.42)
        )
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = title
        p.font.name = FONT_HEAD
        p.font.size = Pt(15.5)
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
    font_size: int = 14,
    space_after: int = 10,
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
            r1.text = f"•  {lead}: "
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
            r.text = f"•  {item}"
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.color.rgb = text_color


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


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

    b1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.18), SLIDE_H)
    b1.fill.solid()
    b1.fill.fore_color.rgb = TEAL
    b1.line.fill.background()

    b2 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.18), Inches(0), Inches(0.06), SLIDE_H)
    b2.fill.solid()
    b2.fill.fore_color.rgb = AMBER
    b2.line.fill.background()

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

    tbox = s1.shapes.add_textbox(Inches(0.9), Inches(1.45), Inches(11.5), Inches(1.5))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    tp = ttf.paragraphs[0]
    tp.text = "Artificial Intelligence Internship at\nAlpha Innovation Private Limited"
    tp.font.name = FONT_HEAD
    tp.font.size = Pt(38)
    tp.font.bold = True
    tp.font.color.rgb = WHITE

    sub = s1.shapes.add_textbox(Inches(0.9), Inches(3.25), Inches(11.2), Inches(0.7))
    stf = sub.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = "Project: Intelligent Document Classification System"
    sp.font.name = FONT_BODY
    sp.font.size = Pt(20)
    sp.font.color.rgb = RGBColor(251, 191, 36)

    details = [
        ("STUDENT & USN", "Abhishek Siddanna Badiger\nUSN / Reg. No: 23BTCE103"),
        ("ORGANIZATION", "Alpha Innovation Private Limited\nK R Puram, Bengaluru (Onsite)"),
        ("EXTERNAL GUIDE", "Nosina Moses\nHead of Operations"),
        ("DURATION", "1 Sep 2026 – 1 Mar 2027\n(First 3 Months Review)"),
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
        p2.font.size = Pt(13.5)
        p2.font.color.rgb = WHITE

    set_notes(
        s1,
        "Good morning everyone. I am Abhishek Siddanna Badiger, USN 23BTCE103, from Garden City University. "
        "I am presenting my AI internship work at Alpha Innovation Private Limited under my mentor Mr. Nosina Moses. "
        "My project is an Intelligent Document Classification System.",
    )

    # ------------------------------------------------------------------
    # SLIDE 2: Organization Profile & Role / Department Overview
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_header(
        s2,
        "Organization Profile & My Role",
        "About Alpha Innovation Private Limited and my internship responsibilities",
        2,
    )

    add_card(s2, 0.65, 1.55, 5.8, 5.0, "Company Profile", WHITE, TEAL)
    add_bullets(
        s2,
        0.95,
        2.25,
        5.2,
        4.0,
        [
            ("Company", "Alpha Innovation Private Limited"),
            ("Website", "www.alphainnovation.in"),
            ("Location", "K R Puram, Old Madras Road, Bengaluru"),
            ("Mentor", "Nosina Moses (Head of Operations)"),
            ("Duration", "6 Months Onsite (Sep 2026 – Mar 2027)"),
        ],
        font_size=14.5,
        space_after=15,
    )

    add_card(s2, 6.8, 1.55, 5.88, 5.0, "My Role & Department", WHITE, AMBER)
    add_bullets(
        s2,
        7.1,
        2.25,
        5.3,
        4.0,
        [
            ("Department", "Artificial Intelligence & Machine Learning"),
            ("Main Project", "Build an automatic document sorting prototype"),
            ("Daily Work", "Clean text data, train ML models, test accuracy"),
            ("Data Rule", "Use only public or sample data (no private data)"),
            ("Scope", "Educational prototype for the first 3 months"),
        ],
        font_size=14.5,
        space_after=15,
    )

    set_notes(
        s2,
        "I am doing a 6-month onsite AI internship at Alpha Innovation Private Limited in Bengaluru, guided by Nosina Moses. "
        "My job is to build an educational prototype that cleans text, trains ML models, and checks accuracy using safe sample data.",
    )

    # ------------------------------------------------------------------
    # SLIDE 3: Problem Statement & Objectives of the Internship
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_header(
        s3,
        "Problem Statement & Objectives",
        "Why we need automatic document sorting and what we set out to build",
        3,
    )

    add_card(s3, 0.65, 1.5, 12.03, 1.45, "The Problem", TEAL_SOFT, TEAL, TEAL)
    pb = s3.shapes.add_textbox(Inches(0.95), Inches(2.05), Inches(11.4), Inches(0.75))
    ptf = pb.text_frame
    ptf.word_wrap = True
    ptf.margin_left = ptf.margin_top = ptf.margin_right = ptf.margin_bottom = 0
    pp = ptf.paragraphs[0]
    pp.text = (
        "Companies get hundreds of invoices, resumes, legal contracts, and support tickets every day. "
        "Sorting them by hand is slow and causes mistakes. Our system reads the text and sorts each document automatically."
    )
    pp.font.name = FONT_BODY
    pp.font.size = Pt(15)
    pp.font.color.rgb = NAVY

    objectives = [
        ("1. Learn AI & NLP Basics", "Understand how computers read, clean, and understand text documents.", TEAL),
        ("2. Clean & Prepare Text", "Remove junk (links, numbers, symbols) and turn words into numbers (TF-IDF).", AMBER),
        ("3. Train & Compare Models", "Test 4 ML models on the same data to see which one works best.", TEAL),
        ("4. Test & Demo Properly", "Check scores with unit tests and build a simple web demo.", AMBER),
    ]
    positions = [(0.65, 3.25), (6.8, 3.25), (0.65, 5.05), (6.8, 5.05)]
    for (title, desc, col), (x, y) in zip(objectives, positions):
        add_card(s3, x, y, 5.88, 1.55, title, WHITE, col)
        tb = s3.shapes.add_textbox(Inches(x + 0.24), Inches(y + 0.62), Inches(5.4), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = desc
        p.font.name = FONT_BODY
        p.font.size = Pt(14)
        p.font.color.rgb = SLATE

    set_notes(
        s3,
        "Sorting documents manually takes too much time. Our goal is simple: clean the text, convert words into numbers, "
        "test 4 machine learning models, and build an easy-to-use demo.",
    )

    # ------------------------------------------------------------------
    # SLIDE 4: System Architecture & 8-Step Workflow
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_header(
        s4,
        "How It Works (8-Step Workflow)",
        "Simple step-by-step path from raw document to predicted category",
        4,
    )

    steps = [
        ("1", "Load Data", "Read CSV, folders, or sample texts"),
        ("2", "Clean Text", "Lowercase; remove URLs & numbers"),
        ("3", "Split Words", "Remove common words like 'the', 'is'"),
        ("4", "Make Numbers", "Convert words to TF-IDF scores"),
        ("5", "Split Data", "75% for training, 25% for testing"),
        ("6", "Train Models", "Train 4 ML classifiers"),
        ("7", "Check Scores", "Measure Accuracy, Precision, Recall, F1"),
        ("8", "Tune Settings", "Find best settings with 3-fold CV"),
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
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY

        db = s4.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.68), Inches(2.4), Inches(0.75))
        dtf = db.text_frame
        dtf.word_wrap = True
        dtf.margin_left = dtf.margin_top = dtf.margin_right = dtf.margin_bottom = 0
        dp = dtf.paragraphs[0]
        dp.text = desc
        dp.font.name = FONT_BODY
        dp.font.size = Pt(12.5)
        dp.font.color.rgb = SLATE

        if col < 3:
            ar = s4.shapes.add_textbox(Inches(x + 2.76), Inches(y + 0.55), Inches(0.32), Inches(0.4))
            atf = ar.text_frame
            ap = atf.paragraphs[0]
            ap.alignment = PP_ALIGN.CENTER
            ap.text = "→"
            ap.font.size = Pt(18)
            ap.font.bold = True
            ap.font.color.rgb = MUTED

    add_card(s4, 0.65, 5.65, 12.03, 1.0, "One Combined Pipeline", TEAL_SOFT, TEAL, TEAL)
    nt = s4.shapes.add_textbox(Inches(0.95), Inches(6.14), Inches(11.4), Inches(0.4))
    ntf = nt.text_frame
    ntf.word_wrap = True
    ntf.margin_left = ntf.margin_top = ntf.margin_right = ntf.margin_bottom = 0
    np_ = ntf.paragraphs[0]
    np_.text = (
        "We pack the text cleaner and the ML model together in one scikit-learn Pipeline so training and live prediction "
        "always follow the exact same rules."
    )
    np_.font.name = FONT_BODY
    np_.font.size = Pt(13)
    np_.font.color.rgb = NAVY

    set_notes(
        s4,
        "These 8 simple steps show how a document gets sorted: load the text, clean it, remove filler words, turn words into TF-IDF numbers, "
        "split 75% for training and 25% for testing, train 4 models, check accuracy, and tune settings. Putting cleaning and model in one Pipeline keeps everything consistent.",
    )

    # ------------------------------------------------------------------
    # SLIDE 5: Tools & Technologies Used
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_header(
        s5,
        "Tools & Technologies Used",
        "Simple, industry-standard Python tools used to build and run the project",
        5,
    )

    tools = [
        ("Python 3", "Main Language", "Runs the entire project, CLI commands, and automated tests."),
        ("NLTK & Regex", "Text Cleaning", "Removes links, punctuation, numbers, and common stop words."),
        ("scikit-learn", "Machine Learning", "Builds TF-IDF vectors, trains all 4 models, and computes scores."),
        ("pandas & NumPy", "Data Tables", "Loads CSV files and handles numeric arrays quickly."),
        ("pypdf & joblib", "Files & Saving", "Reads text from uploaded .pdf files and saves trained models."),
        ("Flask + .bat", "Live Web Demo", "Simple browser UI started with one double-click on start_dev_server.bat."),
    ]
    for i, (name, role, desc) in enumerate(tools):
        row = i // 3
        col = i % 3
        x = 0.65 + col * 4.1
        y = 1.55 + row * 2.55
        add_card(s5, x, y, 3.82, 2.25, name, WHITE, TEAL if row == 0 else AMBER)

        tag = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x + 0.24), Inches(y + 0.62), Inches(1.75), Inches(0.32))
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

        tb = s5.shapes.add_textbox(Inches(x + 0.24), Inches(y + 1.08), Inches(3.34), Inches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = desc
        p.font.name = FONT_BODY
        p.font.size = Pt(13)
        p.font.color.rgb = SLATE

    set_notes(
        s5,
        "We used Python 3 along with NLTK for cleaning text, scikit-learn for machine learning, pandas for CSV files, pypdf to read PDF uploads, "
        "joblib to save models, and Flask with a .bat file to open the demo in one click.",
    )

    # ------------------------------------------------------------------
    # SLIDE 6: Tasks Executed & 6-Month Timeline
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_header(
        s6,
        "Work Completed & 6-Month Plan",
        "Progress in Months 1–3 and upcoming work for Months 4–6",
        6,
    )

    add_card(s6, 0.65, 1.55, 5.85, 5.0, "Done So Far: Months 1–3 (Sep – Nov 2026)", WHITE, GREEN)
    add_bullets(
        s6,
        0.95,
        2.25,
        5.25,
        4.0,
        [
            ("Month 1 (Sep)", "Learned AI/ML basics, Python for data science, and NLP concepts."),
            ("Month 2 (Oct)", "Prepared datasets, text cleaning, word splitting, and TF-IDF features."),
            ("Month 3 (Nov)", "Built the classifier, tested 4 models, wrote 8 unit tests, and created the web demo."),
        ],
        font_size=14.5,
        space_after=18,
    )

    add_card(s6, 6.82, 1.55, 5.85, 5.0, "Next Plan: Months 4–6 (Dec 2026 – Feb 2027)", WHITE, AMBER)
    add_bullets(
        s6,
        7.12,
        2.25,
        5.25,
        4.0,
        [
            ("Month 4 (Dec)", "Improve accuracy, tune model settings, and study misclassified examples."),
            ("Month 5 (Jan)", "Test on larger real-world public datasets and try OCR / deep learning."),
            ("Month 6 (Feb)", "Final testing, mentor review, and final internship completion report."),
        ],
        font_size=14.5,
        space_after=18,
    )

    set_notes(
        s6,
        "In the first 3 months, I learned Python and NLP, prepared the data, trained 4 models, wrote 8 unit tests, and built the web demo. "
        "In the next 3 months, I will tune the models on larger public datasets, explore OCR for scanned files, and finish the final review.",
    )

    # ------------------------------------------------------------------
    # SLIDE 7: Modules Developed & Key Contributions
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_header(
        s7,
        "Modules Developed",
        "Key building blocks created in doc_classifier.py and the web app",
        7,
    )

    modules = [
        ("1. Text Cleaner", "clean_text() & tokenize() clean raw text and remove filler words.", TEAL),
        ("2. Data Loaders", "Reads documents from folders, CSV files, or built-in sample data.", TEAL),
        ("3. PDF Reader", "extract_text_from_pdf() lets users upload .pdf files directly.", TEAL),
        ("4. Model Trainer", "Trains and compares Naive Bayes, Logistic Regression, SVM & Random Forest.", AMBER),
        ("5. Command Line Tool", "Supports compare, train, and predict commands with saved models.", AMBER),
        ("6. One-Click Web App", "Auto-loads a sample prediction, accuracy table, and tests on startup.", AMBER),
    ]
    for i, (m_title, m_desc, m_col) in enumerate(modules):
        row = i // 2
        col = i % 2
        x = 0.65 + col * 6.15
        y = 1.5 + row * 1.75
        add_card(s7, x, y, 5.88, 1.52, m_title, WHITE, m_col)
        tb = s7.shapes.add_textbox(Inches(x + 0.24), Inches(y + 0.6), Inches(5.4), Inches(0.8))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.text = m_desc
        p.font.name = FONT_BODY
        p.font.size = Pt(13.5)
        p.font.color.rgb = SLATE

    set_notes(
        s7,
        "Here are the 6 main parts I built: text cleaning, data loaders, PDF text extraction, 4-model training and comparison, "
        "the CLI tool, and the auto-loaded Flask web dashboard.",
    )

    # ------------------------------------------------------------------
    # SLIDE 8: Results & Performance Outcomes
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_header(
        s8,
        "Results & Model Comparison",
        "Comparing all 4 algorithms on the same 75% / 25% split",
        8,
    )

    add_card(s8, 0.65, 1.5, 6.2, 5.2, None, WHITE, None)
    chart_data = CategoryChartData()
    chart_data.categories = ["Naive Bayes", "Logistic Reg.", "Linear SVM", "Random Forest"]
    chart_data.add_series("Test F1 (%)", (100.0, 100.0, 100.0, 100.0))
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
    chart.chart_title.text_frame.text = "F1-Score (%) Across 4 Models — 200-Doc Dataset"
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(12.5)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.font.size = Pt(10.5)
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

    add_card(s8, 7.15, 1.5, 5.53, 5.2, "What These Results Tell Us", WHITE, TEAL)
    add_bullets(
        s8,
        7.45,
        2.2,
        4.95,
        4.2,
        [
            ("Why 4 Models?", "Instead of guessing one model, we test 4 different types and compare scores fairly."),
            ("High Accuracy", "All 4 models scored 100% on our 120-doc smoke test and 200-doc benchmark split."),
            ("Speed Difference", "Naive Bayes, SVM & Logistic Regression take ~15–21 ms; Random Forest takes ~186 ms."),
            ("Why Logistic Regression?", "It is fast and gives clear confidence percentages (e.g., 64% Invoice)."),
            ("Honest Note", "Sample datasets prove the code works; real-world accuracy needs messy real documents."),
        ],
        font_size=13,
        space_after=11,
    )

    set_notes(
        s8,
        "On this slide, you can see all 4 models compared fairly on the same data. All four scored 100% on the test split, "
        "and Logistic Regression is great for our demo because it is fast and shows clear confidence percentages. "
        "We also note honestly that sample scores prove the pipeline works, while real documents will be tested next.",
    )

    # ------------------------------------------------------------------
    # SLIDE 9: Testing, Verification & Live Proof
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_header(
        s9,
        "Testing & Live Demo Readiness",
        "All 8 automated unit tests and PDF/text checks passed locally",
        9,
    )

    rows_data = [
        ("1", "Text cleaning removes links, digits & symbols", "PASSED"),
        ("2", "Tokenizer removes stop words & keeps key words", "PASSED"),
        ("3", "Sample generator makes 40 docs (10 per class)", "PASSED"),
        ("4", "Folder loader reads 2 categories (a & b)", "PASSED"),
        ("5", "Save model with joblib, reload & predict 3 classes", "PASSED"),
        ("6", "Metrics return 1.0 when all predictions are right", "PASSED"),
        ("7", "Metrics return 0.5 accuracy when half are right", "PASSED"),
        ("8", "Model comparison returns all 4 models", "PASSED"),
    ]
    tbl_shape = s9.shapes.add_table(9, 3, Inches(0.65), Inches(1.5), Inches(7.75), Inches(5.1))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(0.55)
    tbl.columns[1].width = Inches(5.85)
    tbl.columns[2].width = Inches(1.35)

    headers = ["#", "Automated Unit Test Case", "Status"]
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = FONT_HEAD
        p.font.size = Pt(12)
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
            p.font.size = Pt(12)
            p.font.bold = c_idx == 2
            p.font.color.rgb = GREEN if c_idx == 2 else NAVY
            if c_idx in (0, 2):
                p.alignment = PP_ALIGN.CENTER

    add_card(s9, 8.65, 1.5, 4.03, 5.1, "Ready for Live Demo", WHITE, GREEN)
    add_bullets(
        s9,
        8.92,
        2.2,
        3.5,
        4.1,
        [
            ("8 / 8 Unit Tests", "Passed locally in 0.28s."),
            ("PDF Upload Tested", "Reads & classifies uploaded .pdf files."),
            ("1-Click Start", "Double-click start_dev_server.bat."),
            ("Auto-Loaded UI", "Opens browser with live demo, table & tests ready."),
        ],
        font_size=13.5,
        space_after=15,
    )

    set_notes(
        s9,
        "Here are all 8 automated unit tests from our report—every single one passes locally in under a second. "
        "We also tested PDF file uploads and built start_dev_server.bat so we can open the live dashboard anytime during Q&A.",
    )

    # ------------------------------------------------------------------
    # SLIDE 10: Key Learnings & Challenges Faced (No Conclusion Block)
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_header(
        s10,
        "Key Learnings, Challenges & Next Steps",
        "What I learned during the first 3 months and what comes next",
        10,
    )

    cols = [
        (
            "What I Learned",
            TEAL,
            [
                ("End-to-End NLP", "How to clean raw text, turn it into numbers, and train ML models."),
                ("Multiple Metrics", "Why Precision, Recall & F1 matter, not just Accuracy alone."),
                ("Fair Testing", "Using fixed seeds (42) and unit tests keeps results repeatable."),
                ("Safe Data Habits", "Never use private data; always report limits honestly."),
            ],
        ),
        (
            "Challenges Solved",
            AMBER,
            [
                ("Messy Text", "Handled links, numbers & extra spaces with clean_text()."),
                ("Keeping Steps Same", "Bundled cleaner + model in one Pipeline so training & prediction match."),
                ("PDF Support", "Added pypdf extraction so users can upload real .pdf files."),
                ("Easy Demo Setup", "Created start_dev_server.bat for one-click startup."),
            ],
        ),
        (
            "Future Improvements",
            NAVY,
            [
                ("Add OCR", "Support scanned image PDFs that do not have selectable text."),
                ("Try Transformers", "Test deep-learning models (like BERT) for better context."),
                ("Larger Datasets", "Test on bigger public datasets from different sources."),
                ("Live Deployment", "Expand the Flask POC into a full web service."),
            ],
        ),
    ]

    for idx, (c_title, c_col, c_items) in enumerate(cols):
        x = 0.65 + idx * 4.1
        add_card(s10, x, 1.55, 3.82, 5.05, c_title, WHITE, c_col)
        add_bullets(s10, x + 0.24, 2.25, 3.34, 4.15, c_items, font_size=13, space_after=14)

    set_notes(
        s10,
        "To wrap up: I learned the full NLP workflow, how to compare models fairly, and how to test safely. "
        "We solved challenges around messy text, consistent pipelines, PDF uploads, and one-click startup. "
        "Next steps include adding OCR for scanned PDFs and testing transformer models. Thank you — I am ready for your questions and the live demo.",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_path))
    print(f"Saved simplified 10-slide presentation to {output_path}")


if __name__ == "__main__":
    build_deck(Path(__file__).parent / "Internship_Presentation_Alpha_Innovation.pptx")
