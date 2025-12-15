#!/usr/bin/env python3
"""
Translate existing Chinese text in DB fields into English (via CSV workflow).

This script is intentionally conservative: it *extracts* rows that contain CJK
characters into a CSV for human/controlled translation, then *applies* the
translations back to the database with an "original value matches" guard.

Examples:
  # 1) Extract rows that contain Chinese into a CSV (default scope: business tables)
  python scripts/translate_db_zh_to_en.py extract --out translations.csv

  # 2) Fill the "translation" column in translations.csv, then apply
  python scripts/translate_db_zh_to_en.py apply --in translations.csv --commit
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "backend"))


CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")


BUSINESS_FIELDS: dict[str, set[str]] = {
    "datasources": {"name", "description"},
    "scripts": {"name", "description"},
    "script_versions": {"change_description"},
    "report_tasks": {"name", "description", "review_comment"},
    "email_recipients": {"name", "department"},
    "email_recipient_groups": {"name", "description"},
    "mail_templates": {
        "name",
        "description",
        "subject_template",
        "body_template",
        "encrypt_hint",
    },
    "task_email_configs": {"subject_template", "body_template"},
    "roles": {"description"},
    "mail_senders": {"name", "display_name", "remark"},
}


DEFAULT_EXCLUDED_COLUMNS = {
    "password_encrypted",
    "smtp_password_encrypted",
    "encrypt_password",
    "encrypt_password_override",
    "sql_content",
    "file_path",
    "recipients",
    "cc_recipients",
    "email",
    "username",
    "smtp_username",
    "smtp_host",
    "host",
    "database",
}


def _contains_cjk(value: str) -> bool:
    return bool(CJK_RE.search(value))


def _load_env_file(env_file: Path) -> None:
    if not env_file.exists():
        return
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class TargetColumn:
    table_name: str
    column_name: str


def _parse_csv_set(value: str | None) -> set[str]:
    if not value:
        return set()
    return {item.strip() for item in value.split(",") if item.strip()}


def _resolve_targets(
    metadata: Any,
    *,
    scope: str,
    include_tables: set[str],
    exclude_tables: set[str],
    include_columns: set[str],
    exclude_columns: set[str],
) -> list[TargetColumn]:
    tables = metadata.tables

    def table_allowed(table_name: str) -> bool:
        if include_tables and table_name not in include_tables:
            return False
        if table_name in exclude_tables:
            return False
        return True

    targets: list[TargetColumn] = []

    if scope == "business":
        for table_name, cols in BUSINESS_FIELDS.items():
            if table_name not in tables:
                continue
            if not table_allowed(table_name):
                continue
            for col in sorted(cols):
                if include_columns and col not in include_columns:
                    continue
                if col in exclude_columns:
                    continue
                targets.append(TargetColumn(table_name=table_name, column_name=col))
        return targets

    if scope != "all":
        raise ValueError(f"Unknown scope: {scope}")

    from sqlalchemy.sql.sqltypes import String, Text, Unicode, UnicodeText

    for table_name, table in tables.items():
        if not table_allowed(table_name):
            continue
        for column in table.columns:
            col_name = column.name
            if include_columns and col_name not in include_columns:
                continue
            if col_name in exclude_columns:
                continue
            if isinstance(column.type, (String, Text, Unicode, UnicodeText)):
                targets.append(TargetColumn(table_name=table_name, column_name=col_name))

    return sorted(targets, key=lambda t: (t.table_name, t.column_name))


async def _get_sessionmaker_and_engine(database_url: str | None):
    if database_url:
        from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

        engine = create_async_engine(database_url, echo=False, pool_pre_ping=True)
        sessionmaker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        return sessionmaker, engine

    from app.database import AsyncSessionLocal, engine  # type: ignore

    return AsyncSessionLocal, engine


def _pk_dict_from_row(row_mapping: Any, table: Any, pk_cols: list[str]) -> dict[str, Any]:
    return {pk: row_mapping[table.columns[pk]] for pk in pk_cols}


async def extract_to_csv(
    *,
    database_url: str | None,
    env_file: Path | None,
    scope: str,
    include_tables: set[str],
    exclude_tables: set[str],
    include_columns: set[str],
    exclude_columns: set[str],
    out_path: Path,
    limit_per_column: int | None,
) -> int:
    if env_file:
        _load_env_file(env_file)

    from sqlalchemy import select
    from app.models import Base  # type: ignore

    sessionmaker, engine = await _get_sessionmaker_and_engine(database_url)
    targets = _resolve_targets(
        Base.metadata,
        scope=scope,
        include_tables=include_tables,
        exclude_tables=exclude_tables,
        include_columns=include_columns,
        exclude_columns=exclude_columns,
    )

    extracted = 0
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["table", "column", "pk", "original", "translation"],
            quoting=csv.QUOTE_ALL,
        )
        writer.writeheader()

        async with sessionmaker() as session:
            for target in targets:
                table = Base.metadata.tables[target.table_name]
                if target.column_name not in table.columns:
                    continue

                pk_cols = [c.name for c in table.primary_key.columns]
                if not pk_cols:
                    continue

                column = table.columns[target.column_name]
                stmt = select(*(table.columns[pk] for pk in pk_cols), column)

                per_col_count = 0
                result = await session.stream(stmt.execution_options(stream_results=True))
                async for row in result:
                    mapping = row._mapping
                    value = mapping.get(column)
                    if not isinstance(value, str) or not value:
                        continue
                    if not _contains_cjk(value):
                        continue

                    writer.writerow(
                        {
                            "table": target.table_name,
                            "column": target.column_name,
                            "pk": json.dumps(_pk_dict_from_row(mapping, table, pk_cols), ensure_ascii=False),
                            "original": value,
                            "translation": "",
                        }
                    )
                    extracted += 1
                    per_col_count += 1
                    if limit_per_column and per_col_count >= limit_per_column:
                        break

    if database_url:
        await engine.dispose()

    return extracted


def _read_apply_rows(in_path: Path) -> Iterable[dict[str, str]]:
    with in_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        required = {"table", "column", "pk", "original", "translation"}
        if not required.issubset(set(reader.fieldnames or [])):
            missing = required - set(reader.fieldnames or [])
            raise ValueError(f"CSV missing columns: {sorted(missing)}")
        for row in reader:
            yield {k: (row.get(k) or "").strip() for k in required}


async def apply_from_csv(
    *,
    database_url: str | None,
    env_file: Path | None,
    in_path: Path,
    commit: bool,
) -> dict[str, int]:
    if env_file:
        _load_env_file(env_file)

    from sqlalchemy import and_, select, update
    from app.models import Base  # type: ignore

    sessionmaker, engine = await _get_sessionmaker_and_engine(database_url)

    updated_rows = 0
    skipped_no_translation = 0
    skipped_mismatch = 0
    skipped_missing = 0

    async with sessionmaker() as session:
        tx = await session.begin()
        try:
            for row in _read_apply_rows(in_path):
                if not row["translation"]:
                    skipped_no_translation += 1
                    continue

                table_name = row["table"]
                column_name = row["column"]
                table = Base.metadata.tables.get(table_name)
                if not table or column_name not in table.columns:
                    skipped_missing += 1
                    continue

                try:
                    pk_dict = json.loads(row["pk"])
                except json.JSONDecodeError:
                    skipped_missing += 1
                    continue
                if not isinstance(pk_dict, dict) or not pk_dict:
                    skipped_missing += 1
                    continue

                conditions = [table.columns[k] == v for k, v in pk_dict.items() if k in table.columns]
                if not conditions:
                    skipped_missing += 1
                    continue
                where = and_(*conditions)

                current_stmt = select(table.columns[column_name]).where(where)
                current_value = (await session.execute(current_stmt)).scalar_one_or_none()
                if current_value is None:
                    skipped_missing += 1
                    continue

                if current_value != row["original"]:
                    skipped_mismatch += 1
                    continue

                if current_value == row["translation"]:
                    continue

                upd = (
                    update(table)
                    .where(where)
                    .values({column_name: row["translation"]})
                )
                await session.execute(upd)
                updated_rows += 1

            if commit:
                await tx.commit()
            else:
                await tx.rollback()
        except Exception:
            await tx.rollback()
            raise

    if database_url:
        await engine.dispose()

    return {
        "updated": updated_rows,
        "skipped_no_translation": skipped_no_translation,
        "skipped_mismatch": skipped_mismatch,
        "skipped_missing": skipped_missing,
        "committed": 1 if commit else 0,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Translate DB Chinese text into English via CSV workflow.")
    parser.add_argument("--database-url", default=None, help="Override DATABASE_URL (otherwise use app.config Settings).")
    parser.add_argument(
        "--env-file",
        default=None,
        help="Optional .env file to load (default: backend/.env if exists).",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    extract = sub.add_parser("extract", help="Extract rows containing CJK chars into a CSV.")
    extract.add_argument("--out", default="translations.csv", help="Output CSV path.")
    extract.add_argument("--scope", choices=["business", "all"], default="business")
    extract.add_argument("--tables", default="", help="Comma-separated table allowlist.")
    extract.add_argument("--exclude-tables", default="", help="Comma-separated table denylist.")
    extract.add_argument("--columns", default="", help="Comma-separated column allowlist.")
    extract.add_argument("--exclude-columns", default="", help="Comma-separated column denylist.")
    extract.add_argument("--limit-per-column", type=int, default=None, help="Max extracted rows per table.column.")

    apply_cmd = sub.add_parser("apply", help="Apply translations from a CSV back to DB.")
    apply_cmd.add_argument("--in", dest="in_path", required=True, help="Input CSV path from 'extract'.")
    apply_cmd.add_argument("--commit", action="store_true", help="Actually commit changes (default: rollback).")

    return parser


async def _main_async() -> int:
    parser = build_parser()
    args = parser.parse_args()

    env_file: Path | None
    if args.env_file:
        env_file = Path(args.env_file)
    else:
        default_env = BASE_DIR / "backend" / ".env"
        env_file = default_env if default_env.exists() else None

    if args.command == "extract":
        exclude_columns = _parse_csv_set(args.exclude_columns) | DEFAULT_EXCLUDED_COLUMNS
        extracted = await extract_to_csv(
            database_url=args.database_url,
            env_file=env_file,
            scope=args.scope,
            include_tables=_parse_csv_set(args.tables),
            exclude_tables=_parse_csv_set(args.exclude_tables),
            include_columns=_parse_csv_set(args.columns),
            exclude_columns=exclude_columns,
            out_path=Path(args.out),
            limit_per_column=args.limit_per_column,
        )
        print(f"Extracted {extracted} rows -> {args.out}")
        return 0

    if args.command == "apply":
        stats = await apply_from_csv(
            database_url=args.database_url,
            env_file=env_file,
            in_path=Path(args.in_path),
            commit=bool(args.commit),
        )
        print(json.dumps(stats, ensure_ascii=False, indent=2))
        if not args.commit:
            print("NOTE: No changes committed (use --commit to persist).")
        return 0

    raise AssertionError("unreachable")


def main() -> int:
    return asyncio.run(_main_async())


if __name__ == "__main__":
    raise SystemExit(main())
