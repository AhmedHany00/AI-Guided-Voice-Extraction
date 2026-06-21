# AI-Guided Voice Isolation - Interim Report Presentation

## Slide 1: Title Slide
- **Title:** AI-Guided Voice Isolation
- **Subtitle:** Interim Report
- **Student:** Ahmed Hany / 236295
- **Supervisor:** Dr. Amr Ghoneim
- **Institution:** Faculty of Informatics and Computer Science, Computer Science Dept.
- **Date:** February 2025

---

## Slide 2: Problem Statement
- **The Challenge:** In real-world environments, multiple speakers often talk simultaneously (Cocktail Party Problem).
- **Limitation:** Conventional separation treats all speakers equally; cannot isolate a *specific* person.
- **Goal:** Target Speaker Extraction (TSE) - isolating one voice using a reference clue.
- **Gap:** English TSE is advanced (VoxCeleb2), but **Arabic TSE is under-explored** due to lack of audiovisual/overlapping datasets.

---

## Slide 3: Scope of Project
- **In Scope:**
  - VoiceFilter-style TSE model (CNN/LSTM).
  - On-the-fly mixture generation (synthetic overlap).
  - Speaker ID using ECAPA-TDNN prototypes.
  - Initial English baseline (VoxCeleb2).
  - Future Arabic adaptation (QASR, MasriSpeech, Aswat).
- **Out of Scope (Current Phase):**
  - Real-time/streaming inference.
  - Visual cues (lip-reading) - planned for future.

---

## Slide 4: Motivation & Impact
- **Applications:**
  - **Hearing Aids:** Isolating conversation partners in noise.
  - **Forensics:** Extracting suspect voices from surveillance.
  - **Teleconferencing:** Focus on current speaker.
  - **Voice Assistants:** Responding only to the registered user.
- **Research Significance:** Bridging the gap for **Arabic Speech Separation** where no dedicated TSE datasets exist.

---

## Slide 5: Methodology
1.  **Literature Review:** Studied VoiceFilter, SpeakerBeam, and AV-SepFormer.
2.  **Data Prep:**
    - English: VoxCeleb2 (YouTube interviews).
    - Arabic: QASR, MasriSpeech (ASR corpora, processed to create overlap).
3.  **Model Build:**
    - **Reference Encoder:** CNN + LSTM to get d-vector (speaker embedding).
    - **Mask Predictor:** Bi-LSTM to predict soft mask.
4.  **Training:** Joint training on synthetic mixtures (Clean + Interference + Noise).
5.  **Evaluation:** SI-SDR improvement and Speaker ID accuracy.

---

## Slide 6: System Architecture (Diagram Placeholder)
- **Input:**
  - Mixed Audio (Target + Interference).
  - Reference Audio (Target Speaker only).
- **Components:**
  1.  **Audio Encoder:** STFT (Spectrogram).
  2.  **Speaker Encoder:** Extracts 128-d embedding from Reference.
  3.  **Fusion:** Concatenates Speaker Embedding with Mix Spectrogram.
  4.  **Mask Network:** Bi-LSTM predicting binary/soft mask.
  5.  **Output:** Mask * Mix = Separated Audio.

---

## Slide 7: Current Progress - Timeline
| Task | Status |
| :--- | :--- |
| Dataset Scanning (VoxCeleb2) | **Completed** (100k files indexed) |
| Manifest Generation | **Completed** (Train/Val/Test splits) |
| Mixture Generation | **Completed** (Dynamic mixing) |
| Model Implementation | **Completed** (VoiceFilter) |
| **Training Loop** | **In Progress** (Running on CPU) |
| Speaker ID Setup | **Ready** (ECAPA-TDNN loaded) |

---

## Slide 8: Preliminary Results
- **Data Ingest:** Successfully scanning 541 speakers from VoxCeleb2.
- **Sanity Check:**
  - Verified mixture generation.
  - Validated tensor shapes (1, 32000) for 2-second segments.
- **Training Status:**
  - Loss is decreasing.
  - Checkpoints saving detailed model states.
- **Performance:** CPU training is functional but slow (~1.4 batches/sec).

---

## Slide 9: Evaluation Plan
- **Primary Metric:** **SI-SDR (Scale-Invariant Signal-to-Distortion Ratio)**.
  - Goal: > 0 dB improvement (Quality boost).
- **Secondary Metric:** **Speaker Identification Accuracy**.
  - Goal: Top-1 Accuracy > 50% on extracted audio.
- **Comparatives:**
  - Baseline: No processing (Mix only).
  - Oracle: Ideal Binary Mask (Theoretical max).

---

## Slide 10: Risks & Mitigations
- **Risk:** CPU training too slow.
  - *Mitigation:* Use 50-speaker subset for development; seeking GPU.
- **Risk:** Arabic data has no overlaps.
  - *Mitigation:* Synthetic mixing with controlled SNR (0-5 dB).
- **Risk:** Poor quality extraction ruins Speaker ID.
  - *Mitigation:* Use robust pre-trained ECAPA-TDNN; fallback to Top-5 accuracy.

---

## Slide 11: Future Work (Weeks 8-12)
- **Finish English Baseline:** Complete training and get final metrics.
- **Arabic Adaptation:**
  - Process QASR/MasriSpeech.
  - Fine-tune English model on Arabic data.
- **Visual Modality:** (If time permits) Add video processing stream.
- **Final Report:** Document comparative analysis (English vs. Arabic).

---

## Slide 12: Conclusion
- Established a functional End-to-End TSE pipeline in PyTorch.
- Solved the data scarcity problem for Arabic through synthetic mixture generation.
- Ready to benchmark and fine-tune for the final thesis goals.

---

## Slide 13: Technologies Used
- **Language:** Python 3.10
- **DL Framework:** PyTorch, Torchaudio
- **Audio Processing:** SoundFile, Librosa
- **Pretrained Models:** SpeechBrain (ECAPA-TDNN)
- **Visualization:** Matplotlib / TensorBoard
