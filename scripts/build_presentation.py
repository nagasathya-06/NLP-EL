import os
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

os.makedirs("presentation", exist_ok=True)

# Theme palette: Deep Navy + Teal/Blue Accent + Clean Off-White
NAVY = RGBColor(15, 23, 42)        # #0F172A
SLATE = RGBColor(51, 65, 85)       # #334155
MUTED = RGBColor(100, 116, 139)    # #64748B
BLUE = RGBColor(37, 99, 235)       # #2563EB
TEAL = RGBColor(13, 148, 136)      # #0D9488
AMBER = RGBColor(217, 119, 6)      # #D97706
BG_LIGHT = RGBColor(248, 250, 252) # #F8FAFC
CARD_BG = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)   # #CBD5E1
WHITE = RGBColor(255, 255, 255)
SOFT_BLUE = RGBColor(239, 246, 255)
SOFT_TEAL = RGBColor(240, 253, 250)

FONT_HEAD = "Segoe UI"
FONT_BODY = "Segoe UI"


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title, subtitle="", slide_num=None):
    # Top thin accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()

    # Title box
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.22), Inches(11.6), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_HEAD
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.74), Inches(11.6), Inches(0.32))
        stf = sb.text_frame
        stf.word_wrap = True
        stf.margin_left = stf.margin_top = stf.margin_right = stf.margin_bottom = 0
        sp = stf.paragraphs[0]
        sr = sp.add_run()
        sr.text = subtitle
        sr.font.name = FONT_BODY
        sr.font.size = Pt(12.5)
        sr.font.color.rgb = MUTED

    # Divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.10), Inches(12.23), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Footer
    ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.15), Inches(10.0), Inches(0.28))
    ftf = ft.text_frame
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "NLP Experiential Learning (Phase 1)  |  Telugu Wikipedia Corpus  |  github.com/nagasathya-06/NLP-EL"
    fr.font.name = FONT_BODY
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = MUTED

    if slide_num is not None:
        sn = slide.shapes.add_textbox(Inches(12.0), Inches(7.15), Inches(0.8), Inches(0.28))
        st = sn.text_frame
        sp2 = st.paragraphs[0]
        sp2.alignment = PP_ALIGN.RIGHT
        sr2 = sp2.add_run()
        sr2.text = f"{slide_num} / 13"
        sr2.font.name = FONT_BODY
        sr2.font.size = Pt(9.5)
        sr2.font.bold = True
        sr2.font.color.rgb = MUTED


def add_card(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER, radius=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    card = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if radius:
        card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(1)
    else:
        card.line.fill.background()
    return card


def add_bullets(slide, left, top, width, height, title=None, bullets=None, title_color=BLUE, font_size=13):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    first = True
    if title:
        p = tf.paragraphs[0]
        first = False
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = title
        r.font.name = FONT_HEAD
        r.font.size = Pt(font_size + 2)
        r.font.bold = True
        r.font.color.rgb = title_color

    for b in (bullets or []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(5)
        p.line_spacing = 1.15
        if isinstance(b, tuple):
            lead, body = b
            r1 = p.add_run()
            r1.text = "• " + lead + " "
            r1.font.name = FONT_BODY
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY

            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_BODY
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = SLATE
        else:
            r1 = p.add_run()
            r1.text = "• " + b
            r1.font.name = FONT_BODY
            r1.font.size = Pt(font_size)
            r1.font.color.rgb = SLATE


def add_kpi(slide, left, top, width, height, value, label, sub="", accent=BLUE):
    add_card(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(0.08), Inches(height))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.10), Inches(width - 0.22), Inches(height - 0.16))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = value
    r1.font.name = FONT_HEAD
    r1.font.size = Pt(20)
    r1.font.bold = True
    r1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.space_before = Pt(2)
    r2 = p2.add_run()
    r2.text = label
    r2.font.name = FONT_BODY
    r2.font.size = Pt(11)
    r2.font.bold = True
    r2.font.color.rgb = accent

    if sub:
        p3 = tf.add_paragraph()
        p3.space_before = Pt(1)
        r3 = p3.add_run()
        r3.text = sub
        r3.font.name = FONT_BODY
        r3.font.size = Pt(9.5)
        r3.font.color.rgb = MUTED


def add_image_fit(slide, img_path, left, top, max_width, max_height):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_width / iw, max_height / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_width - w) / 2
    y = top + (max_height - h) / 2
    slide.shapes.add_picture(img_path, Inches(x), Inches(y), Inches(w), Inches(h))


def add_styled_table(slide, left, top, width, height, headers, rows, font_size=11.5):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
        r = p.add_run()
        r.text = h
        r.font.name = FONT_HEAD
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for i, row in enumerate(rows):
        bg = CARD_BG if i % 2 == 0 else BG_LIGHT
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.RIGHT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_BODY
            r.font.size = Pt(font_size)
            r.font.bold = (j == 0 or j == len(row) - 1)
            r.font.color.rgb = NAVY if j == 0 else SLATE
    return shape


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    notes_slide.notes_text_frame.text = text


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

