# NeuroDetect: Speech-Based Huntington's Disease Screening (Research Prototype)

An end-to-end machine learning project: a React web app uploads a short voice recording to a Flask API, which extracts audio features and classifies it with a small TensorFlow/Keras neural network.

> **⚠️ Not a medical device.** This is a student research prototype trained on a very small dataset (17 clips). It has not been clinically validated and must not be used to screen for, diagnose, or rule out any condition. See [Limitations](#results-and-limitations).

## What it demonstrates

- **Audio preprocessing:** resampling to 16 kHz, noise reduction, silence trimming, normalisation, 40 MFCC features (`audio_utils.py`, shared by training and inference)
- **Model:** dense network (256 → 128 → softmax) in Keras (`train.py`) with stratified k-fold cross-validation
- **API:** Flask service with file validation, size limits, safe temp-file handling and clear error codes (`app.py`)
- **Frontend:** React + TypeScript + Tailwind (Vite) dashboard that calls the real `/predict` endpoint
- **Quality:** pytest suite and a GitHub Actions workflow (backend tests + frontend build)

## Architecture

```
React (Vite, :5173)  ──POST /predict (multipart audio)──▶  Flask API (:5000)
                                                              │
                                                  audio_utils.extract_features
                                                              │
                                                  Keras model (.h5) → label + probabilities
```

## Quick start

**Backend** (Python 3.10+; tested on 3.12)

```bash
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                                       # http://127.0.0.1:5000
```

**Frontend**

```bash
cd Frontend
npm install
npm run dev                                         # http://localhost:5173 (proxies /predict to Flask)
```

Open the dashboard, upload a `.wav` or `.mp3` clip, and the model's prediction and confidence are shown.

**Try the API directly**

```bash
curl -F "audio=@Audio_files/Yes/1.mp3" http://127.0.0.1:5000/predict
# {"prediction": "Yes", "confidence": 0.687, "probabilities": {"No": 0.313, "Yes": 0.687}, ...}
```

| Endpoint | Description |
|---|---|
| `GET /health` | Liveness check |
| `POST /predict` | Form field `audio` (.wav/.mp3, ≤ 10 MB). Returns `prediction`, `confidence`, `probabilities`. Errors: 400 missing file, 413 too large, 415 wrong type, 422 unreadable audio |

Configuration (environment variables): `MAX_UPLOAD_MB`, `ALLOWED_ORIGINS`, `MODEL_PATH`, `LABELS_PATH`, `FLASK_DEBUG=1`. For a deployed backend, set `VITE_API_URL` in the frontend (see `Frontend/.env.example`).

## Training and evaluation

```bash
python train.py --data-dir Audio_files --epochs 30 --folds 5
```

Data layout: `Audio_files/<class_name>/<clip>.mp3|wav` (here `Yes/` and `No/`). The script prints per-fold accuracy, a pooled confusion matrix and a classification report, then fits the final model on all data and saves `huntington_audio_model.h5` and `label_encoder.npy`.

## Results and limitations

With only 17 clips (7 "Yes", 10 "No"), cross-validated accuracy was about **53–55 %**, which is no better than always predicting the majority class (≈ 59 %). In other words, **the current model has not learned a reliable signal.** Reasons and caveats:

- The dataset is far too small for a neural network, and the test folds contain only 3–4 clips.
- Clips are split per file, not per speaker. If the same speaker appears in train and test the numbers are optimistic; if recording conditions differ between classes the model may learn the recording setup instead of the speech.
- Features are the mean of the MFCCs over time, which discards temporal information.
- No external or clinical validation has been performed.

**Next steps:** gather a larger, properly documented dataset (with consent, speaker IDs and clinical labels), split by speaker, compare against simple baselines (logistic regression / SVM), add richer features (delta MFCCs, prosody) and report sensitivity/specificity with confidence intervals.

## Demo-only parts of the website

Login/sign-up and the contact form are simulated for demonstration. There is no real authentication or mailbox behind them, and nothing is stored on a server. Please do not upload real patient recordings.

## Project structure

```
app.py               Flask API
audio_utils.py       Shared preprocessing + feature extraction
train.py             Training + cross-validated evaluation
Audio_files/         Training clips (Yes/, No/)
tests/               pytest suite
Frontend/            React + TypeScript + Tailwind app
.github/workflows/   CI (tests + frontend build)
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Tech stack

Python · Flask · TensorFlow/Keras · librosa · noisereduce · scikit-learn · React · TypeScript · Vite · Tailwind CSS · pytest · GitHub Actions
