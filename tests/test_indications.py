"""Unit coverage for the lossless indication biomarker normaliser."""

import shutil
import subprocess
import tarfile
import zipfile
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import Session

from hemonc_alchemy.config import create_default_hemonc_engine
from hemonc_alchemy.model import (
    Indications,
    indications_BiomarkerSlots,
    indications_Clinical_phenotypeMap,
    indications_ContextMap,
    indications_Prior_therapy_negationMap,
    indications_Prior_therapy_settingMap,
    indications_RegimenLinks,
    indications_Response_contingencyMap,
    indications_Risk_stratificationMap,
)
from hemonc_alchemy.toolkit.core.indications import resolve_indications
from hemonc_alchemy.toolkit.core.indications.loader import (
    BiomarkerSource,
    IndicationSource,
    _age,
)
from hemonc_alchemy.toolkit.core.indications.model import (
    AgeCriterion,
    BiomarkerCriterion,
    ContextCriterion,
    Kind,
    Origin,
    Presence,
    PriorTherapy,
    PriorTherapyCriterion,
    RawCriterion,
    ScopeCriterion,
    ScopeToken,
    Setting,
    SexCriterion,
)
from hemonc_alchemy.toolkit.core.indications.normalisers.age import AgeNormaliser
from hemonc_alchemy.toolkit.core.indications.normalisers.biomarker import (
    BiomarkerNormaliser,
)
from hemonc_alchemy.toolkit.core.indications.normalisers.context import (
    ContextNormaliser,
)
from hemonc_alchemy.toolkit.core.indications.normalisers.lint import lint_indications
from hemonc_alchemy.toolkit.core.indications.normalisers.passthrough import (
    PassthroughNormaliser,
)
from hemonc_alchemy.toolkit.core.indications.normalisers.prior_therapy import (
    PriorTherapyNormaliser,
)
from hemonc_alchemy.toolkit.core.indications.normalisers.scope import ScopeNormaliser
from hemonc_alchemy.toolkit.core.indications.normalisers.sex import SexNormaliser


def source(*slots: BiomarkerSource, indication_id: int = 1) -> IndicationSource:
    return IndicationSource(
        indication_id, 1, "Condition", 2, "Drug", "FDA", "FALSE", tuple(slots), (), {}
    )


def test_names_and_findings_in_a_slot_are_paired_alternatives():
    normaliser = BiomarkerNormaliser()
    resolved = normaliser.normalise(
        source(BiomarkerSource(1, ("MMR", "MSI"), ("deficient", "high")))
    )

    assert len(resolved) == 2
    assert all(isinstance(item, BiomarkerCriterion) for item in resolved)
    assert [item.biomarker for item in resolved] == ["MMR", "MSI"]
    assert resolved[0].group == resolved[1].group == "1:1"
    assert [[finding.raw for finding in item.findings] for item in resolved] == [
        ["deficient"],
        ["high"],
    ]
    assert [finding.detail for finding in resolved[0].findings] == ["deficient"]


def test_duplicate_names_keep_their_distinct_findings():
    criteria = BiomarkerNormaliser().normalise(
        source(BiomarkerSource(1, ("ER", "ER"), ("positive", "unknown")))
    )
    assert [item.biomarker for item in criteria] == ["ER", "ER"]
    assert [item.findings[0].presence for item in criteria] == [
        Presence.PRESENT,
        Presence.UNKNOWN,
    ]
    assert [item.findings[0].raw for item in criteria] == ["positive", "unknown"]


def test_finding_forms_keep_the_raw_text_and_fields():
    normaliser = BiomarkerNormaliser()
    expectations = {
        "p.L858R": (Kind.VARIANT, "p.L858R"),
        "p.V600": (Kind.VARIANT, "p.V600"),
        "exon 19 deletion": (Kind.EXON_ALTERATION, "exon 19 deletion"),
        "TPS at least 50%": (Kind.EXPRESSION, "TPS"),
        ">= 10 mutations/Mb": (Kind.EXPRESSION, None),
        "at least 400 ng/mL": (Kind.EXPRESSION, None),
    }
    for raw, (kind, detail) in expectations.items():
        finding = normaliser.parse_finding(raw)
        assert finding.raw == raw and finding.parsed
        assert (finding.kind, finding.detail) == (kind, detail)
    assert normaliser.parse_finding("TPS at least 50%").comparator == ">="
    assert normaliser.parse_finding(">= 10 mutations/Mb").unit == "mut/Mb"
    assert normaliser.parse_finding("at least 400 ng/mL").unit == "ng/mL"