# ==============================================================================
# SLIDE 1: TITLE SLIDE
# ==============================================================================
s1 = prs.slides.add_slide(blank)
set_slide_bg(s1, NAVY)

accent_strip = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.22), Inches(7.5))
accent_strip.fill.solid()
accent_strip.fill.fore_color.rgb = BLUE
accent_strip.line.fill.background()

badge = add_card(s1, 0.9, 1.15, 4.1, 0.42, fill_color=BLUE, border_color=None)
btf = badge.text_frame
bp = btf.paragraphs[0]
bp.alignment = PP_ALIGN.CENTER
br = bp.add_run()
br.text = "NLP EXPERIENTIAL LEARNING  •  PHASE 1"
br.font.name = FONT_HEAD
br.font.size = Pt(11.5)
br.font.bold = True
br.font.color.rgb = WHITE

tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.85), Inches(11.5), Inches(2.1))
tf = tb.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
r = p.add_run()
r.text = "Telugu Text Corpus Engineering,\nCleaning & Statistical Profiling"
r.font.name = FONT_HEAD
r.font.size = Pt(40)
r.font.bold = True
r.font.color.rgb = WHITE

p2 = tf.add_paragraph()
p2.space_before = Pt(14)
r2 = p2.add_run()
r2.text = "Building a 48.4M-Token, 5.08M-Sentence Clean Telugu Corpus from Wikipedia for Downstream Modeling"
r2.font.name = FONT_BODY
r2.font.size = Pt(17)
r2.font.color.rgb = RGBColor(148, 163, 184)

# Summary pills at bottom
kpis_s1 = [
    ("130,248", "Articles Processed"),
    ("48.43M", "Cleaned Tokens (v2)"),
    ("2.21M", "Unique Word Types"),
    ("5.08M", "Segmented Sentences"),
]
for idx, (val, lbl) in enumerate(kpis_s1):
    x = 0.9 + idx * 2.95
    c = add_card(s1, x, 4.55, 2.7, 1.15, fill_color=RGBColor(30, 41, 59), border_color=RGBColor(51, 65, 85))
    kt = s1.shapes.add_textbox(Inches(x + 0.18), Inches(4.72), Inches(2.35), Inches(0.85))
    ktf = kt.text_frame
    kp1 = ktf.paragraphs[0]
    kr1 = kp1.add_run()
    kr1.text = val
    kr1.font.name = FONT_HEAD
    kr1.font.size = Pt(24)
    kr1.font.bold = True
    kr1.font.color.rgb = RGBColor(96, 165, 250)
    kp2 = ktf.add_paragraph()
    kr2 = kp2.add_run()
    kr2.text = lbl
    kr2.font.name = FONT_BODY
    kr2.font.size = Pt(11.5)
    kr2.font.color.rgb = RGBColor(203, 213, 225)

meta = s1.shapes.add_textbox(Inches(0.9), Inches(6.2), Inches(11.5), Inches(0.8))
mtf = meta.text_frame
mp = mtf.paragraphs[0]
mr = mp.add_run()
mr.text = "Department of CSE / 5th Semester NLP   |   Team: [Add Team Member Names]   |   Repo: github.com/nagasathya-06/NLP-EL"
mr.font.name = FONT_BODY
mr.font.size = Pt(12)
mr.font.color.rgb = RGBColor(148, 163, 184)

set_notes(s1, "Welcome everyone. Today we present Phase 1 of our NLP Experiential Learning project focused on Telugu.")

# ==============================================================================
# SLIDE 2: LANGUAGE CHOICE & PROJECT OBJECTIVES
# ==============================================================================
s2 = prs.slides.add_slide(blank)
set_slide_bg(s2, BG_LIGHT)
add_header(s2, "1. Language Choice & Phase-1 Objectives", "Why Telugu (te) and why clean corpus engineering matters before modeling", 2)

add_card(s2, 0.55, 1.32, 5.95, 5.55)
add_bullets(
    s2, 0.78, 1.50, 5.5, 5.2,
    title="Why Telugu (తెలుగు)?",
    title_color=BLUE,
    font_size=13.5,
    bullets=[
        ("Dravidian Language:", "Spoken across Andhra Pradesh & Telangana; rich literary and encyclopedic footprint."),
        ("Agglutinative Morphology:", "Case markers & postpositions attach directly to stems (గ్రామం -> గ్రామంలో -> గ్రామానికి), inflating surface word types."),
        ("Abugida Script (U+0C00–U+0C7F):", "Combines base consonants with dependent matras, virama (్), and anusvara (ం) into multi-codepoint orthographic aksharas."),
        ("NLP Challenge:", "English-centric tokenizers & naive period-splitters fail on Telugu conjuncts, ZWNJ, and traditional abbreviations (కి.మీ., డా||)."),
    ],
)

