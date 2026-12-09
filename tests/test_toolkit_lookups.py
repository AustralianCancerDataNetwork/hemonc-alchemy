"""Core lookups behind the cards: evidence, thresholds, search, recomputation, grouping."""

from __future__ import annotations

from datetime import date
from types import MappingProxyType, SimpleNamespace

import pytest

from hemonc_alchemy.integrations.omop import OmopStandardiser, parse_vocabulary_date
from hemonc_alchemy.toolkit.cards import Standardiser
from hemonc_alchemy.toolkit.core import (
    modalities_from_roles,
    regimen_evidence,
    regimen_summaries,
    sact_modality_count,
    search_entities,
    stored_variant_counters,
    variant_counters,
    variant_thresholds,
)
from hemonc_alchemy.toolkit.core.indications import (
    IndicationSource,
    group_indication_sources,
)
from hemonc_alchemy.toolkit.core.recompute import (
    FULLY_SPECIFIED_FLAGS,
    counters_from_sigs,
    fully_specified_from_flags,
)
from hemonc_alchemy.toolkit.core.search import match_tier


def test_regimen_evidence_scopes_by_condition(cards_session):
    everything = regimen_evidence(cards_session, 10)
    assert {s.study_row_id for s in everything.studies} == {1, 3, 4, 5, 6}
    lung = regimen_evidence(cards_session, 10, condition_cui=1)
    assert {s.study_row_id for s in lung.studies} == {1, 3, 4, 5}
    assert {r.ref_id for r in lung.refs} == {1, 2, 3}
    assert next(s for s in lung.studies if s.study_row_id == 1).variant_cuis == (100,)
    assert regimen_evidence(cards_session, 20).studies == ()


def test_variant_thresholds_are_plain_and_version_checked(cards_session):
    (threshold,) = variant_thresholds(cards_session, 100)
    assert (threshold.type, threshold.text) == ("lab", "ANC >= 1500")
    assert threshold.studies == ("BRIGHT AML 1003--phase 2",)
    assert variant_thresholds(cards_session, 100, version=-1) == (threshold,)
    assert variant_thresholds(cards_session, 100, version=5) == ()
    assert variant_thresholds(cards_session, 101) == ()


def test_search_ranks_exact_then_normalised_then_prefix(cards_session):
    hits = search_entities(cards_session, "Lung cancer")
    assert (hits[0].kind, hits[0].id, hits[0].tier) == ("condition", 1, "exact")
    assert search_entities(cards_session, "  lung   CANCER ")[0].tier == "normalised"
    prefix = search_entities(cards_session, "regimen")
    assert {(h.kind, h.id, h.tier) for h in prefix} == {
        ("regimen", 10, "prefix"),
        ("regimen", 20, "prefix"),
    }


def test_search_collapses_components_and_studies(cards_session):
    hits = search_entities(cards_session, "drug a", kinds=("component",))
    assert [(h.id, h.label) for h in hits] == [(7, "Drug A")]
    assert hits[0].tier == "normalised"
    studies = search_entities(
        cards_session, "BRIGHT AML 1003--phase 2", kinds=("study",)
    )
    assert [(h.id, h.tier) for h in studies] == [(501, "exact")]
    altair = search_entities(cards_session, "altair", kinds=("study",))
    assert [(h.id, h.label) for h in altair] == [("ALTAIR", "ALTAIR")]
    contexts = search_entities(cards_session, "ALK cohort", kinds=("context",))
    assert [(h.id, h.tier) for h in contexts] == [("ALK cohort", "exact")]


def test_search_validates_arguments(cards_session):
    with pytest.raises(ValueError, match="kind"):
        search_entities(cards_session, "x", kinds=("drug",))
    with pytest.raises(ValueError, match="limit"):
        search_entities(cards_session, "x", limit=0)
    assert search_entities(cards_session, "   ") == ()
    assert len(search_entities(cards_session, "regimen", limit=1)) == 1


def test_match_tier():
    assert match_tier("A b", "A b") == "exact"
    assert match_tier("a  B", "A b") == "normalised"
    assert match_tier("a", "A b") == "prefix"
    assert match_tier("b", "A b") is None


