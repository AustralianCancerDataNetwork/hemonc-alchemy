"""VariantCard: one variant version's dosing, cycle facts, unresolved items and studies.

Sigs are shared by every version of a variant, so dosing describes the sigs in
force; recomputed counters are given only for the current version.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import fields

from sqlalchemy import select

from ...model import Studies, Variants, variants_StudyMap
from ...model.relationships import join_mapped_studies
from ..analytics.treatment.dosing import DosingInstruction, dosing_instructions
from ..analytics.treatment.scheduling.diagnostics import diagnose_variant
from ..analytics.treatment.scheduling.views import build_schedule_view
from ..core._values import text
from ..core.catalogue import current_version
from ..core.recompute import (
    VariantCounters,
    stored_variant_counters,
    variant_counters,
)
from ..core.thresholds import variant_thresholds
from ._common import parse_include, source
from .model import (
    CounterPair,
    CycleLength,
    CycleTemplateSummary,
    DosingLine,
    ScheduleEvent,
    ScheduleSummary,
    StudyRef,
    Threshold,
    UnresolvedItem,
    VariantCard,
    VariantInclude,
)
from .release import release_info
from .standardiser import Standardiser

_COUNTERS = tuple(f.name for f in fields(VariantCounters) if f.name != "variant_cui")


def _dosing_line(item: DosingInstruction) -> DosingLine:
    return DosingLine(
        sig_id=item.sig_id,
        component_cui=item.component_cui,
        component=item.component,
        phase=text(item.phase),
        portion=text(item.portion),
        step_number=text(item.step_number),
        dose_min=text(item.dose_min),
        dose_max=text(item.dose_max),
        dose_unit=text(item.dose_unit),
        dose_cap=item.dose_cap,
        dose_cap_unit=text(item.dose_cap_unit),
        route=text(item.route),
        frequency=text(item.frequency),
        duration_min=text(item.duration_min),
        duration_max=text(item.duration_max),
        duration_unit=text(item.duration_unit),
        all_days=text(item.raw_all_days),
        timing_sequence=text(item.raw_timing_sequence),
        sequence=text(item.sequence),
        notes=item.notes,
        studies=item.evidence_references,
    )


def _cycle(variant, instructions) -> CycleTemplateSummary:
    sigs = list(variant.component_sigs)
    return CycleTemplateSummary(
        cycle_lengths=tuple(
            dict.fromkeys(
                CycleLength(
                    text(i.cycle_length_lb),
                    text(i.cycle_length_ub),
                    text(i.cycle_length_unit),
                )
                for i in instructions
            )
        ),
        cycle_descriptions=tuple(
            dict.fromkeys(c for c in (text(s.cyclesigs) for s in sigs) if c)
        ),
        cycle_notes=tuple(
            dict.fromkeys(n for n in (text(s.cyclesigs_note) for s in sigs) if n)
        ),
        phases=tuple(
            dict.fromkeys(p for p in (text(i.phase) for i in instructions) if p)
        ),
    )


def _studies(session, variant_id: int):
    tokens = tuple(
        session.scalars(
            select(variants_StudyMap.study)
            .where(variants_StudyMap.parent_id == variant_id)
            .order_by(variants_StudyMap.position)
        ).all()
    )
    rows = session.execute(
        join_mapped_studies(
            select(
                Studies.id,
                Studies.study,
                Studies.substudy,
                Studies.condition_cui,
                variants_StudyMap.study.label("token"),
            ).select_from(variants_StudyMap)
        )
        .where(variants_StudyMap.parent_id == variant_id)
        .order_by(Studies.id)
    ).all()
    resolved = {row.token for row in rows}
    refs = tuple(
        dict.fromkeys(
            StudyRef(row.id, row.study, text(row.substudy), row.condition_cui)
            for row in rows
        )
    )
    return refs, tuple(t for t in dict.fromkeys(tokens) if t not in resolved)


def _schedule(variant) -> ScheduleSummary:
    view = build_schedule_view(variant)
    return ScheduleSummary(
        events=tuple(
            ScheduleEvent(
                sig_id=e.instruction_id,
                component=e.instruction.component,
                phase=text(e.phase),
                cycle_number=e.cycle_number,
                source_day=e.source_day,
                display_day=e.display_day,
                optional=bool(e.optional),
                timing_status=e.timing_status,
            )
            for e in view.events
        ),
        unplaced_sig_ids=tuple(
            u.instruction.sig_id for u in view.unplaced_instructions
        ),
        assumptions=view.assumptions,
        total_instructions=view.coverage.total_instructions,
        represented_instructions=view.coverage.represented_instructions,
        bounded=view.bounded,
    )


def variant_card(
    session,
    variant_cui: int,
    *,
    version: int | None = None,
    include: Iterable[VariantInclude] = (),
    standardiser: Standardiser | None = None,
) -> VariantCard | None:
    """One variant version's card, the current version by default; None if unknown."""
    sections = parse_include(include, VariantInclude)
    current = current_version(session, variant_cui)
    if current is None:
        return None
    wanted = current if version is None else version
    variant = session.scalars(
        select(Variants)
        .where(Variants.variant_cui == variant_cui, Variants.version == wanted)
        .order_by(Variants.id.desc())
    ).first()
    if variant is None:
        return None
    is_current = wanted == current
    caveats: list[str] = []
    instructions = dosing_instructions(variant)
    studies, unresolved_tokens = _studies(session, variant.id)

    stored = stored_variant_counters(session, variant_cui, version=wanted)
    computed = (
        variant_counters(session, [variant_cui])[variant_cui] if is_current else None
    )
    if not is_current:
        caveats.append(
            "This is not the current version; sigs are shared by every version, "
            "so dosing reflects the sigs in force and no counters are recomputed."
        )
    counters = tuple(
        CounterPair(
            name,
            getattr(computed, name) if computed is not None else None,
            getattr(stored, name) if stored is not None else None,
        )
        for name in _COUNTERS
    )
    if any(c.computed is not None and c.computed != c.stored for c in counters):
        caveats.append(
            "Some stored counters differ from the recomputed ones; both are shown."
        )
    if unresolved_tokens:
        caveats.append("Some study tokens did not resolve to a studies row.")

    thresholds = None
    if VariantInclude.THRESHOLDS in sections:
        thresholds = tuple(
            Threshold(
                t.threshold_id,
                t.type,
                t.subtype,
                t.logic,
                t.logic_count,
                t.text,
                t.unit,
                t.unit_cui,
                t.studies,
            )
            for t in variant_thresholds(session, variant_cui, version=wanted)
        )
        caveats.append("Thresholds are stored per variant, not per version.")

    return VariantCard(
        release=release_info(session, standardiser),
        variant_cui=int(variant.variant_cui),
        version=int(variant.version),
        is_current=is_current,
        variant=variant.variant,
        regimen_cui=variant.regimen_cui,
        regimen=text(variant.regimen),
        dosing=tuple(_dosing_line(i) for i in instructions),
        cycle=_cycle(variant, instructions),
        unresolved=tuple(
            UnresolvedItem(
                code=d.code,
                category=d.category,
                severity=d.severity,
                message=d.message,
                sig_id=d.sig_id,
                raw_token=d.raw_token,
            )
            for d in diagnose_variant(variant)
        ),
        source_studies=studies,
        unresolved_study_tokens=unresolved_tokens,
        counters=counters,
        stored_fully_specified=stored.fully_specified if stored else None,
        fully_specified_from_flags=stored.fully_specified_from_flags
        if stored
        else None,
        thresholds=thresholds,
        schedule=_schedule(variant) if VariantInclude.SCHEDULE in sections else None,
        sources={
            "variant": source("variants", "id", [variant.id]),
            "dosing": source("sigs", "id", [i.sig_id for i in instructions]),
            "source_studies": source(
                "studies", "id", [s.study_row_id for s in studies]
            ),
            "thresholds": source(
                "variant_eligibility", "id", [t.threshold_id for t in thresholds or ()]
            ),
        },
        caveats=tuple(caveats),
    )


__all__ = ["variant_card"]