add_card(s2, 6.80, 1.32, 5.98, 5.55)
add_bullets(
    s2, 7.03, 1.50, 5.5, 5.2,
    title="Phase-1 Scope (Steps 1–10)",
    title_color=TEAL,
    font_size=13.5,
    bullets=[
        ("Acquire & Standardize:", "Extract plain UTF-8, LF-only text from Telugu Wikipedia XML dump."),
        ("Type-Token & Coverage (v1):", "Measure corpus size (tokens), vocabulary (types), Zipf curve, and 10%–99% coverage thresholds."),
        ("Experiment -> Observe -> Infer:", "Audit raw outputs via Character Census & KWIC probes to catch hidden markup and encoding noise."),
        ("Iterate (v2) & Segment:", "Re-clean systematically, split paragraphs into 1-sentence-per-line format, and profile word/sentence lengths."),
        ("Interactive App & Report:", "Build a reproducible pipeline, visualizations, technical report, and Streamlit dashboard ready for Phase 2."),
    ],
)
set_notes(s2, "Explain why Telugu was chosen and why morphological richness makes Type-Token and cleaning critical.")

# ==============================================================================
# SLIDE 3: END-TO-END WORKFLOW ARCHITECTURE
# ==============================================================================
s3 = prs.slides.add_slide(blank)
set_slide_bg(s3, BG_LIGHT)
add_header(s3, "2. End-to-End Phase-1 Engineering Pipeline", "Decoupled offline batch pipeline feeding precomputed analytics & interactive dashboard", 3)

stages = [
    ("Step 1: Raw Dump", "tewiki XML.bz2\n269 MB | 130,248 pages\n(wikireader.py)", NAVY),
    ("Step 2: Clean v1", "Strip templates, tables,\nrefs, links, HTML\n(cleaner.py)", SLATE),
    ("Step 3: Diagnostics", "Char Census (3,408 cp)\n6 KWIC probes + v1 TTR\n(char_census, kwic_multi)", AMBER),
    ("Step 4: Clean v2", "Fix unescape order, NFC,\nZWNJ, table leaks\n(cleaner_v2.py)", BLUE),
    ("Step 5: Profiling", "48.43M tokens, Zipf,\ncoverage curves\n(type_token_v2.py)", BLUE),
    ("Step 6: Segmentation", "Protect abbrevs/decimals\n5.08M sentences (1/line)\n(segment_sentences.py)", TEAL),
    ("Step 7: Lengths & UI", "Codepoints & aksharas\n6 plots + Dashboard\n(analyze_lengths, app)", TEAL),
]

for i, (st_title, st_body, col) in enumerate(stages):
    row = i // 4
    col_idx = i % 4
    x = 0.65 + col_idx * 3.10
    y = 1.55 + row * 2.45
    card = add_card(s3, x, y, 2.75, 1.85, fill_color=CARD_BG, border_color=col)
    hdr = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(2.75), Inches(0.45))
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = col
    hdr.line.fill.background()
    htf = hdr.text_frame
    hp = htf.paragraphs[0]
    hp.alignment = PP_ALIGN.CENTER
    hr = hp.add_run()
    hr.text = st_title
    hr.font.name = FONT_HEAD
    hr.font.size = Pt(12.5)
    hr.font.bold = True
    hr.font.color.rgb = WHITE

    bt = s3.shapes.add_textbox(Inches(x + 0.12), Inches(y + 0.56), Inches(2.51), Inches(1.18))
    btf = bt.text_frame
    btf.word_wrap = True
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    bp.line_spacing = 1.2
    br = bp.add_run()
    br.text = st_body
    br.font.name = FONT_BODY
    br.font.size = Pt(11.5)
    br.font.color.rgb = SLATE

# Callout box in bottom-right slot (row 1, col 3)
x_box = 0.65 + 3 * 3.10
y_box = 1.55 + 2.45
add_card(s3, x_box, y_box, 2.75, 1.85, fill_color=SOFT_BLUE, border_color=BLUE)
add_bullets(
    s3, x_box + 0.10, y_box + 0.08, 2.55, 1.72,
    title="Design Principle",
    title_color=BLUE,
    font_size=10.2,
    bullets=[
        "1 GB corpus processed offline once.",
        "Dashboard loads JSON/TSV summaries in <1s.",
        "Deterministic & reproducible scripts.",
    ],
)
set_notes(s3, "Walk through the 7 pipeline stages from raw XML bz2 to the interactive dashboard.")

# ==============================================================================
# SLIDE 4: CORPUS ACQUISITION & ENCODING VERIFICATION
# ==============================================================================
s4 = prs.slides.add_slide(blank)
set_slide_bg(s4, BG_LIGHT)
add_header(s4, "3. Corpus Acquisition & Format Verification (Step 3)", "Streaming extraction from Telugu Wikipedia dump with strict UTF-8 & LF checks", 4)

add_kpi(s4, 0.55, 1.35, 2.9, 1.25, "130,248", "XML Articles Scanned", "ns == 0, redirects excluded", BLUE)
add_kpi(s4, 3.65, 1.35, 2.9, 1.25, "130,154", "Articles Retained (v2)", "99.93% retention rate", TEAL)
add_kpi(s4, 6.75, 1.35, 2.9, 1.25, "1,001.4 MB", "Plain Text Size (v2)", "From 269 MB .xml.bz2", BLUE)
add_kpi(s4, 9.85, 1.35, 2.93, 1.25, "UTF-8 / LF", "Encoding & Line Endings", "0 CR (\\r) | No BOM | 0 errors", TEAL)

