"""Catalogue contracts on isolated tables; repeat with HEMONC_CATALOGUE_POSTGRES=1."""

import os
from dataclasses import replace

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import Session

from hemonc_alchemy.config import create_default_hemonc_engine
from hemonc_alchemy.toolkit.core import (
    biomarker_subtype_findings,
    regimen_class_conditions,
)
from hemonc_alchemy.toolkit.core.catalogue import (
    CatalogueSpec,
    IndicationSpec,
    Pagination,
    condition_regimen_association_statement,
    get_variant,
    list_indications,
    list_regimens,
    list_variants,
    search_conditions,
)

TABLES = {
    "conditions": "id INTEGER, condition_cui BIGINT, condition TEXT, section TEXT, parent_condition_cui BIGINT",
    "regimens": "id INTEGER, regimen_cui BIGINT, regimen_name TEXT, regimen_type TEXT",
    "variants": "id INTEGER, variant_cui BIGINT, version INTEGER, regimen_cui BIGINT, regimen TEXT, variant TEXT, fullyspecified BOOLEAN",
    "sigs": "id INTEGER, variant_cui BIGINT, component TEXT",
    "studies": "id INTEGER, study TEXT, condition_cui BIGINT, substudy TEXT, study_cui BIGINT, substudy_cui BIGINT, biomarker_finding TEXT",
    "variants_study": "parent_id INTEGER, study TEXT",
    "study_results": "study TEXT, context TEXT, study_cui BIGINT, substudy_cui BIGINT, condition_cui BIGINT, biomarker_finding TEXT",
    "indications": "id INTEGER, condition_cui BIGINT, condition TEXT, component_cui BIGINT, component TEXT, regulator TEXT, withdrawn BOOLEAN, status TEXT, stage TEXT, biomarker TEXT, prior_therapy TEXT",
    "indications_regimen_links": "parent_id INTEGER, regimen_cui BIGINT, aligned BOOLEAN",
}
DATA = {
    "conditions": "(1,1,'Condition A','Area A',NULL),(2,2,'Condition B','Area B',NULL),(3,3,'100% literal','Undefined',NULL)",
    "regimens": "(1,10,'Regimen A','COMPONENT_TO_BASED_REGIMEN'),(2,20,'Regulatory only','COMPONENT_TO_BASED_REGIMEN'),(3,30,'No studies','COMPONENT_TO_BASED_REGIMEN'),(4,40,'Same name','COMPONENT_TO_BASED_REGIMEN'),(5,50,'Same name','COMPONENT_TO_BASED_REGIMEN')",
    "variants": "(1,100,-1,10,'Regimen A','Historical',false),(2,100,0,10,'Regimen A','Latest',false),(3,101,1,10,'Regimen A','No sigs',false),(4,102,1,10,'Regimen A','Other condition',false),(5,300,1,30,'No studies','Unlinked',false),(6,400,1,999,'Broken parent','Orphan',false)",
    "sigs": "(1,100,'Drug A'),(2,100,'Drug B'),(3,102,'Drug B'),(4,300,'Drug A')",
    "studies": "(1,'study-a',1,NULL,11,NULL,NULL),(2,'study-a',2,NULL,11,NULL,NULL),(3,'study-b',2,NULL,12,NULL,NULL),(4,'history-only',3,NULL,13,NULL,NULL)",
    "variants_study": "(1,'history-only'),(2,'study-a'),(3,'study-a'),(4,'study-b'),(6,'missing-study')",
    "study_results": "('study-a','adjuvant',11,NULL,2,NULL),('study-b','palliative',12,NULL,2,NULL)",
    "indications": "(1,1,'Condition A',7,'Drug A','FDA',false,'RELAPSED',NULL,NULL,NULL),(2,1,'Condition A',8,'Drug B','EMA',true,'LOCALLY_RECURRENT',NULL,NULL,NULL),(3,NULL,'Unmapped',9,'Drug C','FDA',true,NULL,NULL,NULL,NULL),(4,99,'Missing condition',9,'Drug C','FDA',false,'RECURRENT',NULL,NULL,NULL)",
    "indications_regimen_links": "(1,10,true),(2,20,true),(4,999,true)",
}


