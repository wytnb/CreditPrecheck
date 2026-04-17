from __future__ import annotations

from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
DATASET_DIR = ROOT_DIR / "datasets"
SEED_DIR = DATASET_DIR / "seed"
REGRESSION_DIR = DATASET_DIR / "regression"
RAG_DIR = ROOT_DIR / "rag" / "knowledge"
AUDIT_DIR = ROOT_DIR / "runtime" / "audit_traces"