add_card(s4, 0.55, 2.85, 6.0, 4.0)
add_bullets(
    s4, 0.78, 3.02, 5.55, 3.7,
    title="Extraction Pipeline (wikireader.py)",
    title_color=NAVY,
    font_size=13,
    bullets=[
        ("Streaming XML Parse:", "Uses bz2.open + ET.iterparse with elem.clear() to process 269 MB compressed XML with minimal RAM."),
        ("Namespace Filtering:", "Keeps only ns == '0' encyclopedia articles; drops Talk, User, Template, Category, and File pages."),
        ("Redirect Filtering:", "Skips #redirect and localized Telugu #దారిమార్పు stubs."),
        ("Per-Article Audit Log:", "article_stats_v2.tsv records raw vs. clean Telugu character counts and unclosed-block events (110 total)."),
    ],
)

add_card(s4, 6.78, 2.85, 6.0, 4.0)
add_bullets(
    s4, 7.01, 3.02, 5.55, 3.7,
    title="Format & Encoding Checks (check_clean.py / check_v2.py)",
    title_color=TEAL,
    font_size=13,
    bullets=[
        ("Binary Byte-Level Audit:", "Scans raw bytes for carriage returns (b'\\r') -> verified 0 occurrences (pure Unix LF \\n)."),
        ("BOM Absence:", "Verified file does not start with UTF-8 BOM (\\xef\\xbb\\xbf) and stripped 2,248 inline U+FEFF bytes."),
        ("Strict UTF-8 Validation:", "Full-corpus data.decode('utf-8') succeeds with zero replacement characters or encoding errors."),
        ("Git Hygiene:", "Large raw/clean files (>100 MB) are excluded via .gitignore; 2,000-line preview slices are committed."),
    ],
)
set_notes(s4, "Cover Step 3: how we extracted plain text from XML, filtered redirects, and programmatically verified UTF-8, no BOM, and LF line endings.")

# ==============================================================================
# SLIDE 5: DIAGNOSTIC OBSERVATIONS ON BASELINE v1
# ==============================================================================
s5 = prs.slides.add_slide(blank)
set_slide_bg(s5, BG_LIGHT)
add_header(s5, "4. Scientific Error Analysis on Baseline v1 (Steps 6 & 7)", "Using Character Census (3,408 codepoints) and KWIC Probes to catch silent noise", 5)

add_card(s5, 0.55, 1.35, 7.25, 5.5)
add_bullets(
    s5, 0.78, 1.52, 6.8, 5.2,
    title="Five Major Issues Uncovered in v1 (tewiki_clean.txt)",
    title_color=AMBER,
    font_size=12.8,
    bullets=[
        ("1. HTML-Unescape Pass-Order Bug:", "Tag regex ran BEFORE html.unescape(text), allowing double-escaped ContentTranslation <section rel='cx:Placeholder'> tags (336 hits) to survive."),
        ("2. Leaked Wiki Tables & Inline Headings:", "1,716 lines with align=/bgcolor=/colspan= and 185 concatenated headings (==ఉల్లేఖనలు====మరింత చదవడానికి==) escaped whole-line regexes."),
        ("3. MediaWiki Magic Words & Citations:", "137 directives (__NOTOC__, __NOEDITSECTION__), #cite_note-* anchors, and single-brace typos ({Sfn|...}}) polluted tokens."),
        ("4. Invisible Unicode & ZWNJ Inflation:", "116,967 NBSPs (U+00A0), 6,218 ZWSP/BOMs, and 909,814 ZWNJs (U+200C) split identical words (నెట్‌వర్క్ vs. నెట్వర్క్, trailing రోషన్‌)."),
        ("5. Non-Telugu Bibliography Lines:", "English citations & Latin reference lists accounted for 632,662 Latin-only tokens (1.3% of v1 corpus)."),
    ],
)

add_card(s5, 8.05, 1.35, 4.73, 2.6, fill_color=SOFT_BLUE, border_color=BLUE)
add_bullets(
    s5, 8.23, 1.50, 4.38, 2.35,
    title="Empirical ZWNJ Ablation Finding",
    title_color=BLUE,
    font_size=12.5,
    bullets=[
        ("Types containing U+200C:", "178,006 types (838,031 tokens)"),
        ("After ZWNJ normalization:", "54,652 duplicate word types collapsed immediately!"),
        ("Inference:", "ZWNJ is a glyph-ligature hint, not phonemic; removing it unifies Telugu vocabulary for Phase 2."),
    ],
)