@pytest.fixture
def catalogue_session(request):
    postgres = os.getenv("HEMONC_CATALOGUE_POSTGRES") == "1"
    engine = (
        request.getfixturevalue("pg_engine")
        if postgres
        else create_default_hemonc_engine("sqlite://")
    )
    with engine.connect() as conn:
        conn.execution_options(
            schema_translate_map={"primary": "pg_temp" if postgres else "temp"}
        )
        transaction = conn.begin()
        for name, columns in TABLES.items():
            conn.exec_driver_sql(f"CREATE TEMPORARY TABLE {name} ({columns})")
            conn.execute(sa.text(f"INSERT INTO {name} VALUES {DATA[name]}"))
        with Session(bind=conn) as session:
            yield session
        transaction.rollback()
    if not postgres:
        engine.dispose()


def test_condition_scope_retains_regulatory_only_and_no_sig_variants(catalogue_session):
    page = list_regimens(catalogue_session, CatalogueSpec(condition_cuis=(1,)))
    assert page.total == 2
    rows = {row.regimen_cui: row for row in page.items}
    assert rows[10].matching_variant_count == 2
    assert rows[10].study_count == 1
    assert rows[10].study_linked and rows[10].regulatory_linked
    assert rows[20].matching_variant_count == 0
    assert not rows[20].study_linked and rows[20].regulatory_linked
    variants = list_variants(catalogue_session, CatalogueSpec(condition_cuis=(1,)))
    assert {(v.variant_cui, v.version, v.sig_count) for v in variants.items} == {
        (100, 0, 2),
        (101, 1, 0),
    }


def test_latest_is_selected_before_condition_matching(catalogue_session):
    assert (
        list_variants(catalogue_session, CatalogueSpec(condition_cuis=(3,))).total == 0
    )
    history = list_variants(
        catalogue_session, CatalogueSpec(condition_cuis=(3,), version_policy="all")
    )
    assert [(v.variant_cui, v.version) for v in history.items] == [(100, -1)]
    assert get_variant(catalogue_session, 100, -1).version == -1
    assert get_variant(catalogue_session, 100, 99) is None


def test_duplicate_study_name_preserves_both_conditions_without_fanout(
    catalogue_session,
):
    statement = condition_regimen_association_statement(
        CatalogueSpec(regimen_cuis=(10,), basis="study")
    )
    rows = catalogue_session.execute(statement).mappings().all()
    assert {(row["condition_cui"], row["evidence_id"]) for row in rows} == {
        (1, 1),
        (2, 2),
        (2, 3),
    }
    combined = list_regimens(catalogue_session, CatalogueSpec(condition_cuis=(1, 2, 1)))
    assert combined.items[0].matching_variant_count == 3
    assert combined.items[0].study_count == 3


@pytest.fixture
def subtype_session(catalogue_session):
    catalogue_session.execute(
        sa.text(
            "INSERT INTO conditions VALUES "
            "(5,4,'X-positive Condition B','Area B',2),"
            "(6,5,'Small cell Condition A','Area A',1)"
        )
    )
    catalogue_session.execute(
        sa.text("UPDATE studies SET biomarker_finding = 'X-positive' WHERE id = 3")
    )
    return catalogue_session


def test_subtypes_are_conditions_named_by_a_study_finding(subtype_session):
    assert biomarker_subtype_findings(subtype_session) == {4: (2, "X-positive")}