def test_presence_distinguishes_unknown_from_unstated_expression():
    normaliser = BiomarkerNormaliser()
    level_and_threshold_findings = [
        normaliser.parse_finding(raw)
        for raw in (
            "high",
            "low",
            "not high",
            "high (IHC 3+)",
            "TPS at least 1%",
            "CPS at least 1%",
            ">= 10 mutations/Mb",
            "at least 400 ng/mL",
        )
    ]
    assert all(
        finding.presence is not Presence.UNKNOWN
        for finding in level_and_threshold_findings
    )
    assert all(
        finding.presence is Presence.NOT_STATED
        for finding in level_and_threshold_findings
    )
    assert all(
        (finding.comparator is None and finding.value is None)
        or finding.presence is not Presence.UNKNOWN
        for finding in level_and_threshold_findings
    )

    deficient = normaliser.parse_finding("deficient")
    proficient = normaliser.parse_finding("proficient")
    assert deficient.presence is Presence.PRESENT and deficient.detail == "deficient"
    assert proficient.presence is Presence.ABSENT and proficient.detail == "proficient"
    assert normaliser.parse_finding("unknown").presence is Presence.UNKNOWN


def test_importing_resolver_does_not_read_package_resources(monkeypatch):
    import importlib

    def fail_if_loaded(*_args, **_kwargs):
        raise AssertionError("Package resource read during resolver import")

    monkeypatch.setattr(importlib.resources, "files", fail_if_loaded)
    resolver_module = importlib.import_module(
        "hemonc_alchemy.toolkit.core.indications.resolver"
    )
    importlib.reload(resolver_module)


def test_finding_parser_is_total_and_keeps_opaque_values():
    normaliser = BiomarkerNormaliser()
    opaque = normaliser.parse_finding("ITD")
    assert not opaque.parsed and opaque.raw == "ITD"
    assert opaque.presence is Presence.UNKNOWN
    assert normaliser.parse_finding(None).raw == "None"


def test_scope_values_split_pipes_and_retain_unmapped_terms():
    normaliser = ScopeNormaliser()
    result = normaliser.normalise(
        source(
            indication_id=17,
        )
    )
    assert result == ()

    row = source()
    row = replace(row, stage="Locally advanced|Metastatic", status="chronic phase")
    stage, status = normaliser.normalise(row)
    assert isinstance(stage, ScopeCriterion)
    assert [term.tokens for term in stage.terms] == [
        (ScopeToken.LOCALLY_ADVANCED,),
        (ScopeToken.METASTATIC,),
    ]
    assert all(term.parsed for term in stage.terms)
    assert status.terms[0].tokens == (ScopeToken.CHRONIC_PHASE,)
    assert normaliser.normalise(replace(row, stage="Stage III"))[0].terms[0].tokens == (
        ScopeToken.STAGE_III,
    )
    unmapped = replace(row, stage="New token|Metastatic")
    assert [term.parsed for term in normaliser.normalise(unmapped)[0].terms] == [
        False,
        True,
    ]
    assert normaliser.lint((unmapped,)).unmapped_stage == {"New token": 1}
    qualified = normaliser.normalise(
        replace(row, stage="Advanced (FIGO stages III B, III C and IV)")
    )[0].terms[0]
    assert qualified.tokens == (ScopeToken.ADVANCED,)
    assert qualified.qualifier == "FIGO stages III B, III C and IV"
    composite = normaliser.normalise(
        replace(row, stage=None, status=None, stage_or_status="Unresectable advanced")
    )[0].terms[0]
    assert composite.tokens == (ScopeToken.UNRESECTABLE, ScopeToken.ADVANCED)
    assert composite.parsed
    assert (
        normaliser.normalise(
            replace(row, stage="not applicable", status=None, stage_or_status=None)
        )
        == ()
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ({"age_lb": "18", "age_ub": "NUB"}, "18+"),
        ({"age_lb": "1", "age_ub": "NUBp"}, "1 to NUBp"),
        ({"age_lb": "12", "age_ub": "21"}, "12 to 21"),
        ({"age": "adult", "age_lb": None, "age_ub": None}, "adult"),
        ({"age": None, "age_lb": None, "age_ub": None}, None),
    ],
)
def test_age_bounds_rebuild_the_age_grammar(raw, expected):
    assert _age(raw) == expected


