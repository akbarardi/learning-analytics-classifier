"""Run only inside the worker's disposable copy. First stdout line is the ready URL."""
import sys
from pathlib import Path

import pandas as pd
import xlwt
from werkzeug.serving import make_server

root = Path.cwd()
sys.path.insert(0, str(root))
from webapp.app import app  # noqa: E402


def write_files(frame, prefix):
    frame.to_csv(f"{prefix}.csv", index=False)
    frame.to_excel(f"{prefix}.xlsx", index=False)
    book = xlwt.Workbook()
    sheet = book.add_sheet("Data")
    for i, row in enumerate([frame.columns.tolist(), *frame.itertuples(index=False, name=None)]):
        for j, value in enumerate(row):
            sheet.write(i, j, value)
    book.save(f"{prefix}.xls")


if __name__ == "__main__":
    source = Path(sys.argv[1])
    train = pd.read_csv(source / "train_90.csv", nrows=160)
    test = pd.read_csv(source / "test_10.csv", nrows=120)
    write_files(train, "train_qa")
    write_files(test, "test_qa")
    test.drop(columns="final_result").to_csv("unlabeled.csv", index=False)
    test.head(1).assign(final_result="Invalid").to_csv("invalid.csv", index=False)
    test.drop(columns="region").to_csv("missing.csv", index=False)
    train.assign(total_clicks="oops").to_csv("bad_numeric.csv", index=False)
    train.assign(final_result="Pass").to_csv("single.csv", index=False)
    train.assign(region=None).to_csv("empty_region.csv", index=False)
    test.assign(region="New Region").to_csv("new_region.csv", index=False)
    test.head(1).to_csv("one.csv", index=False)
    with make_server("127.0.0.1", int(sys.argv[2]), app) as server:
        print(f"http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
