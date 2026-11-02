"""Publish the dataset and the static results Space to the Hugging Face Hub.

Run once, after `uv add huggingface_hub` and `uv run hf auth login`:
    uv run python publish.py
"""
from huggingface_hub import HfApi

REPO = "samricotta/fin-extract-bench"
api = HfApi()

api.create_repo(REPO, repo_type="dataset", exist_ok=True)
api.upload_folder(
    folder_path=".",
    repo_id=REPO,
    repo_type="dataset",
    ignore_patterns=[".venv/**", ".env", "**/__pycache__/**", ".git/**", "*.lock",
                     ".pytest_cache/**", "space/**", "publish.py"],
)
print(f"dataset: https://huggingface.co/datasets/{REPO}")

api.create_repo(REPO, repo_type="space", space_sdk="static", exist_ok=True)
api.upload_folder(folder_path="space", repo_id=REPO, repo_type="space")
print(f"space:   https://huggingface.co/spaces/{REPO}")