add_card(s5, 8.05, 4.15, 4.73, 2.7, fill_color=CARD_BG, border_color=BORDER)
add_bullets(
    s5, 8.23, 4.30, 4.38, 2.45,
    title="Diagnostic Scripts Built",
    title_color=NAVY,
    font_size=12.5,
    bullets=[
        ("char_census.py:", "Ranked all 3,408 codepoints across 385.2M characters."),
        ("kwic_multi.py:", "Reservoir-sampled 30 KWIC contexts each for |, [, _, &, =, and ZWNJ."),
        ("trace_steps.py / audit.py:", "Tracked Telugu character retention across every regex step."),
    ],
)
set_notes(s5, "Highlight the Science mindset (Step 6): we didn't stop after v1; char_census and KWIC exposed 5 concrete issues, especially the 54,652-type ZWNJ discovery.")

# ==============================================================================
# SLIDE 6: ITERATIVE RE-CLEANING (v1 -> v2) RESULTS
# ==============================================================================
s6 = prs.slides.add_slide(blank)
set_slide_bg(s6, BG_LIGHT)
add_header(s6, "5. Iterative Re-Cleaning Impact: v1 vs. v2", "cleaner_v2.py eliminated markup leaks and halved Latin noise while rescuing Telugu text", 6)

add_styled_table(
    s6, 0.55, 1.35, 6.25, 5.5,
    headers=["Artifact / Metric", "Baseline (v1)", "Refined (v2)", "Impact"],
    rows=[
        ["Telugu Script Share", "80.27%", "81.07%", "+0.80 pp (309.58M)"],
        ["Latin Script Share", "0.92%", "0.46%", "-50.0%"],
        ["Distinct Codepoints", "3,408", "3,113", "-295 noise chars"],
        ["Magic Words (__NOTOC__)", "137", "0", "-100%"],
        ["ZWNJ (U+200C)", "909,814", "0", "-100%"],
        ["NBSP (U+00A0)", "116,967", "0", "-100%"],
        ["ZWSP / Inline BOM", "6,218", "0", "-100%"],
        ["Inline Wiki Headings", "185", "0", "-100%"],
        ["Table Attributes (align=)", "1,716", "0", "-100%"],
        ["<section> & #cite_note", "346", "0", "-100%"],
        ["Pipe Characters (|)", "17,907", "7,147", "-60.1% (డా||, verse)"],
    ],
    font_size=11,
)

add_card(s6, 7.02, 1.35, 5.76, 5.5)
add_image_fit(s6, "plots/04_script_composition.png", 7.12, 1.48, 5.56, 3.6)
add_bullets(
    s6, 7.18, 5.15, 5.45, 1.6,
    title="Key Observation",
    title_color=TEAL,
    font_size=11.5,
    bullets=[
        "Clean Telugu character count actually increased (309.21M -> 309.58M) by rescuing Telugu prose trapped inside escaped markup.",
        "Telugu-only tokens now represent 93.3% of all corpus tokens.",
    ],
)
set_notes(s6, "Show concrete before-and-after metrics proving that v2 cleaning worked without losing real Telugu content.")

# ==============================================================================
# SLIDE 7: TYPE-TOKEN ANALYSIS (v2)
# ==============================================================================
s7 = prs.slides.add_slide(blank)
set_slide_bg(s7, BG_LIGHT)
add_header(s7, "6. Type-Token Analysis & Domain Insights (Step 4)", "101,371 spurious word types removed; agglutination & village-stub bias observed", 7)

add_kpi(s7, 0.55, 1.32, 2.9, 1.18, "48,430,782", "Corpus Size (Tokens)", "v1: 48.75M | Telugu: 45.19M", BLUE)
add_kpi(s7, 3.65, 1.32, 2.9, 1.18, "2,212,139", "Vocabulary (Types)", "v1: 2.31M (-101,371 types)", TEAL)
add_kpi(s7, 6.75, 1.32, 2.9, 1.18, "0.0457", "Type-Token Ratio (TTR)", "Telugu-only TTR: 0.0422", BLUE)
add_kpi(s7, 9.85, 1.32, 2.93, 1.18, "64.3%", "Hapax Legomena (freq=1)", "1,421,810 rare word types", AMBER)

add_card(s7, 0.55, 2.70, 6.95, 4.22)
add_image_fit(s7, "plots/03_top20_telugu_words.png", 0.65, 2.80, 6.75, 4.02)

add_card(s7, 7.70, 2.70, 5.08, 4.22)
add_bullets(
    s7, 7.90, 2.88, 4.68, 3.9,
    title="Observations & Inferences",
    title_color=NAVY,
    font_size=12.5,
    bullets=[
        ("High Hapax Rate (64.3%):", "Nearly two-thirds of unique word types appear once—characteristic of agglutinative Telugu suffixes and proper nouns."),
        ("Domain Skew Discovered:", "Top ranks are dominated by template-generated AP/Telangana village census stubs: నుండి (772k), గ్రామం (451k), దూరంలో (424k), కి.మీ (280k), హెక్టార్లు (204k)."),
        ("Latin Noise Halved:", "Latin-only tokens fell from 632,662 (1.3%) in v1 to 312,474 (0.6%) in v2."),
        ("Phase-2 Impact:", "High OOV sparsity means subword models (BPE / FastText) will outperform word-level models."),
    ],
)
set_notes(s7, "Point out the top-20 bar chart: explain why words like గ్రామం, దూరంలో, హెక్టార్లు rank so high due to Indian village census stubs on Telugu Wikipedia.")