def test_condition_findings_opt_in_to_subtype_studies(subtype_session):
    exact = list_regimens(subtype_session, CatalogueSpec(condition_cuis=(4,)))
    assert exact.total == 0
    widened = CatalogueSpec(
        condition_cuis=(4,), condition_findings=((2, "X-positive"),)
    )
    page = list_regimens(subtype_session, widened)
    assert [(row.regimen_cui, row.study_count) for row in page.items] == [(10, 1)]
    assert list_variants(subtype_session, widened).total == 1
    parent = list_regimens(subtype_session, CatalogueSpec(condition_cuis=(2,)))
    assert parent.items[0].study_count == 2


def test_condition_findings_need_a_condition_scope():
    with pytest.raises(ValueError, match="condition_cuis"):
        CatalogueSpec(condition_findings=((2, "X-positive"),))


def test_split_study_name_matches_only_its_substudy(catalogue_session):
    catalogue_session.execute(
        sa.text(
            "INSERT INTO studies (id,study,condition_cui,substudy) VALUES (5,'study-c',3,'part-2'),(6,'study-c',3,'part-3')"
        )
    )
    catalogue_session.execute(
        sa.text("INSERT INTO variants_study VALUES (3,'study-c--part-2')")
    )
    spec = CatalogueSpec(condition_cuis=(3,))
    variants = list_variants(catalogue_session, spec)
    assert [(v.variant_cui, v.version) for v in variants.items] == [(101, 1)]
    rows = (
        catalogue_session.execute(
            condition_regimen_association_statement(replace(spec, basis="study"))
        )
        .mappings()
        .all()
    )
    assert {(row["variant_cui"], row["evidence_id"]) for row in rows} == {(101, 5)}


def test_component_and_context_match_same_variant(catalogue_session):
    no_match = CatalogueSpec(
        condition_cuis=(2,), component_terms=("Drug A",), study_context="palliative"
    )
    assert list_regimens(catalogue_session, no_match).total == 0
    match = CatalogueSpec(
        condition_cuis=(2,), component_terms=("Drug B",), study_context="palliative"
    )
    assert list_regimens(catalogue_session, match).items[0].matching_variant_count == 1


def test_regulatory_orphans_and_withdrawal_survive(catalogue_session):
    page = list_indications(catalogue_session)
    assert page.total == 4
    assert page.items[1].withdrawn is True
    assert page.items[0].clinical_status == "relapsed"
    assert (
        not page.items[2].condition_resolves and page.items[2].linked_regimen_count == 0
    )
    assert (
        not page.items[3].condition_resolves and page.items[3].linked_regimen_count == 0
    )
    assert (
        list_indications(catalogue_session, IndicationSpec(regulators=("fda",))).total
        == 3
    )
    assert (
        list_indications(catalogue_session, IndicationSpec(condition_cuis=())).total
        == 0
    )


def test_indication_status_matches_enum_values(catalogue_session):
    def ids(*statuses):
        spec = IndicationSpec(statuses=statuses)
        return [r.record_id for r in list_indications(catalogue_session, spec).items]

    assert ids("relapsed") == [1]
    assert ids(" Locally Recurrent ") == [2]
    assert ids("recurrent", "locally recurrent") == [2, 4]
    assert ids("", " ") == [1, 2, 3, 4]
    with pytest.raises(ValueError, match="Unknown status"):
        ids("recurr")


def test_pagination_global_orphans_empty_scope_and_literal_search(catalogue_session):
    assert list_regimens(catalogue_session).total == 5
    unlinked = list_regimens(
        catalogue_session, CatalogueSpec(regimen_cuis=(30,))
    ).items[0]
    assert unlinked.matching_variant_count == 1 and unlinked.study_count == 0
    assert list_regimens(catalogue_session, CatalogueSpec(condition_cuis=())).total == 0
    assert get_variant(catalogue_session, 400, 1).regimen_cui == 999
    names = CatalogueSpec(q="Same name")
    first = list_regimens(catalogue_session, names, Pagination(page=1, page_size=1))
    second = list_regimens(catalogue_session, names, Pagination(page=2, page_size=1))
    assert first.total == second.total == 2
    assert [first.items[0].regimen_cui, second.items[0].regimen_cui] == [40, 50]
    assert search_conditions(catalogue_session, CatalogueSpec(q="%")).total == 1
    assert (
        search_conditions(catalogue_session, CatalogueSpec(q="2"))
        .items[0]
        .condition_cui
        == 2
    )


