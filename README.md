# Deep Learning Image Steganography FastAPI Backend

Production-Grade FastAPI Backend for Deep Learning Image Steganography with SQLite (SQLAlchemy ORM), Pydantic v2, automatic model loading from `D:\project_ui\models`, file validation, UUID storage, and resolution selection (`64x64`, `128x128`, `256x256`).

## Architecture Overview

```text
backend/
├── app/
│   ├── api/
│   │     encode.py       # POST /api/encode
│   │     decode.py       # POST /api/decode
│   │     history.py      # GET /api/history, DELETE /api/history/{id}
│   │
│   ├── core/
│   │     config.py       # Settings & Paths
│   │     logger.py       # Logging Setup
│   │
│   ├── database/
│   │     database.py     # SQLite & SQLAlchemy Setup
│   │
│   ├── models/
│   │     history.py      # History ORM Model
│   │
│   ├── schemas/
│   │     request.py      # Pydantic Request Schemas
│   │     response.py     # Pydantic Response Schemas
│   │
│   ├── services/
│   │     model_loader.py    # Automatic Model Detection & In-Memory Loading
│   │     image_service.py   # OpenCV / PIL Image Resizing & Preprocessing
│   │     inference_service.py # Steganography Pipeline Execution
│   │     storage_service.py # UUID File Management
│   │
│   ├── utils/
│   │     validators.py   # File Size, MIME, Extension, & Resolution Validation
│   │     image_utils.py  # Base64 & Metrics (PSNR, SSIM, MSE, MAE)
│   │
│   └── main.py           # FastAPI Entry Point, Handlers, & Health Check
│
├── uploads/              # Isolated Cover, Secret, Stego, Decoded Storage
├── outputs/              # Generated Outputs
├── requirements.txt      # Python Dependencies
└── README.md
```

## How to Run

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the FastAPI Backend**:
   ```bash
   python -m app.main
   ```
   Or using Uvicorn:
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

3. **Verify Health Check**:
   ```bash
   curl http://127.0.0.1:8000/api/health
   ```
   Response: `{"status": "ok"}`
