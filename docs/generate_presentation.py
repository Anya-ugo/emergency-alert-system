from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

ppt = Presentation()

# Slide 1: Title
slide_layout = ppt.slide_layouts[0]
slide = ppt.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]

title.text = "Emergency Alert System for Non-Verbal Students"
subtitle.text = "Anya Miracle | ID: 2423567\nSoftware Engineering\nSupervisor: Mr Abbas Aamir"

# Helper to add content slides
def add_bullet_slide(title_text, bullets):
    layout = ppt.slide_layouts[1]
    slide = ppt.slides.add_slide(layout)
    title = slide.shapes.title
    body = slide.shapes.placeholders[1].text_frame
    title.text = title_text

    body.clear()
    for i, b in enumerate(bullets):
        if i == 0:
            p = body.paragraphs[0]
            p.text = b
            p.level = 0
        else:
            p = body.add_paragraph()
            p.text = b
            p.level = 0
    return slide

# Slide content definitions (11 slides + title = 12)
slides = [
    ("Project Overview", [
        "Motivation: improve safety & communication for non-verbal students",
        "Cross-platform solution: Flutter mobile app + React dashboard + Django API",
        "22 alert types, offline-first, GPS-enabled, ML suggestions"
    ]),

    ("Aim & Objectives", [
        "Aim: Design and evaluate a real-time emergency alert system for non-verbal students",
        "Objectives:",
        "- Implement mobile + backend + dashboard",
        "- Ensure reliable delivery (<2s latency, >95% success)",
        "- Use ML to predict delivery success and suggest actions"
    ]),

    ("Literature Review (Summary)", [
        "Existing emergency systems lack portability, context, and accessibility",
        "Mobile-first and offline-first approaches improve resilience",
        "ML can improve response prioritization and reliability"
    ]),

    ("Methodology", [
        "Design Science Research: iterative prototyping and evaluation",
        "Data: synthetic + pilot datasets, cross-validation for ML",
        "Testing: unit, integration, load, and usability testing"
    ]),

    ("Implementation", [
        "Mobile: Flutter app with Firebase authentication and offline queue",
        "Backend: Django REST Framework, MySQL, token auth",
        "Dashboard: React with Chart.js for analytics"
    ]),

    ("Analysis", [
        "Feature engineering: latency, temporal features, device type",
        "Modeling: Random Forest for success prediction and classification",
        "Validation: 5-fold cross-validation, confusion matrices"
    ]),

    ("Results", [
        "Alert delivery success: 97.5% (pilot)",
        "Average latency: 1.23 seconds",
        "ML: 88.4% accuracy (success prediction), 78.4% (type classification)"
    ]),

    ("Performance & Evaluation", [
        "Load: stable up to ~100 concurrent users; degrade >200 users",
        "Database indexing reduced aggregation times by ~80%",
        "System testing pass rate: 95% overall"
    ]),

    ("Contributions & Key Findings", [
        "Accessible mobile-first alert system for non-verbal users",
        "Offline-first design ensures 100% eventual delivery",
        "ML identifies latency as key predictor (42% importance)"
    ]),

    ("Conclusion", [
        "System meets objectives for pilot deployment",
        "Cost-effective solution (~$54/month estimated)",
        "High user satisfaction (4.7/5)"
    ]),

    ("Future Work", [
        "Collect larger datasets (500+ samples) for ML robustness",
        "Horizontal scaling, caching, and load balancing for >200 users",
        "Integrate with school management systems; refine Wear OS support"
    ])
]

for t, b in slides:
    add_bullet_slide(t, b)

# Apply simple, consistent styling for titles (iterate slides)
for slide in ppt.slides:
    for shape in slide.shapes:
        if hasattr(shape, "text_frame") and shape.text_frame is not None:
            for paragraph in shape.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.size = Pt(18)
                    run.font.name = 'Calibri'
                    run.font.color.rgb = RGBColor(34, 34, 34)

# Save
out_path = "docs/Anya_Miracle_Presentation.pptx"
ppt.save(out_path)
print(f"Presentation saved to {out_path}")