def test_age_grammar_is_lossless_and_reports_unparsed_values():
    normaliser = AgeNormaliser()
    for raw, expected in (
        ("1 to NUBp", ("pediatric", 1, None, True)),
        ("18+", (None, 18, None, True)),
        ("18-", (None, None, 18, True)),
        ("adult", ("adult", None, None, True)),
        ("adolescent", ("adolescent", None, None, True)),
    ):
        item = normaliser.normalise(replace(source(), age=raw))[0]
        assert isinstance(item, AgeCriterion)
        assert (item.group, item.min_age, item.max_age, item.parsed) == expected
        assert item.raw == raw
    bad = replace(source(), age="about 18")
    assert normaliser.normalise(bad)[0].parsed is False
    assert normaliser.lint((bad,)) == {"about 18": 1}
    month = normaliser.normalise(replace(source(), age="1+", age_unit="month"))[0]
    assert month.min_age == 1 and month.unit == "month"


def test_prior_therapy_is_minimal_and_passthrough_stays_raw():
    normaliser = PriorTherapyNormaliser()
    for raw, expected in (
        ("", PriorTherapy.NONE_REQUIRED),
        ("Not applicable", PriorTherapy.NONE_REQUIRED),
        ("0", PriorTherapy.UNTREATED),
        ("platinum-based regimen|radiation", PriorTherapy.REQUIRES_PRIOR),
    ):
        item = normaliser.normalise(replace(source(), prior_therapy=raw))[0]
        assert isinstance(item, PriorTherapyCriterion)
        assert item.requirement is expected and item.raw == raw
    row = replace(
        source(), raw={"ineligibility": "renal impairment", "with_field": None}
    )
    criteria = PassthroughNormaliser().normalise(row)
    assert next(item for item in criteria if item.dimension == "ineligibility").raw == (
        "renal impairment"
    )
    assert normaliser.normalise(source()) == ()


def test_name_vocabulary_is_case_insensitive_and_uses_her2_canonical_name():
    normaliser = BiomarkerNormaliser()
    assert normaliser.canonical_name("erbb2") == "HER2"
    assert normaliser.canonical_name("hEr2") == "hEr2"
    assert normaliser.canonical_name("unknown marker") == "unknown marker"
    assert normaliser.canonical_name("c-Met") == "c-Met"
    assert normaliser.canonical_name("Folate receptor alpha") == "FOLR1"
    report = normaliser.lint(
        (
            source(BiomarkerSource(1, ("Bcr-Abl",), ())),
            source(BiomarkerSource(1, ("BCR-ABL",), ()), indication_id=2),
        )
    )
    assert report.case_variants == {"bcr-abl": ("BCR-ABL", "Bcr-Abl")}


def test_context_and_sex_normalisers_keep_raw_alternatives():
    row = replace(source(), context=("1L", "Adjuvant", "not applicable"), sex="female")
    (context,) = ContextNormaliser().normalise(row)
    (sex,) = SexNormaliser().normalise(row)
    assert isinstance(context, ContextCriterion)
    assert [term.setting for term in context.terms] == [
        Setting.FIRST_LINE,
        Setting.ADJUVANT,
    ]
    assert context.raw == "1L|Adjuvant|not applicable"
    assert isinstance(sex, SexCriterion) and sex.sex.value == "female"
    assert (
        ContextNormaliser().normalise(replace(row, context=("not applicable",))) == ()
    )
    assert isinstance(
        SexNormaliser().normalise(replace(row, sex="unexpected"))[0], RawCriterion
    )


def test_indication_lint_reports_unparsed_values_without_invariant_failures():
    row = replace(
        source(BiomarkerSource(1, ("BCR-ABL",), ("ITD",))),
        stage="unmapped stage",
        context=("unmapped setting",),
    )
    report = lint_indications((row,))
    diagnostics = dict(report.diagnostics)
    assert diagnostics["Unparsed findings"] == {"ITD": 1}
    assert diagnostics["Unparsed stage values"] == {"unmapped stage": 1}
    assert report.has_unparsed and report.invariant_failures == ()