# ==============================================================================
# SLIDE 8: ZIPF'S LAW & COVERAGE ANALYSIS
# ==============================================================================
s8 = prs.slides.add_slide(blank)
set_slide_bg(s8, BG_LIGHT)
add_header(s8, "7. Zipf's Law & Vocabulary Coverage Analysis (Step 5)", "Power-law rank-frequency distribution and heavy morphological tail", 8)

add_card(s8, 0.55, 1.32, 6.0, 3.65)
add_image_fit(s8, "plots/01_zipf_rank_frequency.png", 0.65, 1.40, 5.8, 3.5)

add_card(s8, 6.78, 1.32, 6.0, 3.65)
add_image_fit(s8, "plots/02_vocabulary_coverage.png", 6.88, 1.40, 5.8, 3.5)

add_styled_table(
    s8, 0.55, 5.15, 7.15, 1.75,
    headers=["Coverage", "v1 Types", "v2 Types (All)", "v2 Telugu-Only"],
    rows=[
        ["50% of tokens", "845", "820 (0.04%)", "724 (0.04%)"],
        ["90% of tokens", "100,766", "90,538 (4.09%)", "76,542 (4.01%)"],
        ["95% of tokens", "410,000", "369,700 (16.7%)", "294,753 (15.5%)"],
    ],
    font_size=11,
)

add_card(s8, 7.90, 5.15, 4.88, 1.75, fill_color=SOFT_TEAL, border_color=TEAL)
add_bullets(
    s8, 8.05, 5.25, 4.58, 1.55,
    title="Coverage Inference",
    title_color=TEAL,
    font_size=11.5,
    bullets=[
        "Just 724 Telugu words cover 50% of text, yet 95% needs 294,753 types.",
        "v2 cleaning reduced the 95% threshold by 40,300 types vs. v1.",
    ],
)
set_notes(s8, "Explain Zipf's law (top plateau from village stubs, long tail from agglutination) and contrast Telugu's 295k 95%-coverage vocabulary against English.")

# ==============================================================================
# SLIDE 9: TELUGU SENTENCE SEGMENTATION
# ==============================================================================
s9 = prs.slides.add_slide(blank)
set_slide_bg(s9, BG_LIGHT)
add_header(s9, "8. Telugu Sentence Segmentation: 1 Sentence = 1 Line (Step 8)", "Rule-protected boundary detection across 2.32M paragraphs -> 5,083,094 sentences", 9)

add_card(s9, 0.55, 1.35, 6.2, 5.5)
add_bullets(
    s9, 0.78, 1.52, 5.75, 5.2,
    title="Boundary Protection Rules (segment_sentences.py)",
    title_color=BLUE,
    font_size=12.8,
    bullets=[
        ("Telugu Abbreviations:", "Protects కి.మీ., చ.కి.మీ., సా.శ., సా.శ.పూ., క్రీ.పూ., డా., ప్రొ., శ్రీ., నెం., రూ. using token-start boundaries."),
        ("Boundary-Safe Bug Caught in Testing:", "Anchored abbreviations to word starts so normal words like నటి. weren't falsely matched by టి."),
        ("Traditional || Markers:", "Preserves డా|| (Dr.) & చూ|| (cf.) while splitting on verse/sentence-ending || and dandas (।, ॥)."),
        ("Multi-Dot Acronyms & Initials:", "Protects ఎస్.టి.డి., ఆర్.ఆర్.సి.బి., U.S.A. and single-akshara initials like పి. భానుమతి before splitting."),
        ("Decimals & Ellipses:", "Preserves 32.5, 4.1855, and ...; keeps closing quotes/parens attached to ending sentences."),
    ],
)

add_card(s9, 6.98, 1.35, 5.8, 2.25, fill_color=SOFT_BLUE, border_color=BLUE)
add_bullets(
    s9, 7.18, 1.50, 5.4, 2.0,
    title="Segmentation Output Summary",
    title_color=NAVY,
    font_size=13,
    bullets=[
        ("Input Paragraphs:", "2,321,714 non-empty paragraphs"),
        ("Output Sentences:", "5,083,094 sentences (134.4s runtime)"),
        ("Format:", "One sentence per line (tewiki_sentences.txt + 2,000-line sample)"),
    ],
)

add_card(s9, 6.98, 3.80, 5.8, 3.05, fill_color=CARD_BG, border_color=BORDER)
add_bullets(
    s9, 7.18, 3.95, 5.4, 2.8,
    title="Sample Input -> Segmented Output",
    title_color=TEAL,
    font_size=11.8,
    bullets=[
        ("Input:", "ఈ గ్రామం 32.5 కి.మీ. దూరంలో ఉంది. డా|| రావు గారు ఎస్.టి.డి. కోడ్ తెలిపారు!"),
        ("Line 1:", "ఈ గ్రామం 32.5 కి.మీ. దూరంలో ఉంది."),
        ("Line 2:", "డా|| రావు గారు ఎస్.టి.డి. కోడ్ తెలిపారు!"),
        ("Known Edge Case Logged:", "Rare unclosed image captions (దస్త్రం:Amaravati stupa.) noted for v3."),
    ],
)
set_notes(s9, "Highlight the exact bug caught during unit testing (నటి. matching టి.) and how protecting acronyms/decimals produced 5.08M clean 1-per-line sentences.")

