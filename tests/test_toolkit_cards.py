"""Card contracts on a seeded schema, on SQLite, DuckDB and PostgreSQL."""

from __future__ import annotations

import dataclasses
import json
from datetime import date

import pytest
import sqlalchemy as sa

from hemonc_alchemy.model import Sigs
from hemonc_alchemy.toolkit.cards import (
    NO_STANDARDISER,
    ConceptMapping,
    ConceptRef,
    ConditionInclude,
    EvidenceInclude,
    MappingAuthority,
    RegimenInclude,
    Standardiser,
    VariantInclude,
    condition_card,
    evidence_card,
    indication_card,
    regimen_card,
    variant_card,
)


class FakeStandardiser:
    """Fixed vocabulary answers for the seeded rows."""

    def vocabulary_release(self):
        return "HemOnc 2024-12-19", date(2024, 12, 19)

    def condition_parents(self):
        return {1: (3,)}

    def condition_mappings(self, condition_cui, kb_codes, kb_map_type):
        return (
            ConceptMapping(
                MappingAuthority.KB,
                kb_codes[0],
                kb_map_type,
                ConceptRef("SNOMED", 4115276, "254637007", "Lung cancer", "S"),
            ),
            ConceptMapping(
                MappingAuthority.VOCABULARY,
                str(condition_cui),
                "Maps to",
                ConceptRef("SNOMED", 443388, "93880001", "Lung cancer primary", "S"),
            ),
        )

    def regimen_concept(self, regimen_cui):
        return ConceptRef(
            "HemOnc", 35100000 + regimen_cui, str(regimen_cui), "Regimen A", "S"
        )

    def synthetic_parents(self, regimen_cui):
        return ()

    def component_roles(self, regimen_cui):
        return {7: ("Cytotoxic chemo of",), 8: ("Targeted therapy of",)}

    def regimen_modalities(self, regimen_cui):
        return ("Chemotherapy",)

    def component_ingredients(self, component_cuis):
        return {
            7: (
                ConceptMapping(
                    MappingAuthority.VOCABULARY,
                    "7",
                    "Maps to",
                    ConceptRef("RxNorm", 1301025, "4492", "fluorouracil", "S"),
                ),
            )
        }


STANDARDISER = FakeStandardiser()


def _all_cards(session, standardiser=None):
    return {
        "condition": condition_card(
            session, 1, include=ConditionInclude, standardiser=standardiser
        ),
        "regimen": regimen_card(
            session, 10, include=RegimenInclude, standardiser=standardiser
        ),
        "variant": variant_card(
            session, 100, include=VariantInclude, standardiser=standardiser
        ),
        "historical": variant_card(
            session,
            100,
            version=-1,
            include=VariantInclude,
            standardiser=standardiser,
        ),
        "evidence": evidence_card(
            session, 10, 1, include=EvidenceInclude, standardiser=standardiser
        ),
        "indication": indication_card(session, 1, standardiser=standardiser),
    }


def test_fake_satisfies_the_protocol():
    assert isinstance(STANDARDISER, Standardiser)


@pytest.mark.parametrize("standardiser", [None, STANDARDISER])
def test_every_card_serialises_with_every_include(cards_session, standardiser):
    for name, card in _all_cards(cards_session, standardiser).items():
        assert card is not None, name
        payload = json.dumps(dataclasses.asdict(card), default=str)
        assert len(payload) < 6000, name
        assert card.release.kb_latest_date_added is not None
        assert card.release.package_version
        assert isinstance(card.sources, dict)


def test_unknown_keys_return_none(cards_session):
    assert condition_card(cards_session, 404) is None
    assert regimen_card(cards_session, 404) is None
    assert variant_card(cards_session, 404) is None
    assert variant_card(cards_session, 100, version=7) is None
    assert evidence_card(cards_session, 10, 404) is None
    assert evidence_card(cards_session, 404, 1) is None
    assert indication_card(cards_session, 404) is None


def test_unknown_include_is_rejected(cards_session):
    with pytest.raises(ValueError, match="include"):
        regimen_card(cards_session, 10, include=["everything"])  # type: ignore[list-item]


def test_without_standardiser_vocabulary_sections_are_absent(cards_session):
    condition = condition_card(cards_session, 1, include=[ConditionInclude.MAPPINGS])
    assert condition.parents is None and condition.families is None
    assert {m.authority for m in condition.mappings} == {MappingAuthority.KB}
    assert all(m.target is None for m in condition.mappings)
    assert any(NO_STANDARDISER in caveat for caveat in condition.caveats)
    regimen = regimen_card(cards_session, 10, include=[RegimenInclude.OMOP])
    assert regimen.omop is None and regimen.synthetic is None
    assert regimen.modalities is None and regimen.stored_modalities is None
    assert all(c.modalities is None for c in regimen.components)
    assert any(NO_STANDARDISER in caveat for caveat in regimen.caveats)
    assert regimen.release.vocabulary_version is None


def test_with_standardiser_both_authorities_are_labelled(cards_session):
    card = condition_card(
        cards_session, 1, include=[ConditionInclude.MAPPINGS], standardiser=STANDARDISER
    )
    assert [m.authority for m in card.mappings] == [
        MappingAuthority.KB,
        MappingAuthority.VOCABULARY,
    ]
    target = card.mappings[0].target
    assert (target.concept_id, target.concept_code) == (4115276, "254637007")
    assert [p.cui for p in card.parents] == [3]
    assert card.release.vocabulary_date == date(2024, 12, 19)


