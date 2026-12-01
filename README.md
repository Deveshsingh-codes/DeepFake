# TruthLens AI

TruthLens AI is a local-first desktop application for visual, OCR, metadata, and forensic consistency screening of images, videos, and document-like images. It does not verify documents against government databases and does not establish legal authenticity.

## Features

- Tkinter desktop dashboard with image, video, document, history, settings, and privacy views.
- SHA-256 hashing, EXIF inspection, OpenCV detail/noise signals, and Haar face counting.
- Incremental video frame sampling with configurable limits.
- Locally runnable ONNX deepfake detector with verified manifest, checksum validation, cached CPU session, and real image/video inference.
- Optional local Tesseract OCR and PDF rasterization with graceful unavailable states.
- SQLite history, masked sensitive values, CSV/JSON/Excel/PDF report exporters.
- Synthetic sample generation and pytest coverage.

Risk scores are heuristic evidence scores, not probabilities of fraud. A missing model or OCR engine produces an explicit unavailable status and does not fabricate a result.

## Setup

Python 3.12 or 3.13 is recommended. Python 3.14 may install current ONNX Runtime wheels, but its macOS Tk 9.0 support is not treated as stable by this project. Create a virtual environment with `python3.12 -m venv .venv` on macOS/Linux or `py -3.12 -m venv .venv` on Windows, activate it, then run `python -m pip install -r requirements.txt` and `python -m pip install -r requirements-optional.txt` for optional features.

Install Tesseract separately: `brew install tesseract` on macOS, `sudo apt install tesseract-ocr` on Debian/Ubuntu, or install the Windows package and add it to PATH.

On macOS with Homebrew Python, install Tk support for the selected interpreter when `import tkinter` fails: `brew install python-tk@3.12`. The desktop application requires a Python build with `_tkinter`; the analysis and model services remain usable headlessly without it.

Run `python scripts/check_environment.py`, download and verify the detector with `python scripts/download_models.py`, generate safe fixtures with `python scripts/create_sample_data.py`, and launch with `python run.py`. Run tests with `python -m pytest`.

## Models and privacy

The supported detector is `onnx-community/deepfake_vs_real_image_detection-ONNX`, using its Apache-2.0 `model_int8.onnx` artifact. The setup command downloads it explicitly, verifies SHA-256, and stores it at `data/models/image_detector/model_int8.onnx`; the manifest is `data/models/image_detector/model.json`. Model weights are ignored by Git and are never downloaded during application startup. ONNX Runtime uses the CPU execution provider, which runs on Apple Silicon through the installed arm64 wheel. Uploaded files are processed locally and are not copied into the database. OCR is masked before logging or history storage.

Supported image formats are JPG, JPEG, PNG, WEBP, BMP, and TIFF. Supported video formats are MP4, MOV, AVI, MKV, and WEBM. Documents support those image formats plus PDF, with PDF analysis rendering the first page locally.

## Limitations

The downloaded detector is an image classifier trained for a deepfake-vs-real task; it is not a universal detector and may fail on unseen generators, compression, documents, or non-face imagery. Video inference applies the image model independently to sampled frames and aggregates scores; it is not a temporal model. Forensic screening can identify inconsistencies but cannot prove authenticity or manipulation. Face detection is not identity verification. PDF analysis uses the first page and requires optional PyMuPDF. Codec support depends on the local OpenCV build. Tesseract remains unavailable unless its separate executable is installed. Results are never official or legal verification.

## License notes

Review the licenses of Python dependencies and any separately obtained model before redistribution. No model weights are included in this repository.


hey i m here !!!