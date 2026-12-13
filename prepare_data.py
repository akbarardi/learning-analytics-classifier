from pathlib import Path
import numpy as np
import pandas as pd


DATA_DIR = Path(__file__).resolve().parent / "data"
OUTPUT_PATH = Path(__file__).resolve().parent / "oulad_final.csv"
NA_VALUES = ["?", "", "NA", "NaN", "null", "NULL"]


def load_tables(data_dir: Path) -> dict[str, pd.DataFrame]:
    """Load the 7 OULAD CSV tables with proper missing-value handling."""
    print(f"Membaca 7 tabel OULAD dari: {data_dir}")

    student_info = pd.read_csv(data_dir / "studentInfo.csv", na_values=NA_VALUES)
    student_registration = pd.read_csv(
        data_dir / "studentRegistration.csv", na_values=NA_VALUES
    )
    courses = pd.read_csv(data_dir / "courses.csv", na_values=NA_VALUES)
    assessments = pd.read_csv(data_dir / "assessments.csv", na_values=NA_VALUES)
    student_assessment = pd.read_csv(
        data_dir / "studentAssessment.csv", na_values=NA_VALUES
    )
    vle = pd.read_csv(data_dir / "vle.csv", na_values=NA_VALUES)

    # Read studentVle.csv with memory-efficient dtypes (~10.6M rows)
    student_vle = pd.read_csv(
        data_dir / "studentVle.csv",
        na_values=NA_VALUES,
        dtype={
            "code_module": "category",
            "code_presentation": "category",
            "id_student": "int32",
            "id_site": "int32",
            "date": "int16",
            "sum_click": "int32",
        },
    )

    return {
        "studentInfo": student_info,
        "studentRegistration": student_registration,
        "courses": courses,
        "assessments": assessments,
        "studentAssessment": student_assessment,
        "vle": vle,
        "studentVle": student_vle,
    }


def aggregate_student_vle(student_vle: pd.DataFrame) -> pd.DataFrame:
    """Aggregate VLE clickstream data per (code_module, code_presentation, id_student)."""
    print("Mengagregasi studentVle.csv ...")
    vle_agg = (
        student_vle.groupby(
            ["code_module", "code_presentation", "id_student"], observed=True
        )
        .agg(
            total_clicks=("sum_click", "sum"),
            active_days=("date", "nunique"),
            unique_vle_accessed=("id_site", "nunique"),
        )
        .reset_index()
    )

    vle_agg["code_module"] = vle_agg["code_module"].astype(str)
    vle_agg["code_presentation"] = vle_agg["code_presentation"].astype(str)
    vle_agg["avg_clicks_per_day"] = np.where(
        vle_agg["active_days"] > 0,
        vle_agg["total_clicks"] / vle_agg["active_days"],
        0.0,
    )
    return vle_agg


def aggregate_student_assessment(
    student_assessment: pd.DataFrame, assessments: pd.DataFrame
) -> pd.DataFrame:
    """Join studentAssessment with assessments and aggregate per (code_module, code_presentation, id_student)."""
    print("Mengagregasi studentAssessment.csv ...")
    merged_assess = student_assessment.merge(
        assessments[["id_assessment", "code_module", "code_presentation"]],
        on="id_assessment",
        how="left",
    )

    assess_agg = (
        merged_assess.groupby(
            ["code_module", "code_presentation", "id_student"], as_index=False
        )
        .agg(
            avg_score=("score", "mean"),
            num_assessments=("id_assessment", "count"),
            num_banked=("is_banked", "sum"),
        )
    )
    return assess_agg


def aggregate_vle_materials(vle: pd.DataFrame) -> pd.DataFrame:
    """Count total VLE materials per (code_module, code_presentation)."""
    print("Menghitung jumlah materi VLE per modul dari vle.csv ...")
    vle_materials = (
        vle.groupby(["code_module", "code_presentation"], as_index=False)
        .agg(total_vle_materials=("id_site", "nunique"))
    )
    return vle_materials


def main() -> None:
    tables = load_tables(DATA_DIR)

    student_info = tables["studentInfo"]
    student_registration = tables["studentRegistration"]
    courses = tables["courses"]
    assessments = tables["assessments"]
    student_assessment = tables["studentAssessment"]
    vle = tables["vle"]
    student_vle = tables["studentVle"]

    # 1. Aggregations
    vle_agg = aggregate_student_vle(student_vle)
    assess_agg = aggregate_student_assessment(student_assessment, assessments)
    vle_materials = aggregate_vle_materials(vle)

    # 2. Prevent data leakage by dropping date_unregistration
    reg_clean = student_registration.drop(
        columns=["date_unregistration"], errors="ignore"
    )

    # 3. Left join all tables to studentInfo
    print("Menggabungkan (left join) semua tabel ke studentInfo.csv ...")
    keys_student = ["code_module", "code_presentation", "id_student"]
    keys_module = ["code_module", "code_presentation"]

    df = (
        student_info.merge(reg_clean, on=keys_student, how="left")
        .merge(courses, on=keys_module, how="left")
        .merge(vle_materials, on=keys_module, how="left")
        .merge(vle_agg, on=keys_student, how="left")
        .merge(assess_agg, on=keys_student, how="left")
    )

    # Verify row count matches studentInfo (no rows lost or duplicated)
    assert len(df) == len(student_info), (
        f"Jumlah baris berubah setelah join: {len(df)} vs {len(student_info)}"
    )

    # 4. Handle missing values without dropping student rows
    print("Menangani missing values tanpa menghapus baris mahasiswa ...")

    # Activity & assessment aggregation features: missing means no recorded activity/submission -> 0
    zero_fill_cols = [
        "total_clicks",
        "active_days",
        "unique_vle_accessed",
        "avg_clicks_per_day",
        "avg_score",
        "num_assessments",
        "num_banked",
        "total_vle_materials",
    ]
    for col in zero_fill_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0)

    # Integer count columns back to int64 after fillna
    int_cols = [
        "total_clicks",
        "active_days",
        "unique_vle_accessed",
        "num_assessments",
        "num_banked",
        "total_vle_materials",
    ]
    for col in int_cols:
        if col in df.columns:
            df[col] = df[col].astype("int64")

    # Round floating-point averages cleanly
    for col in ["avg_clicks_per_day", "avg_score"]:
        if col in df.columns:
            df[col] = df[col].round(4)

    # Remaining columns: categorical -> "Unknown", numeric -> median
    for col in df.columns:
        if df[col].isna().any():
            if pd.api.types.is_numeric_dtype(df[col]):
                median_val = df[col].median()
                df[col] = df[col].fillna(median_val)
            else:
                df[col] = df[col].fillna("Unknown")

    # 5. Print summary statistics
    total_rows, total_cols = df.shape
    remaining_missing = int(df.isna().sum().sum())

    print("\n" + "=" * 55)
    print("RINGKASAN DATASET FINAL (oulad_final.csv)")
    print("=" * 55)
    print(f"Total baris         : {total_rows:,}")
    print(f"Total kolom         : {total_cols}")
    print(f"Sisa missing values : {remaining_missing}")
    print("\nDaftar kolom:")
    print(", ".join(df.columns.tolist()))
    print("\nDistribusi final_result:")
    dist_counts = df["final_result"].value_counts()
    dist_pct = df["final_result"].value_counts(normalize=True) * 100
    summary_dist = pd.DataFrame(
        {"Jumlah": dist_counts, "Persentase (%)": dist_pct.round(2)}
    )
    print(summary_dist.to_string())
    print("=" * 55)

    # 6. Save final dataset
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nDataset berhasil disimpan ke: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