def test_origin_qualifier_and_composite_expression_forms():
    normaliser = BiomarkerNormaliser()
    germline = normaliser.parse_finding("germline mutation")
    fusion = normaliser.parse_finding(
        "fusion without a known acquired resistance mutation"
    )
    expression = normaliser.parse_finding(
        "low (IHC 1+ or IHC 2+/ISH-) or ultralow (IHC 0 with membrane staining)"
    )
    assert germline.origin is Origin.GERMLINE
    assert (
        fusion.kind is Kind.FUSION
        and fusion.qualifier == "without a known acquired resistance mutation"
    )
    assert expression.parsed and expression.detail == "low"


def test_sqlite_loader_reads_four_slots_and_regimen_links_in_fixed_queries():
    engine = create_default_hemonc_engine("sqlite://")
    tables = (
        Indications.__table__,
        indications_BiomarkerSlots.__table__,
        indications_RegimenLinks.__table__,
        indications_ContextMap.__table__,
        indications_Clinical_phenotypeMap.__table__,
        indications_Prior_therapy_negationMap.__table__,
        indications_Prior_therapy_settingMap.__table__,
        indications_Response_contingencyMap.__table__,
        indications_Risk_stratificationMap.__table__,
    )
    for table in tables:
        table.create(engine)
    with engine.begin() as connection:
        connection.execute(
            Indications.__table__.insert().values(
                id=1,
                accelerated=False,
                component="Drug",
                component_cui=1,
                condition="Condition",
                date_added=datetime(2026, 1, 1, tzinfo=UTC),
                study_yn=False,
                first_in_class=False,
                regulator="FDA",
                withdrawn=False,
                withdrawn_reference_date=datetime(2025, 1, 1, tzinfo=UTC),
                biomarker="ER",
                biomarker_finding="negative",
                age_lb=18,
                age_ub="NUB",
                age_unit="YEAR",
            )
        )
        connection.execute(
            indications_BiomarkerSlots.__table__.insert(),
            [
                {
                    "parent_id": 1,
                    "slot": slot,
                    "position": 1,
                    "aligned": True,
                    "biomarker": name,
                    "biomarker_finding": finding,
                }
                for slot, name, finding in (
                    (2, "PR", "negative"),
                    (3, "HER2", "negative"),
                    (4, "ROS1", "positive"),
                )
            ],
        )
        connection.execute(
            indications_RegimenLinks.__table__.insert(),
            {
                "parent_id": 1,
                "position": 1,
                "aligned": True,
                "regimen_cui": 77,
                "regimen_cui_raw": "77",
            },
        )
        connection.execute(
            indications_ContextMap.__table__.insert().values(
                parent_id=1, position=1, context="1L"
            )
        )
        connection.execute(
            indications_Clinical_phenotypeMap.__table__.insert().values(
                parent_id=1, position=1, clinical_phenotype="adults"
            )
        )
        for table, column, value in (
            (indications_Prior_therapy_settingMap, "prior_therapy_setting", "adjuvant"),
            (indications_Prior_therapy_negationMap, "prior_therapy_negation", "FALSE"),
            (
                indications_Response_contingencyMap,
                "response_contingency",
                "progression",
            ),
            (indications_Risk_stratificationMap, "risk_stratification", "high risk"),
        ):
            connection.execute(
                table.__table__.insert().values(
                    parent_id=1, position=1, **{column: value}
                )
            )

    calls = []

    def count_query(*_):
        calls.append(None)

    sa.event.listen(engine, "before_cursor_execute", count_query)
    try:
        with Session(engine) as session:
            (indication,) = resolve_indications(session)
    finally:
        sa.event.remove(engine, "before_cursor_execute", count_query)
        engine.dispose()

    assert len(calls) == 9
    assert indication.regimen_cuis == (77,)
    assert not indication.withdrawn
    assert indication.raw["withdrawn_reference_date"].startswith("2025-01-01")
    (age,) = [item for item in indication.criteria if isinstance(item, AgeCriterion)]
    assert (age.raw, age.min_age, age.max_age, age.parsed) == ("18+", 18, None, True)
    biomarkers = [
        item for item in indication.criteria if isinstance(item, BiomarkerCriterion)
    ]
    assert [(item.slot, item.biomarker) for item in biomarkers] == [
        (1, "ER"),
        (2, "PR"),
        (3, "HER2"),
        (4, "ROS1"),
    ]
    (context,) = [
        item for item in indication.criteria if isinstance(item, ContextCriterion)
    ]
    assert context.terms[0].setting is Setting.FIRST_LINE
    raw_criteria = {
        criterion.dimension: criterion.raw
        for criterion in indication.criteria
        if isinstance(criterion, RawCriterion)
    }
    assert raw_criteria == {
        "clinical_phenotype": "adults",
        "prior_therapy_setting": "adjuvant",
        "response_contingency": "progression",
        "risk_stratification": "high risk",
    }


