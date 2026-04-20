import csv
from pathlib import Path
from typing import Iterable, Mapping


def _sanitize_csv_value(value: object) -> str:
    if value is None:
        return ""

    text = str(value)
    return text.replace("\u2028", " ").replace("\u2029", " ")


def write_csv(rows: Iterable[Mapping[str, object]], output_path: str, headers: list[str]) -> None:
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()

        for row in rows:
            cleaned_row = {key: _sanitize_csv_value(row.get(key, "")) for key in headers}
            writer.writerow(cleaned_row)
