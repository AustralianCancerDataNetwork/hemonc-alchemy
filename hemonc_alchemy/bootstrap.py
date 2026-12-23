"""Import a source snapshot into the configured HemOnc development target."""

from __future__ import annotations

import argparse
import hashlib
import os
from datetime import UTC, date, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any, cast

import sqlalchemy as sa
from oa_configurator import ResolvedDatabase, physical_schema_of
from sqlalchemy.orm import Session

from .config import create_hemonc_engine, get_hemonc_context
from .model import entities
from .model.base import Base, concrete_entities
from .model.load_record import LoadRecord
from .naming import resolve_source_csv
from .toolkit.loading import load_all


def _source_models(data_dir: Path, table_names: list[str] | None) -> list[Any]:
    generated = cast(list[Any], concrete_entities(entities))
    models = {
        model.__tablename__: model
        for model in generated
        if getattr(model, "filename", None)
    }
    selected = table_names if table_names is not None else sorted(models)
    unknown = set(selected) - models.keys()
    if unknown:
        raise ValueError(f"Unknown source tables: {', '.join(sorted(unknown))}")
    found = []
    for name in dict.fromkeys(selected):
        path, ambiguous = resolve_source_csv(data_dir, name)
        if ambiguous:
            raise ValueError(f"Ambiguous source CSVs for {name}: {ambiguous}")
        if path is not None:
            found.append(models[name])
        elif table_names is not None:
            raise FileNotFoundError(f"No source CSV for {name} under {data_dir}")
    if not found:
        raise FileNotFoundError(f"No HemOnc source CSVs found under {data_dir}")
    return found


def _prepare_target(engine: sa.Engine, *, rebuild: bool) -> None:
    schema = physical_schema_of(engine, schema_tag="primary")
    names = {table.name for table in Base.metadata.tables.values()}
    with engine.begin() as connection:
        if schema is not None and engine.dialect.name in {"duckdb", "postgresql"}:
            connection.execute(sa.schema.CreateSchema(schema, if_not_exists=True))
        present = set(sa.inspect(connection).get_table_names(schema=schema))
        if names.intersection(present) and not rebuild:
            raise ValueError(
                "The target already contains HemOnc tables; use --rebuild only for a disposable target"
            )
        if rebuild:
            for name in sorted(
                {f"_staging_{name}" for name in names}.intersection(present)
            ):
                table = sa.Table(name, sa.MetaData(), schema="primary")
                connection.execute(sa.schema.DropTable(table, if_exists=True))
                if engine.dialect.name == "duckdb":
                    sequence = sa.Sequence(f"{name}_rownum_seq", schema="primary")
                    connection.execute(sa.schema.DropSequence(sequence, if_exists=True))
    if rebuild:
        Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _sources_sha256(data_dir: Path, models: list[Any]) -> str:
    """Hash every loaded source file, so two loads of the same files match."""
    lines = []
    for model in models:
        path, _ = resolve_source_csv(data_dir, model.__tablename__)
        if path is None:
            raise FileNotFoundError(
                f"No source CSV for {model.__tablename__} under {data_dir}"
            )
        lines.append(f"{model.__tablename__}\t{_file_sha256(path)}\n")
    return hashlib.sha256("".join(sorted(lines)).encode()).hexdigest()


def _change_log_date(data_dir: Path) -> date | None:
    """The newest entry in the snapshot's change log, when openpyxl can read it."""
    path = data_dir / "change_log.xlsx"
    try:
        import openpyxl
    except ImportError:
        return None
    if not path.is_file():
        return None
    workbook = openpyxl.load_workbook(path, read_only=True)
    try:
        dates = [
            row[0]
            for row in workbook.worksheets[0].iter_rows(min_row=2, values_only=True)
            if row and isinstance(row[0], date)
        ]
    finally:
        workbook.close()
    newest = max(dates, default=None)
    return newest.date() if isinstance(newest, datetime) else newest


def _alchemy_version() -> str:
    try:
        return version("hemonc-alchemy")
    except PackageNotFoundError:
        return "unknown"


def bootstrap_database(
    resolved: ResolvedDatabase,
    data_dir: Path,
    *,
    rebuild: bool = False,
    table_names: list[str] | None = None,
    kb_version: str | None = None,
) -> dict[str, dict[str, int]]:
    """Load available sources; an explicit rebuild resets only HemOnc tables.

    Vocabulary and unrelated tables are retained. Each primary load can
    commit before its child loads complete.
    """
    models = _source_models(data_dir, table_names)
    engine = create_hemonc_engine(resolved)
    try:
        _prepare_target(engine, rebuild=rebuild)
        counts = {}
        with Session(engine) as session:
            for model in models:
                counts[model.__tablename__] = load_all(
                    session,
                    model,
                    data_dir,
                    chunksize=100_000,
                    resolved=resolved,
                    staging_schema_tag="primary",
                )
                session.commit()
            session.merge(
                LoadRecord(
                    id=1,
                    loaded_at=datetime.now(UTC).replace(tzinfo=None),
                    alchemy_version=_alchemy_version(),
                    kb_version=kb_version,
                    kb_change_log_date=_change_log_date(data_dir),
                    source_sha256=_sources_sha256(data_dir, models),
                    source_tables=len(models),
                )
            )
            session.commit()
        return counts
    finally:
        engine.dispose()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(os.getenv("HEMONC_DATA_DIR", "data/Tables")),
    )
    parser.add_argument(
        "--table",
        action="append",
        dest="tables",
        help="Source table to import; repeat to select several",
    )
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help="Reset HemOnc tables in the selected disposable target",
    )
    parser.add_argument(
        "--kb-version",
        default=os.getenv("HEMONC_KB_VERSION"),
        help="HemOncKB Dataverse version of the snapshot, such as 55.0",
    )
    args = parser.parse_args(argv)
    _, resolved = get_hemonc_context()
    print(f"HemOnc target: {resolved.name}")
    counts = bootstrap_database(
        resolved,
        args.data_dir,
        rebuild=args.rebuild,
        table_names=args.tables,
        kb_version=args.kb_version,
    )
    for name, totals in counts.items():
        print(name, totals)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
