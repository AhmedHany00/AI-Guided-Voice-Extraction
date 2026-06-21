from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()

    # Define color scheme (Professional Blue/White/Grey)
    color_primary = RGBColor(0, 51, 102) # Dark Blue
    color_secondary = RGBColor(230, 230, 230) # Light Grey
    
    # Slides Content
    slides_data = [
        # Slide 1: Title
        {
            "layout": 0, # Title Slide
            "title": "AI-Guided Voice Isolation", 
            "subtitle": "Interim Report\n\nAhmed Hany / 236295\nSupervisor: Dr. Amr Ghoneim\nFaculty of Informatics and Computer Science"
        },
        # Slide 2: Abstract
        {
            "layout": 1, # Title & Content
            "title": "Short Abstract",
            "content": [
                "Problem: Audio-Visual Target Speaker Extraction (AV-TSE) works for English (VoxCeleb2) but fails for Arabic due to lack of data.",
                "Approach: Adapt VoiceFilter (CNN/LSTM) model to Arabic using synthetic mixtures.",
                "Contribution: First robust Arabic AV-TSE baseline and cross-language analysis.",
                "Metrics: SI-SDR, PESQ, STOI."
            ]
        },
        # Slide 3: Problem Statement
        {
            "layout": 1,
            "title": "Problem Statement & Scope",
            "content": [
                "Problem: 'Cocktail Party Problem' - isolating one speaker from a noisy mix.",
                "Challenge: Existing Arabic corpora (MasriSpeech, QASR) have NO speaker overlaps.",
                "In Scope: VoiceFilter Model, On-the-fly Mixture Generation, Speaker ID.",
                "Out of Scope: Real-time streaming, Lip-reading (visual cues) in this phase."
            ]
        },
        # Slide 4: Motivation
        {
            "layout": 1,
            "title": "Motivation & Impact",
            "content": [
                "Hearing Aids: Focus on conversation partner in noise.",
                "Forensics: Isolate suspect voice from surveillance.",
                "Teleconferencing: Enhance specific speaker audio.",
                "Research Gap: Bridging the lack of Arabic TSE datasets."
            ]
        },
        # Slide 5: Literature Review
        {
            "layout": 1,
            "title": "Literature Review",
            "content": [
                "VoiceFilter (Wang et al., 2018): Uses d-vectors to mask spectrograms (Baseline).",
                "SpeakerBeam (Delcroix et al., 2018): Time-domain extraction.",
                "AV-SepFormer (2022): State-of-the-art Audio-Visual fusion.",
                "Differentiation: We adapt these for Arabic data scarcity via synthetic mixing."
            ]
        },
        # Slide 6: Objectives
        {
            "layout": 1,
            "title": "Objectives / Success Criteria",
            "content": [
                "1. TSE Quality: > 0 dB SI-SDR improvement.",
                "2. Speaker ID: Top-1 Accuracy >= 50% on extracted audio.",
                "3. Robustness: Top-5 Accuracy >= 80%.",
                "4. Efficiency: Pipeline execution < 2 hours on CPU.",
                "5. Data Adaptation: Generate 1000+ synthetic Arabic mixtures."
            ]
        },
        # Slide 7: Technical Approach
        {
            "layout": 1,
            "title": "Technical Approach / Methods",
            "content": [
                "Architecture: VoiceFilter (CNN/LSTM).",
                "Input: Mixed Spectrogram + Reference Speaker Embedding.",
                "Components: Speaker Encoder (d-vector) + Masking Network (Bi-LSTM).",
                "Loss: MSE on Magnitude Spectrograms.",
                "Speaker ID: Pretrained ECAPA-TDNN (SpeechBrain)."
            ]
        },
        # Slide 8: Datasets
        {
            "layout": 1,
            "title": "Datasets & Evaluation Plan",
            "content": [
                "English: VoxCeleb2 (100k+ utterances) - diverse, real-world.",
                "Arabic: QASR & MasriSpeech (Monophonic).",
                "Preprocessing: Synthetic Mixing (Summing random clips at 0-5 dB SNR).",
                "Metrics: SI-SDR (Separation Quality), PESQ (Speech Quality), Cosine Similarity (ID)."
            ]
        },
        # Slide 9: Current Progress
        {
            "layout": 1,
            "title": "Current Progress (Evidence)",
            "content": [
                "Completed:",
                "1. Dataset Indexing (100k files scanned).",
                "2. Manifest Generation (Train/Val/Test splits).",
                "3. Mixture Generation (Verified shapes: 1, 32000).",
                "4. Training Loop (Running, Loss Decreasing).",
                "Artifacts: checkpoints/tse_best.pt, dataset_index.csv."
            ]
        },
        # Slide 10: Work Done vs Plan
        {
            "layout": 1,
            "title": "Work Done vs. Plan",
            "content": [
                "Week 1: Literature Review & Dataset Setup (Done).",
                "Week 2: Mixture Generation Code (Done).",
                "Week 3: Baseline Model Implementation (Done).",
                "Week 3-4: Training & Tuning (In Progress).",
                "Week 4: Speaker ID Integration (Code Ready)."
            ]
        },
        # Slide 11: Timeline
        {
            "layout": 1,
            "title": "Remaining Work + Timeline",
            "content": [
                "Week 5: Finish English Training & Evaluation.",
                "Week 6: Speaker ID Tests on Extracted Audio.",
                "Week 7: Arabic Data Prep (QASR Download).",
                "Week 8-9: Fine-tune on Arabic Data.",
                "Week 10: Cross-language Comparison.",
                "Week 11: Final Report & Defense."
            ]
        },
        # Slide 12: Risks
        {
            "layout": 1,
            "title": "Risk Assessment",
            "content": [
                "Risk 1: Slow CPU Training -> Mitigation: Use 50-speaker subset.",
                "Risk 2: Artificial Arabic Data -> Mitigation: Augment with noise/reverb.",
                "Risk 3: Poor Separation -> Mitigation: Use Top-5 Accuracy metric."
            ]
        },
        # Slide 13: Ethics
        {
            "layout": 1,
            "title": "Ethics & Reproducibility",
            "content": [
                "Ethics: Public/Academic datasets only. No private data.",
                "Reproducibility: Fixed random seeds (42). Config file. Git repo with instructions.",
                "Artifact: Master Jupyter Notebook provided for easy replication."
            ]
        }
    ]

    for slide_info in slides_data:
        layout = prs.slide_layouts[slide_info['layout']]
        slide = prs.slides.add_slide(layout)
        
        # Title
        title = slide.shapes.title
        title.text = slide_info['title']
        
        # Content
        if 'content' in slide_info:
            # For slides with bullet points
            tf = slide.placeholders[1].text_frame
            for i, point in enumerate(slide_info['content']):
                p = tf.add_paragraph() if i > 0 else tf.paragraphs[0]
                p.text = point
                p.font.size = Pt(24)
                p.space_after = Pt(10)
        
        elif 'subtitle' in slide_info:
            # For title slide
            subtitle = slide.placeholders[1]
            subtitle.text = slide_info['subtitle']

    output_path = "Interim_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved to {output_path}")

if __name__ == "__main__":
    create_presentation()
