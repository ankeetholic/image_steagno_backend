#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

# Securely download models from HuggingFace
python download_models.py
