import hashlib
import json
import shutil
import subprocess
import sys
import zipfile

import pandas as pd
import pytest

from conftest import COUNTS, FEATURES, KEY, NUMBERS, REPORTS, ROOT, labels


def test_data01_schema_and_domains(dataset):
    assert len(dataset) >= 5000 and len(FEATURES) >= 10
    assert set(dataset) == set(FEATURES + ["id_student", "code_presentation", "final_result"])
    assert dataset.shape == (32593, 22)
    numeric = dataset.select_dtypes("number")
    assert set(numeric) == set(NUMBERS + ["id_student"])
    assert numeric.drop(columns="date_registration").ge(0).all().all()
    assert dataset.avg_score.between(0, 100).all()
    assert dataset.num_banked.le(dataset.num_assessments).all()
    assert dataset.unique_vle_accessed.le(dataset.total_vle_materials).all()


def test_data02_integrity_and_class_balance(dataset):
    assert not dataset.isna().any().any()
    assert not dataset.duplicated(KEY).any()
    assert dataset.id_student.nunique() == 28785
    assert dataset.final_result.value_counts().to_dict() == COUNTS
    assert labels(dataset).value_counts().to_dict() == {"Lulus": 15385, "Tidak Lulus": 17208}
    assert dataset.imd_band.eq("Unknown").sum() == 1111


@pytest.mark.raw
def test_data03_rebuild_from_seven_uci_tables(tmp_path, dataset, splits):
    archive = REPORTS / "oulad.zip"
    if not archive.exists():
        pytest.skip("Download the UCI archive to reports/oulad.zip first")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert digest == "f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4"
    raw = tmp_path / "data"
    raw.mkdir()
    sizes = {}
    with zipfile.ZipFile(archive) as source:
        for table in ["courses", "assessments", "studentAssessment", "studentInfo",
                      "studentRegistration", "studentVle", "vle"]:
            path = raw / f"{table}.csv"
            with source.open(path.name) as stream, path.open("wb") as out:
                shutil.copyfileobj(stream, out)
            with path.open("rb") as stream:
                sizes[table] = sum(1 for _ in stream) - 1
    shutil.copy(ROOT / "prepare_data.py", tmp_path)
    subprocess.run([sys.executable, "prepare_data.py"], cwd=tmp_path, check=True)
    source = pd.read_csv(raw / "studentInfo.csv", na_values="?")
    pd.testing.assert_frame_equal(source[KEY + ["final_result"]], dataset[KEY + ["final_result"]])
    rebuilt = pd.read_csv(tmp_path / "oulad_final.csv")
    pd.testing.assert_frame_equal(rebuilt, dataset, check_exact=True)
    reg = pd.read_csv(raw / "studentRegistration.csv", na_values="?").set_index(KEY)
    dates = reg.date_registration
    assert dates.index.is_unique
    assert dataset.set_index(KEY).loc[dates[dates.isna()].index, "date_registration"].eq(dates.median()).all()
    measures = {"sha256": digest, "rows": sizes, "missing_registration": int(dates.isna().sum()),
                "global_median": float(dates.median()), "by_split": {}}
    for ratio, (train, test) in splits.items():
        tr, te = [dates.loc[part.set_index(KEY).index] for part in (train, test)]
        measures["by_split"][ratio] = dict(train_missing=int(tr.isna().sum()),
            test_missing=int(te.isna().sum()), train_median=float(tr.median()),
            affected_values=int(dates.isna().sum()) if tr.median() != dates.median() else 0)
    assessments = pd.read_csv(raw / "assessments.csv")
    submitted = pd.read_csv(raw / "studentAssessment.csv")
    exam_ids = assessments.loc[assessments.assessment_type.eq("Exam"), "id_assessment"]
    measures["exam_submissions"] = int(submitted.id_assessment.isin(exam_ids).sum())
    measures["after_day_90"] = int(submitted.date_submitted.gt(90).sum())
    (REPORTS / "raw.json").write_text(json.dumps(measures, indent=2))


@pytest.mark.raw
def test_data04_independent_feature_and_timing_audit(dataset):
    archive = REPORTS / "oulad.zip"
    if not archive.exists():
        pytest.skip("Download the UCI archive to reports/oulad.zip first")
    with zipfile.ZipFile(archive) as source:
        grades = pd.read_csv(source.open("studentAssessment.csv"), na_values="?")
        items = pd.read_csv(source.open("assessments.csv"), na_values="?")
    merged = grades.merge(items, on="id_assessment", validate="many_to_one")
    assert len(merged) == len(grades)
    final = dataset.set_index(KEY)
    aggregate = merged.groupby(KEY).score.agg(["size", "mean"]).reindex(final.index).fillna(0)
    assert aggregate["size"].eq(final.num_assessments).all()
    assert aggregate["mean"].round(4).eq(final.avg_score).all()
    clicks = final.total_clicks.div(final.active_days.replace(0, float("nan"))).fillna(0)
    assert clicks.round(4).eq(final.avg_clicks_per_day).all()
    exams = merged.loc[merged.assessment_type.eq("Exam") & merged.score.notna()]
    assert exams.set_index(KEY).index.isin(final.index).all()
    print("Scored exam enrollments:", len(exams.drop_duplicates(KEY)),
          "Submissions after day 90:", int(merged.date_submitted.gt(90).sum()),
          "Unique material counts vs offerings:", final.total_vle_materials.nunique(),
          dataset[KEY[:2]].drop_duplicates().shape[0])
