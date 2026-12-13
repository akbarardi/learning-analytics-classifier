from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split


BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "oulad_final.csv"
SPLITS_DIR = BASE_DIR / "splits"
TARGET_COL = "final_result"
RANDOM_STATE = 42

SPLIT_CONFIGS = [
    (0.25, "train_75.csv", "test_25.csv", "75:25"),
    (0.20, "train_80.csv", "test_20.csv", "80:20"),
    (0.10, "train_90.csv", "test_10.csv", "90:10"),
]


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"File {INPUT_PATH} tidak ditemukan. Jalankan prepare_data.py terlebih dahulu."
        )

    SPLITS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Membaca dataset: {INPUT_PATH}")
    df = pd.read_csv(INPUT_PATH)
    print(f"Total data: {len(df):,} baris, {df.shape[1]} kolom\n")

    print("=" * 65)
    print("RINGKASAN STRATIFIED SPLIT (stratify=final_result, random_state=42)")
    print("=" * 65)

    for test_size, train_name, test_name, ratio_label in SPLIT_CONFIGS:
        train_df, test_df = train_test_split(
            df,
            test_size=test_size,
            stratify=df[TARGET_COL],
            random_state=RANDOM_STATE,
        )

        train_path = SPLITS_DIR / train_name
        test_path = SPLITS_DIR / test_name

        train_df.to_csv(train_path, index=False)
        test_df.to_csv(test_path, index=False)

        train_dist = (
            train_df[TARGET_COL].value_counts(normalize=True).mul(100).round(2).to_dict()
        )
        test_dist = (
            test_df[TARGET_COL].value_counts(normalize=True).mul(100).round(2).to_dict()
        )

        print(f"\nRasio {ratio_label}:")
        print(f"  - {train_name:<14}: {len(train_df):>6,} baris ({len(train_df)/len(df)*100:.2f}%) | Distribusi (%): {train_dist}")
        print(f"  - {test_name:<14}: {len(test_df):>6,} baris ({len(test_df)/len(df)*100:.2f}%) | Distribusi (%): {test_dist}")

    print("\n" + "=" * 65)
    print(f"Semua file split berhasil disimpan di folder: {SPLITS_DIR}")


if __name__ == "__main__":
    main()
