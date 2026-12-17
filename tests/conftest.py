import os
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
os.environ.setdefault("MPLCONFIGDIR", str(REPORTS / "mpl"))
KEY = ["code_module", "code_presentation", "id_student"]
CATEGORIES = ["code_module", "gender", "region", "highest_education", "imd_band", "age_band", "disability"]
NUMBERS = [
    "num_of_prev_attempts", "studied_credits", "date_registration",
    "module_presentation_length", "total_vle_materials", "total_clicks",
    "active_days", "unique_vle_accessed", "avg_clicks_per_day",
    "avg_score", "num_assessments", "num_banked",
]
FEATURES = CATEGORIES + NUMBERS
COUNTS = {"Pass": 12361, "Distinction": 3024, "Fail": 7052, "Withdrawn": 10156}
RATIOS = [75, 80, 90]
MODELS = ["nb", "dt", "rf", "lr"]


def labels(frame):
    assert frame.final_result.isin(COUNTS).all()
    return frame.final_result.isin(["Pass", "Distinction"]).map({True: "Lulus", False: "Tidak Lulus"})


@pytest.fixture(scope="session")
def dataset():
    return pd.read_csv(ROOT / "oulad_final.csv")


@pytest.fixture(scope="session")
def splits():
    return {
        ratio: (pd.read_csv(ROOT / f"splits/train_{ratio}.csv"),
                pd.read_csv(ROOT / f"splits/test_{100-ratio}.csv"))
        for ratio in RATIOS
    }


@pytest.fixture(scope="session")
def evaluation(splits, tmp_path_factory):
    from evaluation import evaluate
    return evaluate(splits, tmp_path_factory.mktemp("experiment"))