def test_distributions_contain_source_indications_without_proposal_data(tmp_path):
    uv = shutil.which("uv")
    if uv is None:
        import pytest

        pytest.skip("uv is unavailable; wheel packaging check requires uv build")
    repository = Path(__file__).resolve().parents[1]
    subprocess.run(
        [uv, "build", "--out-dir", str(tmp_path)],
        check=True,
        cwd=repository,
        capture_output=True,
        text=True,
    )
    wheel = next(tmp_path.glob("*.whl"))
    source_package = repository / "hemonc_alchemy/toolkit/core/indications"
    files = [
        path.relative_to(repository).as_posix()
        for path in source_package.rglob("*.py")
        if "__pycache__" not in path.parts
    ]
    with zipfile.ZipFile(wheel) as archive:
        wheel_members = set(archive.namelist())
    sdist = next(tmp_path.glob("*.tar.gz"))
    with tarfile.open(sdist, "r:gz") as archive:
        sdist_members = {
            name.split("/", 1)[1] for name in archive.getnames() if "/" in name
        }

    required_source = {
        "hemonc_alchemy/toolkit/core/indications/loader.py",
        "hemonc_alchemy/toolkit/core/indications/resolver.py",
        "hemonc_alchemy/toolkit/core/catalogue/indications.py",
        "hemonc_alchemy/toolkit/core/indications/normalisers/biomarker.py",
    }
    forbidden = {
        "hemonc_alchemy/toolkit/core/condition_patches.csv",
        "hemonc_alchemy/toolkit/core/condition_overrides.csv",
        "hemonc_alchemy/toolkit/analytics/treatment/indication_fit.py",
        "hemonc_alchemy/compiler/condition_target_generation.py",
    }
    for members in (wheel_members, sdist_members):
        assert required_source <= members
        assert set(files) <= members
        assert not any("/indication_vocabulary/" in name for name in members)
        assert not any(
            name.startswith("scripts/indication_vocabulary/") for name in members
        )
        assert members.isdisjoint(forbidden)


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("TRUE", True),
        (" true ", True),
        ("2001-07-06", False),
        ("FALSE", False),
        (" false ", False),
        ("", False),
        ("  ", False),
        ("Unclassified marker", False),
    ],
)
def test_withdrawal_flag_counts_only_explicit_true(raw, expected):
    from hemonc_alchemy.toolkit.core.indications.resolver import is_withdrawn

    assert is_withdrawn(raw) is expected


def test_alemtuzumab_date_marker_is_not_withdrawn_but_stays_in_raw(monkeypatch):
    from hemonc_alchemy.toolkit.core.indications import resolver

    original_raw = {
        "withdrawn": "TRUE",
        "date": "2001-07-06",
        "string": "Initial authorisation for CLL.",
    }
    notice_raw = {
        "withdrawn": "2001-07-06",
        "date": "2012-08-08",
        "string": "Authorisation withdrawn at the manufacturer's request.",
    }
    original = replace(
        source(),
        indication_id=1,
        component="Alemtuzumab",
        regulator="EMA",
        condition="Chronic lymphocytic leukemia",
        withdrawn_raw="TRUE",
        raw=original_raw,
    )
    notice = replace(
        original, indication_id=2, withdrawn_raw="2001-07-06", raw=notice_raw
    )
    monkeypatch.setattr(
        resolver, "load_indication_sources", lambda session, spec: (original, notice)
    )

    resolved = resolver.resolve_indications(None, normalisers=())
    assert [item.withdrawn for item in resolved] == [True, False]
    assert resolved[0].raw == original_raw
    assert resolved[1].raw["withdrawn"] == "2001-07-06"
