import subprocess
import sys

import joblib
import pandas as pd
import pytest

import common
import experiment
from conftest import MODELS, RATIOS, ROOT, labels

ALGORITHMS = {"nb": "GaussianNB", "lr": "LogisticRegression",
              "dt": "DecisionTreeClassifier", "rf": "RandomForestClassifier"}


@pytest.mark.full
@pytest.mark.parametrize("name", [f"{m}_{r}" for r in RATIOS for m in MODELS])
def test_model01_fit_reload_and_replay(evaluation, splits, name):
    results, _ = evaluation
    row = results.loc[name]
    key, ratio = name.split("_")
    assert row.algorithm == ALGORITHMS[key]
    assert row.columns_match and row.features == 55
    for phase, data in zip(["train", "test"], splits[int(ratio)]):
        assert row[f"{phase}_n"] == len(data)
        assert row[f"{phase}_classes"]
        assert row[f"{phase}_different"] == 0


@pytest.mark.full
def test_model02_manual_nb_all_predictions(evaluation):
    _, work = evaluation
    params = ROOT / "results/nb_params_80.csv"
    actual = pd.read_csv(params)
    assert len(actual) == 110 and actual["var"].gt(0).all()
    pd.testing.assert_frame_equal(actual, pd.read_csv(work / "results/nb_params_80.csv"), check_exact=True)
    assert experiment.check_nb_params(params, work / "models/nb_80.joblib", ROOT / "splits/test_20.csv") == 100


def test_model03_cli_round_trip(tmp_path, splits):
    train, test = splits[90]
    for phase, frame in [("train", train), ("test", test)]:
        src = tmp_path / f"{phase}_qa.csv"
        frame.head(120).to_csv(src, index=False)
        args = ["--model", "dt"] if phase == "train" else ["--model-file", "models/dt_qa.joblib"]
        run = subprocess.run([sys.executable, ROOT / f"{phase}.py", f"--{phase}", src, *args],
                             cwd=tmp_path, capture_output=True, text=True, check=True)
        model = joblib.load(tmp_path / "models/dt_qa.joblib")
        output = pd.read_csv(tmp_path / f"predictions/{phase}_pred_dt_qa.csv")
        pd.testing.assert_frame_equal(output.drop(columns="prediksi"), frame.head(120))
        assert output.prediksi.tolist() == model.predict(common.get_features(frame.head(120))).tolist()
        accuracy = labels(output).eq(output.prediksi).mean()
        assert f"Accuracy  : {accuracy:.4f}" in run.stdout
        assert (tmp_path / f"results/cm_{phase}_dt_qa.png").read_bytes().startswith(b"\x89PNG")


def test_model04_invalid_model_and_missing_file(tmp_path):
    with pytest.raises(ValueError, match="tidak dikenal"):
        common.make_model("other")
    run = subprocess.run([sys.executable, ROOT / "test.py", "--test", "test.csv",
                          "--model-file", "absent.joblib"], cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode != 0 and "tidak ditemukan" in run.stderr
    assert not (tmp_path / "predictions").exists()


def test_model05_cli_does_not_publish_invalid_output(tmp_path, splits):
    model = ROOT / "models/dt_90.joblib"
    source = tmp_path / "invalid.csv"
    splits[90][1].head(1).assign(final_result="Invalid").to_csv(source, index=False)
    result = subprocess.run([sys.executable, ROOT / "test.py", "--test", source,
                             "--model-file", model], cwd=tmp_path, text=True, capture_output=True)
    assert result.returncode != 0 and "tidak dikenal" in result.stderr
    assert not (tmp_path / "predictions/test_pred_dt_90.csv").exists(), "Invalid test data published to CSV"
