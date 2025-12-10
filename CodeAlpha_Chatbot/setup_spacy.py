"""
Setup script to download the SpaCy English language model.
Run this after installing requirements.txt
"""
import subprocess
import sys

def download_spacy_model():
    """Download the en_core_web_sm SpaCy model."""
    try:
        print("Downloading SpaCy English model (en_core_web_sm)...")
        subprocess.check_call([
            sys.executable, 
            "-m", 
            "spacy", 
            "download", 
            "en_core_web_sm"
        ])
        print("SpaCy model downloaded successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error downloading SpaCy model: {e}")
        sys.exit(1)

if __name__ == "__main__":
    download_spacy_model()