def test_condition_card_subtypes_and_contexts(cards_session):
    card = condition_card(cards_session, 1)
    assert {s.biomarker_finding for s in card.biomarker_subtypes} == {
        "ALK-positive",
        "ROS1-positive",
    }
    contexts = {c.context: c.regimen_count for c in card.contexts}
    assert contexts["Non-curative first-line"] == 2
    assert card.kb_map_snomed == ("254637007",) and card.kb_map_type_snomed == "exact"
    assert card.mappings is None


def test_regimen_card_keeps_stored_and_computed_apart(cards_session):
    card = regimen_card(
        cards_session,
        10,
        include=[RegimenInclude.VARIANTS, RegimenInclude.OMOP],
        standardiser=STANDARDISER,
    )
    assert (card.variant_count, card.stored_variant_count) == (2, 99)
    assert any("stored variant count" in c for c in card.caveats)
    components = {c.component_cui: c for c in card.components}
    assert components[7].kb_roles == ("primary systemic",)
    assert components[8].routes == ("oral",)
    assert components[7].modalities == ("Chemotherapy",)
    assert card.modalities == ("Chemotherapy", "Targeted therapy")
    assert card.stored_modalities == ("Chemotherapy",)
    assert (card.sact_modality_count, card.stored_sact_modality_count) == (2, 2)
    assert card.synthetic is False
    assert {(v.variant_cui, v.version) for v in card.variants} == {(100, 1), (101, 1)}
    assert dict(card.omop.component_ingredients)[7][0].target.concept_code == "4492"


def test_variant_card_never_selects_a_historical_row_first_inserted(cards_session):
    card = variant_card(cards_session, 100)
    assert (card.version, card.variant, card.is_current) == (1, "Current", True)
    counters = {c.name: c for c in card.counters}
    assert (counters["sigs"].computed, counters["sigs"].stored) == (2, 7)
    assert counters["components"].computed == counters["components"].stored == 2
    assert counters["all_sigs_have_dose"].computed is True


def test_sigs_resolve_to_the_current_variant_version(cards_session):
    sig = cards_session.scalars(sa.select(Sigs).where(Sigs.id == 1)).one()
    assert sig.variant_object.version == 1
    historical = variant_card(cards_session, 100, version=-1)
    assert historical.is_current is False
    assert all(c.computed is None for c in historical.counters)
    assert [d.sig_id for d in historical.dosing] == [1, 2]
    assert any("not the current version" in c for c in historical.caveats)


def test_variant_card_resolves_qualified_study_tokens(cards_session):
    card = variant_card(cards_session, 100, include=[VariantInclude.THRESHOLDS])
    rows = {s.study_row_id for s in card.source_studies}
    assert rows == {1, 3, 4, 5}
    assert card.unresolved_study_tokens == ("Missing study",)
    assert card.thresholds[0].text == "ANC >= 1500"
    assert card.cycle.cycle_descriptions == ("3-week cycle for four cycles",)


def test_evidence_card_join_regressions(cards_session):
    card = evidence_card(cards_session, 10, 1, include=[EvidenceInclude.RESULTS])
    attached = {r.result_id: r.study_row_ids for r in card.results}
    # Qualified study name: phase 2 attaches, phase 3 does not.
    assert attached[1] == (1,) and 2 not in attached
    # NULL CUI matches by name; a known but different CUI never falls back.
    assert attached[3] == (3,) and 4 not in attached
    # Two biomarker cohorts of one study stay apart.
    assert attached[5] == (4,) and attached[6] == (5,)
    assert card.pmids == (111, 222, 333)
    estimate = next(r for r in card.results if r.result_id == 1)
    assert (estimate.estimate.stored, estimate.estimate.parsed) == ("0.65", 0.65)
    assert (estimate.p_value.stored, estimate.p_value.parsed) == ("<0.001", None)


def test_evidence_card_without_results_is_summary_only(cards_session):
    card = evidence_card(cards_session, 10, 1)
    assert card.results is None
    alk = next(s for s in card.studies if s.study_row_id == 4)
    assert (alk.contexts, alk.pmids) == (("ALK cohort",), (333,))


def test_indication_card_groups_rows_and_keeps_markers_raw(cards_session):
    card = indication_card(cards_session, 2)
    assert (card.group_id, card.member_ids) == (1, (1, 2))
    assert card.cited_studies == ("BRIGHT AML 1003", "ALTAIR")
    assert [s.group_id for s in card.other_indications_in_action] == [3]
    assert card.date_raw == "2020-01-01" and card.withdrawn is False
    assert any(c.kind == "PriorTherapyCriterion" for c in card.criteria)


def test_only_true_counts_as_withdrawn(cards_session):
    explicit = indication_card(cards_session, 4)
    assert (explicit.withdrawn_raw, explicit.withdrawn) == ("TRUE", True)
    dated = indication_card(cards_session, 5)
    assert (dated.withdrawn_raw, dated.withdrawn) == ("2012-08-08", False)
    assert any("holds a date" in c for c in dated.caveats)
