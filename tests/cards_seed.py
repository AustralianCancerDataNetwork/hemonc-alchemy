"""A small seeded HemOnc schema for card and lookup tests, on any backend.

Rows exercise the fixed join errors: a historical variant row inserted before
the current one, a qualified study token, a NULL study CUI beside a known but
different one, two biomarker cohorts of one study, and withdrawn markers.
"""

from __future__ import annotations

import enum
from datetime import date, datetime, time

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import Session

from hemonc_alchemy.config import create_default_hemonc_engine
from hemonc_alchemy.model import Base


def naive(year: int, month: int, day: int) -> datetime:
    """A naive midnight, matching the source's timezone-free timestamps."""
    return datetime.combine(date(year, month, day), time())


_DUMMY_DATE = naive(2020, 1, 1)


def _python_type(column_type):
    try:
        return column_type.python_type
    except NotImplementedError:
        impl = getattr(column_type, "impl_instance", None) or getattr(
            column_type, "impl", None
        )
        return (
            _python_type(impl) if impl is not None and impl is not column_type else str
        )


def _dummy(column: sa.Column):
    python_type = _python_type(column.type)
    if isinstance(python_type, type) and issubclass(python_type, enum.Enum):
        return next(iter(python_type))
    if python_type is bool:
        return False
    if python_type in (int, float):
        return python_type(0)
    if python_type is datetime:
        return _DUMMY_DATE
    if python_type is date:
        return _DUMMY_DATE.date()
    return ""


def complete(table: sa.Table, values: dict) -> dict:
    """Fill every NOT NULL column the test did not set with a neutral value."""
    row = dict(values)
    for column in table.columns:
        if column.name in row or column.nullable or column.autoincrement is True:
            continue
        if column.primary_key and column.name == "id":
            continue
        row[column.name] = _dummy(column)
    return row


def insert(session: Session, name: str, *rows: dict) -> None:
    table = Base.metadata.tables[f"primary.{name}"]
    for row in rows:
        session.execute(table.insert().values(**complete(table, row)))


def enum_value(table: str, column: str, value: str):
    """The enum member stored for a raw source value."""
    python_type = _python_type(Base.metadata.tables[f"primary.{table}"].c[column].type)
    if not (isinstance(python_type, type) and issubclass(python_type, enum.Enum)):
        return value
    return next(m for m in python_type if m.value == value or m.name == value)