# ==============================================================================
# SLIDE 10: WORD LENGTH & AKSHARA ANALYSIS
# ==============================================================================
s10 = prs.slides.add_slide(blank)
set_slide_bg(s10, BG_LIGHT)
add_header(s10, "9a. Word Length Analysis: Codepoints vs. Aksharas (Step 9)", "Measuring both Unicode codepoint length and orthographic Telugu syllables (aksharas)", 10)

add_card(s10, 0.55, 1.30, 12.23, 3.42)
add_image_fit(s10, "plots/05_word_length_distribution.png", 0.70, 1.36, 11.93, 3.30)

add_styled_table(
    s10, 0.55, 4.90, 6.85, 1.75,
    headers=["Word Metric", "Mean", "Median", "P95", "Max"],
    rows=[
        ["All Tokens (Codepoints)", "6.63", "6", "12", "293"],
        ["All Types (Codepoints)", "9.88", "9", "17", "293"],
        ["Telugu Tokens (Aksharas)", "3.29", "3", "6", "77"],
        ["Telugu Types (Aksharas)", "4.58", "4", "7", "77"],
    ],
    font_size=10,
)

add_card(s10, 7.60, 4.90, 5.18, 1.92, fill_color=SOFT_BLUE, border_color=BLUE)
add_bullets(
    s10, 7.76, 5.00, 4.86, 1.75,
    title="Linguistic Inference",
    title_color=BLUE,
    font_size=11.5,
    bullets=[
        "~2.06 Unicode codepoints per Telugu akshara due to conjuncts (C+్+C) & vowel matras.",
        "Types are 49% longer than tokens (9.88 vs 6.63 chars): frequent words are short; rare words carry stacked suffixes.",
    ],
)
set_notes(s10, "Explain why measuring orthographic aksharas alongside codepoints is crucial for Indic NLP.")

# ==============================================================================
# SLIDE 11: SENTENCE LENGTH ANALYSIS
# ==============================================================================
s11 = prs.slides.add_slide(blank)
set_slide_bg(s11, BG_LIGHT)
add_header(s11, "9b. Sentence Length Analysis across 5.08M Sentences (Step 9)", "Right-skewed encyclopedic prose mixed with template-generated census spikes", 11)

add_card(s11, 0.55, 1.35, 12.23, 3.65)
add_image_fit(s11, "plots/06_sentence_length_distribution.png", 0.70, 1.42, 11.93, 3.50)

add_kpi(s11, 0.55, 5.18, 2.75, 1.70, "9.52", "Mean Words / Sentence", "Median: 8 | Std: 6.67 | P95: 21", TEAL)
add_kpi(s11, 3.48, 5.18, 2.75, 1.70, "73.83", "Mean Chars / Sentence", "Median: 60 | P95: 171", BLUE)

add_card(s11, 6.42, 5.18, 6.36, 1.70, fill_color=CARD_BG, border_color=BORDER)
add_bullets(
    s11, 6.60, 5.28, 6.0, 1.52,
    title="Observations & Phase-2 Sequence Length Implication",
    title_color=NAVY,
    font_size=11.8,
    bullets=[
        ("95% of sentences <= 21 words (171 chars):", "A max sequence length of 64–128 subword tokens will cover >99% of Telugu Wikipedia sentences cleanly."),
        ("Visible Spikes at 5–7 Words / 30–65 Chars:", "Caused by repeated template village sentences; guides our Phase-2 deduplication plan."),
    ],
)
set_notes(s11, "Point out the spiky distribution around 30-65 chars and explain how P95/P99 informs Phase 2 sequence lengths.")

# ==============================================================================
# SLIDE 12: INTERACTIVE DASHBOARD & DEMO WALKTHROUGH
# ==============================================================================
s12 = prs.slides.add_slide(blank)
set_slide_bg(s12, BG_LIGHT)
add_header(s12, "10. Interactive Corpus Explorer Dashboard (Live Demo)", "Built with Streamlit + Plotly (app/dashboard.py) over precomputed Phase-1 artifacts", 12)

tabs_info = [
    ("Tab 1: Cleaning Audit", "v1 vs. v2 artifact reduction table & script-share donut chart.", BLUE),
    ("Tab 2: Zipf & Coverage", "Interactive log-log Zipf curve, coverage thresholds & Top-50k rank slider.", BLUE),
    ("Tab 3: Length Distributions", "Codepoints vs. aksharas & sentence-length histograms + percentile table.", TEAL),
    ("Tab 4: Vocab & KWIC Search", "Search Telugu substrings across Top-50k words & 2,000 sample sentences.", TEAL),
    ("Tab 5: Live Playground", "Paste raw wikitext -> run cleaner_v2 + segment_paragraph live on stage!", AMBER),
    ("Tab 6: Phase 2 Roadmap", "Extension slots ready for Embedding Explorer, LM Predictor & Telugu NER.", NAVY),
]