def test_basis_filter_and_constant_query_count(catalogue_session):
    calls = []
    engine = catalogue_session.get_bind()

    def count_calls(*args):
        calls.append(1)

    sa.event.listen(engine, "before_cursor_execute", count_calls)
    try:
        page = list_regimens(
            catalogue_session, CatalogueSpec(condition_cuis=(1,), basis="regulatory")
        )
        assert page.total == 2 and len(calls) == 2
        calls.clear()
        page = list_regimens(
            catalogue_session, CatalogueSpec(condition_cuis=(1,), basis="study")
        )
        assert page.total == 1 and len(calls) == 2
    finally:
        sa.event.remove(engine, "before_cursor_execute", count_calls)


@pytest.mark.parametrize(
    "arguments", [{"page": 0}, {"page_size": 0}, {"page_size": 101}]
)
def test_invalid_pagination(arguments):
    with pytest.raises(ValueError):
        Pagination(**arguments)


def test_invalid_query_policy():
    with pytest.raises(ValueError):
        CatalogueSpec(version_policy="oldest")
    with pytest.raises(ValueError):
        CatalogueSpec(basis="drug-inferred")


def test_regulatory_queries_require_aligned_resolved_chains(catalogue_session):
    catalogue_session.execute(
        sa.text(
            "INSERT INTO indications_regimen_links VALUES (3,10,false),(3,NULL,true),(1,10,true)"
        )
    )
    rows = {row.record_id: row for row in list_indications(catalogue_session).items}
    assert (
        rows[1].linked_regimen_count == 1
    )  # Repeated occurrences count as one resolved regimen.
    assert rows[3].linked_regimen_count == 0
    filtered = list_indications(catalogue_session, IndicationSpec(regimen_cuis=(10,)))
    assert [row.record_id for row in filtered.items] == [1]
    evidence = (
        catalogue_session.execute(
            condition_regimen_association_statement(
                CatalogueSpec(regimen_cuis=(10,), basis="regulatory")
            )
        )
        .mappings()
        .all()
    )
    assert [row["evidence_id"] for row in evidence] == [1]


@pytest.fixture
def class_session(catalogue_session):
    for statement in (
        "ALTER TABLE studies ADD COLUMN condition TEXT",
        "UPDATE studies SET condition = 'Condition B' WHERE condition_cui = 2",
        "INSERT INTO studies VALUES (5,'study-c',77,NULL,14,NULL,NULL,'Class X')",
        "INSERT INTO variants_study VALUES (2,'study-c')",
        (
            "INSERT INTO indications VALUES "
            "(5,77,'Class X',9,'Drug C','FDA',false,NULL,NULL,NULL,NULL)"
        ),
        "INSERT INTO indications_regimen_links VALUES (5,20,true)",
    ):
        catalogue_session.execute(sa.text(statement))
    return catalogue_session


def _class_evidence(session, **fields):
    spec = CatalogueSpec(regimen_cuis=(10, 20), **fields)
    rows = session.execute(condition_regimen_association_statement(spec)).all()
    return {
        (row.condition_cui, row.basis, row.evidence_id) for row in rows if row[0] == 77
    }


def test_regimen_classes_are_unlisted_study_conditions(class_session):
    assert regimen_class_conditions(class_session) == {77: "Class X"}


def test_regimen_class_cuis_opt_in_to_class_evidence(class_session):
    assert _class_evidence(class_session) == set()
    assert _class_evidence(class_session, regimen_class_cuis=(77,)) == {
        (77, "study", 5),
        (77, "regulatory", 5),
    }
    scoped = CatalogueSpec(condition_cuis=(1,), regimen_class_cuis=(77,))
    assert list_regimens(class_session, scoped).total == 2
