"""
Fetch the genuine public OpenML 'credit-g' (German Credit) real-world dataset (data_id=31)
and save a validated CSV sample + provenance report to datasets/real_world/.
"""
import json
from pathlib import Path
from sklearn.datasets import fetch_openml

OUT_DIR = Path(__file__).resolve().parent.parent / "datasets" / "real_world"


def main():
    print("Fetching OpenML dataset 'credit-g' (data_id=31)...")
    dataset = fetch_openml(data_id=31, as_frame=True, parser="auto")
    df = dataset.frame
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "openml_credit_g.csv"
    df.to_csv(csv_path, index=False)

    report = {
        "name": "OpenML German Credit (credit-g)",
        "provider": "OpenML / UCI Machine Learning Repository",
        "source_url": "https://www.openml.org/d/31",
        "license_name": "Public / CC-BY (UCI / OpenML)",
        "data_provenance_type": "original_real_world",
        "record_count": int(len(df)),
        "field_count": int(len(df.columns)),
        "columns": list(df.columns),
        "missing_values": {col: int(df[col].isna().sum()) for col in df.columns},
        "duplicate_rows": int(df.duplicated().sum()),
    }
    (OUT_DIR / "openml_credit_g_provenance.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Saved {len(df)} real-world records ({len(df.columns)} fields) to {csv_path}")


if __name__ == "__main__":
    main()