for i, (t_title, t_desc, col) in enumerate(tabs_info):
    r = i // 3
    c = i % 3
    x = 0.55 + c * 4.16
    y = 1.40 + r * 1.95
    add_card(s12, x, y, 3.92, 1.72, fill_color=CARD_BG, border_color=col)
    tb = s12.shapes.add_textbox(Inches(x + 0.16), Inches(y + 0.14), Inches(3.6), Inches(1.45))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = t_title
    r1.font.name = FONT_HEAD
    r1.font.size = Pt(14)
    r1.font.bold = True
    r1.font.color.rgb = col
    p2 = tf.add_paragraph()
    p2.space_before = Pt(8)
    p2.line_spacing = 1.2
    r2 = p2.add_run()
    r2.text = t_desc
    r2.font.name = FONT_BODY
    r2.font.size = Pt(12)
    r2.font.color.rgb = SLATE

add_card(s12, 0.55, 5.42, 12.23, 1.45, fill_color=NAVY, border_color=None)
tb_cmd = s12.shapes.add_textbox(Inches(0.8), Inches(5.58), Inches(11.7), Inches(1.15))
tf_cmd = tb_cmd.text_frame
tf_cmd.word_wrap = True
pc1 = tf_cmd.paragraphs[0]
rc1 = pc1.add_run()
rc1.text = "Demo Launch Command:   streamlit run app/dashboard.py"
rc1.font.name = "Consolas"
rc1.font.size = Pt(15)
rc1.font.bold = True
rc1.font.color.rgb = RGBColor(96, 165, 250)
pc2 = tf_cmd.add_paragraph()
pc2.space_before = Pt(6)
rc2 = pc2.add_run()
rc2.text = "Live Demo Flow:  KPI Overview -> Tab 1 (v1->v2 proof) -> Tab 2 (Rank 1 vs Rank 10,000 slider) -> Tab 4 (search 'తెలుగు') -> Tab 5 (live wikitext + abbreviation test)"
rc2.font.name = FONT_BODY
rc2.font.size = Pt(12)
rc2.font.color.rgb = RGBColor(226, 232, 240)

set_notes(s12, "Guide the audience through the 6 tabs and follow the exact 4-step live demo sequence.")

# ==============================================================================
# SLIDE 13: CONCLUSIONS & PHASE 2 ROADMAP
# ==============================================================================
s13 = prs.slides.add_slide(blank)
set_slide_bg(s13, BG_LIGHT)
add_header(s13, "11. Conclusions & Phase-2 Roadmap", "From a clean 5.08M-sentence Telugu corpus to embeddings, language models & NER", 13)

add_card(s13, 0.55, 1.38, 5.95, 5.45)
add_bullets(
    s13, 0.78, 1.56, 5.5, 5.1,
    title="Phase-1 Key Takeaways",
    title_color=BLUE,
    font_size=13,
    bullets=[
        ("Diagnostics Drive Quality:", "Char census + KWIC caught HTML unescape ordering, table leaks, and 54,652 ZWNJ-induced duplicate types."),
        ("Scale & Purity Achieved:", "48.43M tokens (93.3% Telugu-only), 5.08M segmented sentences, verified UTF-8 & LF-only."),
        ("Morphological Insight:", "64.3% hapax rate and 294,753 types for 95% Telugu coverage confirm strong agglutination."),
        ("Open Reproducibility:", "All scripts, summaries, plots, report, and dashboard are live at github.com/nagasathya-06/NLP-EL."),
    ],
)

add_card(s13, 6.80, 1.38, 5.98, 5.45, fill_color=SOFT_TEAL, border_color=TEAL)
add_bullets(
    s13, 7.03, 1.56, 5.5, 5.1,
    title="Phase-2 Planned Work",
    title_color=TEAL,
    font_size=13,
    bullets=[
        ("1. Subword & Word Embeddings:", "Train Word2Vec vs. FastText (character n-grams for Telugu suffixes) + SentencePiece BPE; evaluate analogies & OOV handling."),
        ("2. Debiased Language Models:", "Downsample repetitive village stubs; compare Kneser-Ney N-gram vs. PyTorch LSTM / Mini-Transformer via perplexity."),
        ("3. Telugu Named Entity Recognition:", "Train BiLSTM-CRF and fine-tune IndicBERT/MuRIL on WikiAnn/Naamapadam (PER, LOC, ORG)."),
        ("4. Unified Phase-2 Dashboard:", "Activate Embedding 2D UMAP, Next-Word Predictor, and Live NER Highlighter inside app/dashboard.py."),
    ],
)
set_notes(s13, "Summarize Phase 1 contributions and transition smoothly into how Phase 2 builds directly on these findings. Invite questions.")

out_path = "presentation/Phase1_Telugu_NLP_Presentation.pptx"
prs.save(out_path)
print("Saved:", out_path)
