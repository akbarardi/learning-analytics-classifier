import io
import shutil

import pytest

from conftest import ROOT
from webapp import app as server


@pytest.fixture
def client(tmp_path, monkeypatch):
    for attr in ["MODELS_DIR", "PREDICTIONS_DIR", "RESULTS_DIR", "UPLOAD_DIR"]:
        path = tmp_path / attr
        path.mkdir()
        monkeypatch.setattr(server, attr, path)
    return server.app.test_client()


def test_web01_empty_state_and_missing_download(client):
    assert "Belum ada hasil" in client.get("/").text
    assert "Belum ada model" in client.get("/test").text
    for path in ["/download/missing.csv", "/results/missing.png"]:
        response = client.get(path)
        assert response.status_code == 404 and "tidak ditemukan" in response.text


@pytest.mark.parametrize("route,field", [("/train", "model"), ("/test", "model_file")])
def test_web02_invalid_choice_and_missing_file(client, route, field):
    response = client.post(route, data={field: "missing"})
    assert "yang valid" in response.text and "alert-success" not in response.text
    shutil.copy(ROOT / "models/dt_90.joblib", server.MODELS_DIR)
    response = client.post(route, data={field: "dt" if route == "/train" else "dt_90.joblib"})
    assert "Pilih file terlebih dahulu" in response.text


def test_web03_request_limit(client):
    limit = server.app.config["MAX_CONTENT_LENGTH"]
    assert limit == 50 * 1024**2
    response = client.post("/train", data={"model": "dt", "file": (io.BytesIO(b"0" * limit), "big.csv")})
    assert response.status_code == 413 and "terlalu besar" in response.text
    assert not list(server.UPLOAD_DIR.iterdir())


def test_web04_corrupt_local_model(client, splits):
    (server.MODELS_DIR / "broken.joblib").write_bytes(b"")
    data = splits[90][1].head(1).to_csv(index=False).encode()
    response = client.post("/test", data={"model_file": "broken.joblib", "file": (io.BytesIO(data), "test.csv")})
    assert not list(server.UPLOAD_DIR.iterdir())
    assert response.status_code < 500 and "alert-danger" in response.text, response.status


def test_web05_protect_existing_experiment(client, splits):
    model = server.MODELS_DIR / "dt_80.joblib"
    shutil.copy(ROOT / "models/dt_80.joblib", model)
    before = model.read_bytes()
    data = splits[80][0].head(120).to_csv(index=False).encode()
    response = client.post("/train", data={"model": "dt", "file": (io.BytesIO(data), "unrelated_80.csv")})
    assert not list(server.UPLOAD_DIR.iterdir())
    assert response.status_code < 500
    assert model.read_bytes() == before, "Unrelated upload silently replaced dt_80.joblib"


def test_web06_full_matrix_and_preview(client, splits):
    import base64
    import re

    import numpy as np
    import pandas as pd
    from conftest import labels
    from evaluation import measure

    shutil.copy(ROOT / "models/dt_90.joblib", server.MODELS_DIR)
    test = splits[90][1]
    response = client.post("/test", data={"model_file": "dt_90.joblib",
                           "file": (io.BytesIO(test.to_csv(index=False).encode()), "test.csv")})
    [exported_path] = server.PREDICTIONS_DIR.glob("*/test_pred_dt_90.csv")
    exported = pd.read_csv(exported_path)
    pd.testing.assert_frame_equal(test, exported.drop(columns="prediksi"))
    counts = measure(labels(test), exported.prediksi)
    matrix = np.array([[counts["tp"], counts["fn"]], [counts["fp"], counts["tn"]]])
    assert matrix.tolist() == [[1450, 89], [158, 1563]]
    encoded = re.search(r'data:image/png;base64,([^"]+)', response.text).group(1)
    assert base64.b64decode(encoded).startswith(b"\x89PNG")
    assert encoded == server.cm_to_base64(matrix, "Test - dt_90")
    assert response.text.count("<tr>") == 100
