import os
import sys
from pathlib import Path
from huggingface_hub import hf_hub_download

# Get credentials from environment variables
HF_TOKEN = os.environ.get("HF_TOKEN")
HF_REPO_ID = os.environ.get("HF_REPO_ID")

if not HF_TOKEN or not HF_REPO_ID:
    print("HF_TOKEN or HF_REPO_ID is missing. Skipping model download.")
    print("If you are running this locally, make sure you have the models folder already!")
    sys.exit(0)

print(f"Downloading models from private HuggingFace repo: {HF_REPO_ID}...")

# Ensure models directory exists
models_dir = Path(__file__).resolve().parent / "models"
models_dir.mkdir(parents=True, exist_ok=True)

try:
    # Download the keras model
    print("Downloading model.keras...")
    hf_hub_download(
        repo_id=HF_REPO_ID,
        filename="model.keras",
        local_dir=models_dir,
        token=HF_TOKEN
    )

    # Download the h5 weights
    print("Downloading model_weights.weights.h5...")
    hf_hub_download(
        repo_id=HF_REPO_ID,
        filename="model_weights.weights.h5",
        local_dir=models_dir,
        token=HF_TOKEN
    )
    
    print("Models downloaded successfully!")
    
except Exception as e:
    print(f"Failed to download models: {e}")
    sys.exit(1)