def seed(session: Session) -> None:
    insert(
        session,
        "conditions",
        {
            "id": 1,
            "condition_cui": 1,
            "condition": "Lung cancer",
            "section": enum_value("conditions", "section", "thoracic oncology"),
            "map_snomed": "254637007",
            "map_type_snomed": enum_value("conditions", "map_type_snomed", "exact"),
        },
        {"id": 2, "condition_cui": 2, "condition": "Breast cancer"},
        {"id": 3, "condition_cui": 3, "condition": "Thoracic cancer"},
    )
    insert(
        session,
        "regimens",
        {
            "id": 1,
            "regimen_cui": 10,
            "regimen_name": "Regimen A",
            "variantcount": 99,
            "variantcountdate": naive(2026, 5, 22),
            "sact_modalities": 2,
        },
        {"id": 2, "regimen_cui": 20, "regimen_name": "Regimen B", "variantcount": 0},
    )
    # The historical row comes first so that row order can never choose it.
    insert(
        session,
        "variants",
        {
            "id": 1,
            "variant_cui": 100,
            "version": -1,
            "regimen_cui": 10,
            "regimen": "Regimen A",
            "variant": "Historical",
            "sigs": 2,
        },
        {
            "id": 2,
            "variant_cui": 100,
            "version": 1,
            "regimen_cui": 10,
            "regimen": "Regimen A",
            "variant": "Current",
            "sigs": 7,
            "components": 2,
            "portions": 1,
            "routes": 2,
            "cyclesigs": 1,
            "allsigshavedose": True,
            "allsigshavedoseunit": True,
            "allsigshaveroute": True,
        },
        {
            "id": 3,
            "variant_cui": 101,
            "version": 1,
            "regimen_cui": 10,
            "regimen": "Regimen A",
            "variant": "Other",
        },
    )
    insert(
        session,
        "variants_study",
        {"parent_id": 1, "position": 1, "study": "Historical only"},
        {"parent_id": 2, "position": 1, "study": "BRIGHT AML 1003--phase 2"},
        {"parent_id": 2, "position": 2, "study": "ALTAIR"},
        {"parent_id": 2, "position": 3, "study": "B7461001"},
        {"parent_id": 2, "position": 4, "study": "Missing study"},
        {"parent_id": 3, "position": 1, "study": "Other trial"},
    )
    insert(
        session,
        "drugs",
        {
            "id": 1,
            "drug_cui": 7,
            "drug": "Drug A",
            "drug_inn": "druga",
            "main_class": "Antimetabolite",
        },
        {"id": 2, "drug_cui": 8, "drug": "Drug B", "main_class": "Kinase inhibitor"},
    )
    sig = {
        "variant_cui": 100,
        "regimen_cui": 10,
        "regimen": "Regimen A",
        "variant": "Current",
        "portion": "1",
        "cyclesigs": "3-week cycle for four cycles",
        "cycle_length_lb": "21",
        "cycle_length_unit": enum_value("sigs", "cycle_length_unit", "day"),
        "alldays": "1",
        "doseunit": "mg/m2",
    }
    insert(
        session,
        "sigs",
        dict(
            sig,
            id=1,
            component_cui=7,
            component="Drug A",
            doseminnum="100",
            route=enum_value("sigs", "route", "intravenous"),
            component_role=enum_value("sigs", "component_role", "PRIMARY_SYSTEMIC"),
        ),
        dict(
            sig,
            id=2,
            component_cui=8,
            component="Drug B",
            doseminnum="NS",
            route=enum_value("sigs", "route", "oral"),
            component_role=enum_value("sigs", "component_role", "SECONDARY_SYSTEMIC"),
        ),
        dict(
            sig,
            id=3,
            variant_cui=101,
            variant="Other",
            component_cui=7,
            component="Drug A label",
        ),
    )
    insert(
        session,
        "studies",
        {
            "id": 1,
            "study": "BRIGHT AML 1003",
            "substudy": "phase 2",
            "study_cui": 501,
            "substudy_cui": 5011,
            "condition_cui": 1,
            "condition": "Lung cancer",
        },
        {
            "id": 2,
            "study": "BRIGHT AML 1003",
            "substudy": "phase 3",
            "study_cui": 501,
            "substudy_cui": 5012,
            "condition_cui": 1,
            "condition": "Lung cancer",
        },
        {
            "id": 3,
            "study": "ALTAIR",
            "study_cui": None,
            "condition_cui": 1,
            "condition": "Lung cancer",
        },
        {
            "id": 4,
            "study": "B7461001",
            "study_cui": 600,
            "condition_cui": 1,
            "condition": "Lung cancer",
            "biomarker_finding": "ALK-positive",
        },
        {
            "id": 5,
            "study": "B7461001",
            "study_cui": 600,
            "condition_cui": 1,
            "condition": "Lung cancer",
            "biomarker_finding": "ROS1-positive",
        },
        {
            "id": 6,
            "study": "Other trial",
            "study_cui": 700,
            "condition_cui": 2,
            "condition": "Breast cancer",
        },
    )
    result = {
        "regimen_cui": 10,
        "regimen": "Regimen A",
        "condition": "Lung cancer",
        "condition_cui": 1,
    }
    insert(
        session,
        "study_results",
        dict(
            result,
            id=1,
            study="BRIGHT AML 1003",
            study_cui=501,
            substudy_cui=5011,
            context="Non-curative first-line",
            endpoint="OS",
            estimate="0.65",
            est_lb="0.5",
            p_value="<0.001",
        ),
        dict(
            result,
            id=2,
            study="BRIGHT AML 1003",
            study_cui=501,
            substudy_cui=5012,
            context="Phase 3 only",
        ),
        dict(
            result,
            id=3,
            study="ALTAIR",
            study_cui=None,
            context="Curative first-line adjuvant",
        ),
        dict(result, id=4, study="ALTAIR", study_cui=999, context="Different CUI"),
        dict(
            result,
            id=5,
            study="B7461001",
            study_cui=600,
            biomarker_finding="ALK-positive",
            context="ALK cohort",
        ),
        dict(
            result,
            id=6,
            study="B7461001",
            study_cui=600,
            biomarker_finding="ROS1-positive",
            context="ROS1 cohort",
        ),
        dict(
            result,
            id=7,
            study="Unlinked",
            study_cui=800,
            regimen_cui=20,
            context="Non-curative first-line",
        ),
    )
    insert(
        session,
        "refs",
        {
            "id": 1,
            "pmid": 111,
            "study": "BRIGHT AML 1003",
            "study_cui": 501,
            "substudy_cui": 5011,
            "condition_cui": 1,
        },
        {
            "id": 2,
            "pmid": 222,
            "study": "ALTAIR",
            "study_cui": None,
            "condition_cui": 1,
        },
        {
            "id": 3,
            "pmid": 333,
            "study": "B7461001",
            "study_cui": 600,
            "condition_cui": 1,
            "biomarker_finding": "ALK-positive",
        },
        {
            "id": 4,
            "pmid": 444,
            "study": "BRIGHT AML 1003",
            "study_cui": 501,
            "substudy_cui": 5012,
            "condition_cui": 1,
        },
    )
    indication = {
        "regulator": enum_value("indications", "regulator", "FDA"),
        "component_cui": 7,
        "component": "Drug A",
        "condition_cui": 1,
        "condition": "Lung cancer",
        "date": naive(2020, 1, 1),
        "date_raw": "2020-01-01",
        "string": "Approval for lung cancer.",
        "withdrawn": "FALSE",
        "prior_therapy": "0",
    }
    ema = dict(indication, regulator=enum_value("indications", "regulator", "EMA"))
    insert(
        session,
        "indications",
        dict(indication, id=1, study="BRIGHT AML 1003"),
        dict(indication, id=2, study="ALTAIR"),
        dict(indication, id=3, study="ALTAIR", prior_therapy="Platinum-based regimen"),
        dict(
            ema,
            id=4,
            withdrawn="TRUE",
            date=naive(2021, 1, 1),
            date_raw="2021-01-01",
        ),
        dict(
            ema,
            id=5,
            withdrawn="2012-08-08",
            date=naive(2022, 1, 1),
            date_raw="2022-01-01",
        ),
    )
    insert(
        session,
        "indications_regimen_links",
        *(
            {
                "parent_id": pid,
                "position": 1,
                "regimen": "Regimen A",
                "regimen_cui": 10,
                "aligned": True,
            }
            for pid in (1, 2, 3)
        ),
    )
    insert(
        session,
        "variant_eligibility",
        {
            "id": 1,
            "variant_cui": 100,
            "regimen_cui": 10,
            "regimen": "Regimen A",
            "type": "lab",
            "string": "ANC >= 1500",
            "logic_count": "1",
        },
    )
    insert(
        session,
        "variant_eligibility_study",
        {"parent_id": 1, "position": 1, "study": "BRIGHT AML 1003--phase 2"},
    )
    session.flush()


@pytest.fixture(
    params=[
        "sqlite",
        pytest.param("duckdb", marks=[pytest.mark.duckdb, pytest.mark.db_dialect]),
        pytest.param(
            "postgresql", marks=[pytest.mark.postgres, pytest.mark.db_dialect]
        ),
    ]
)
def cards_session(request, tmp_path):
    """A seeded session on SQLite, DuckDB or PostgreSQL."""
    backend = request.param
    if backend == "postgresql":
        engine = request.getfixturevalue("pg_load_engine")
    elif backend == "duckdb":
        pytest.importorskip("duckdb_sqlalchemy")
        engine = create_default_hemonc_engine(f"duckdb:///{tmp_path / 'cards.duckdb'}")
    else:
        engine = create_default_hemonc_engine(f"sqlite:///{tmp_path / 'cards.sqlite'}")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        seed(session)
        session.commit()
        yield session
    if backend != "postgresql":
        engine.dispose()
