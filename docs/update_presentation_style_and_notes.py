from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Pt

in_path = 'docs/Anya_Miracle_Presentation.pptx'
out_path = 'docs/Anya_Miracle_Presentation_with_Notes.pptx'

prs = Presentation(in_path)

# Color palette
DARK_BLUE = RGBColor(30, 58, 138)  # #1E3A8A
BLUE = RGBColor(59, 130, 246)      # #3B82F6
WHITE = RGBColor(255, 255, 255)
TEXT_SIZE_TITLE = Pt(28)
TEXT_SIZE_BODY = Pt(18)

# Simple speaker notes mapping by slide index (1-based excluding title)
notes_map = {
    1: "Introduce the project: motivation, target users (non-verbal students), and the cross-platform solution.",
    2: "State the main aim and list the primary objectives you pursued during this project.",
    3: "Summarize key literature: gaps in existing emergency systems and why a mobile-first, accessible solution is needed.",
    4: "Explain the Design Science Research approach, data sources, and evaluation strategy (unit, integration, load, usability).",
    5: "Walk through implementation: Flutter app, Django REST API, MySQL DB, React dashboard, and Firebase integration.",
    6: "Describe analysis steps: feature engineering, modeling choices (Random Forest), and validation approach (5-fold CV).",
    7: "Highlight main results: delivery success, latency, and ML performance metrics—explain what these mean practically.",
    8: "Discuss performance testing, load results, database optimizations and the 95% system test pass rate.",
    9: "Summarize contributions and key findings: accessibility, offline-first design, ML insights (latency importance).",
    10: "Conclude with main takeaways: pilot readiness, cost-effectiveness, and user satisfaction metrics.",
    11: "Future work: expand dataset for ML, horizontal scaling, deeper integration with school systems; invite questions.",
}

for idx, slide in enumerate(prs.slides, start=1):
    # Set white background (attempt)
    try:
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = WHITE
    except Exception:
        pass

    # Style title and body text
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                # Determine if this is title by font size heuristics
                if run.font.size and run.font.size.pt >= 24:
                    run.font.color.rgb = DARK_BLUE
                    run.font.bold = True
                    run.font.size = TEXT_SIZE_TITLE
                else:
                    run.font.color.rgb = BLUE
                    run.font.size = TEXT_SIZE_BODY

    # Add presenter notes if available (skip title slide index 1 mapping used for first content slide)
    notes_text = notes_map.get(idx-0)  # keep mapping aligned to slides
    if notes_text:
        try:
            notes_slide = slide.notes_slide
            notes_tf = notes_slide.notes_text_frame
            notes_tf.clear()
            p = notes_tf.paragraphs[0]
            p.text = notes_text
            p.font.size = Pt(12)
        except Exception:
            pass

prs.save(out_path)
print(f"Updated presentation saved to {out_path}")
