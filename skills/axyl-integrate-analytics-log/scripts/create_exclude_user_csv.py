#!/usr/bin/env python3
"""Create an analytics exclude-user CSV from the skill asset template."""

import argparse
import csv
import os
import unicodedata
from pathlib import Path


EXPECTED_HEADER = ["title", "appIdGroup", "identifier", "identifierValue"]
FORMULA_PREFIXES = ("=", "+", "-", "@")
MAX_CELL_LENGTH = 512
# Shared fallback deviceIds sent when no real identifier exists; registering one excludes unrelated users.
SHARED_FALLBACK_DEVICE_IDS = {"0", "unknown"}
# Every pre-login row carries userId "0"; registering it excludes all pre-login rows.
PRE_LOGIN_USER_ID = "0"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--appid-group", required=True)
    parser.add_argument("--identifier", required=True, choices=("userId", "deviceId"))
    parser.add_argument(
        "--identifier-value",
        required=True,
        action="append",
        help="Repeat to write one row per identifier value",
    )
    return parser.parse_args()


def validate_csv_cell(label: str, value: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise ValueError(f"{label} must not be empty")
    if len(normalized) > MAX_CELL_LENGTH:
        raise ValueError(f"{label} must be at most {MAX_CELL_LENGTH} characters")
    if normalized.startswith(FORMULA_PREFIXES):
        raise ValueError(f"{label} must not start with a spreadsheet formula prefix")
    if any(unicodedata.category(character) == "Cc" for character in normalized):
        raise ValueError(f"{label} must not contain control characters")
    return normalized


def resolve_output(output: Path) -> Path:
    output_root = Path.cwd().resolve()
    candidate = output_root / output if not output.is_absolute() else output
    # Keep the final component unresolved so O_EXCL/O_NOFOLLOW rejects even a dangling symlink.
    resolved = candidate.parent.resolve() / candidate.name
    if resolved.suffix.lower() != ".csv":
        raise ValueError("output must use the .csv extension")
    if resolved == output_root or output_root not in resolved.parents:
        raise ValueError("output must stay within the current working directory")
    return resolved


def main() -> None:
    args = parse_args()
    output = resolve_output(args.output)
    template = Path(__file__).resolve().parent.parent / "assets" / "exclude_user_template.csv"

    with template.open("r", encoding="utf-8-sig", newline="") as template_file:
        header = next(csv.reader(template_file), None)
    if header != EXPECTED_HEADER:
        raise ValueError(f"unexpected template header: {header}")

    title = validate_csv_cell("title", args.title)
    appid_group = validate_csv_cell("appid-group", args.appid_group)
    values = []
    for index, value in enumerate(args.identifier_value, start=1):
        normalized = validate_csv_cell(f"identifier-value #{index}", value)
        if args.identifier == "deviceId" and normalized.casefold() in SHARED_FALLBACK_DEVICE_IDS:
            raise ValueError(
                f"identifier-value #{index}: shared fallback deviceId {normalized!r} must not be registered"
            )
        if args.identifier == "userId" and normalized == PRE_LOGIN_USER_ID:
            raise ValueError(f"identifier-value #{index}: pre-login userId {normalized!r} must not be registered")
        if normalized not in values:
            values.append(normalized)
    rows = [[title, appid_group, args.identifier, value] for value in values]
    output.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(output, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8-sig", newline="") as output_file:
            writer = csv.writer(output_file, lineterminator="\r\n")
            writer.writerow(EXPECTED_HEADER)
            writer.writerows(rows)
    except BaseException:
        # Leave no truncated CSV behind; O_EXCL would block a retry at the same path.
        output.unlink(missing_ok=True)
        raise


if __name__ == "__main__":
    main()