def test_variant_counters_recompute_from_sigs(cards_session):
    counters = variant_counters(cards_session, [100, 999])
    assert (counters[100].sigs, counters[100].components, counters[100].routes) == (
        2,
        2,
        2,
    )
    assert counters[100].all_sigs_have_dose is True
    assert counters[999].sigs == 0
    stored = stored_variant_counters(cards_session, 100)
    assert (stored.version, stored.sigs) == (1, 7)
    assert stored_variant_counters(cards_session, 100, version=3) is None


def test_counter_formulas_treat_ns_as_present_and_blank_as_missing():
    sig = {
        "component_cui": 1,
        "portion": "-",
        "route": "ns",
        "cyclesigs": "One course",
        "doseunit": "mg",
    }
    rows = [
        SimpleNamespace(**sig, doseminnum="NS"),
        SimpleNamespace(**{**sig, "component_cui": 2}, doseminnum=" "),
    ]
    counters = counters_from_sigs(5, rows)
    assert (counters.components, counters.portions, counters.cyclesigs) == (2, 1, 1)
    assert counters.all_sigs_have_dose is False
    assert counters.all_sigs_have_route is True


def test_fully_specified_is_the_and_of_nine_flags():
    flags = [True] * len(FULLY_SPECIFIED_FLAGS)
    assert fully_specified_from_flags(flags) is True
    assert fully_specified_from_flags([*flags[:-1], False]) is False
    assert fully_specified_from_flags([*flags[:-1], None]) is None


def test_regimen_summaries_count_distinct_variants(cards_session):
    summary = regimen_summaries(cards_session, [10, 20, 404])
    assert (summary[10].variant_count, summary[10].stored_variant_count) == (2, 99)
    assert summary[10].stored_variant_count_date == date(2026, 5, 22)
    assert summary[20].variant_count == 0
    assert 404 not in summary


def test_modalities_from_roles():
    modalities = modalities_from_roles(
        ["Cytotoxic chemo of", "Steroid tx of", "Unknown of"]
    )
    assert modalities == {"Chemotherapy", "Glucocorticoid therapy"}
    assert sact_modality_count(modalities) == 1


def _source(indication_id, *, study, prior="0", regulator="FDA", string="Text"):
    raw = {
        "id": str(indication_id),
        "regulator": regulator,
        "component_cui": "7",
        "component": "Drug A",
        "date": "2020-01-01",
        "string": string,
        "prior_therapy": prior,
        "study": study,
        "date_added": f"2020-01-0{indication_id}",
    }
    return IndicationSource(
        indication_id,
        1,
        "Lung cancer",
        7,
        "Drug A",
        regulator,
        "FALSE",
        (),
        (),
        MappingProxyType(raw),
    )


def test_grouping_merges_rows_that_differ_only_by_study():
    grouping = group_indication_sources(
        [
            _source(3, study="C", prior="Platinum"),
            _source(1, study="A"),
            _source(2, study="B"),
            _source(4, study="A", regulator="EMA"),
        ]
    )
    groups = {g.group_id: g for g in grouping.indications}
    assert groups[1].member_ids == (1, 2) and groups[1].studies == ("A", "B")
    assert groups[3].action_id == 1
    actions = {a.action_id: a for a in grouping.actions}
    assert actions[1].group_ids == (1, 3) and actions[4].group_ids == (4,)
    assert grouping.group_of(2) is groups[1]


def test_omop_standardiser_satisfies_protocol():
    assert isinstance(OmopStandardiser(None), Standardiser)
    assert parse_vocabulary_date("HemOnc 2024-12-19") == date(2024, 12, 19)
    assert parse_vocabulary_date("RxNorm 20260601") is None
    assert parse_vocabulary_date(None) is None


def test_omop_standardiser_returns_labelled_plain_values():
    from test_omop_integration import _sqlite_omop_session

    from hemonc_alchemy.integrations.omop import load_omop_binding

    if load_omop_binding() is None:
        pytest.skip("the optional omop extra is not installed")
    engine, session = _sqlite_omop_session()
    try:
        standardiser = OmopStandardiser(session)
        assert standardiser.vocabulary_release() == ("test-hemonc", None)
        mappings = standardiser.condition_mappings(614, (), None)
        assert [(m.authority, m.target.concept_id) for m in mappings] == [
            ("omop_vocabulary_maps_to", 2)
        ]
        ingredient = standardiser.component_ingredients([105])[105][0].target
        assert (ingredient.concept_id, ingredient.concept_code) == (4, "2555")
        assert standardiser.component_roles(1) == {}
    finally:
        session.close()
        engine.dispose()
