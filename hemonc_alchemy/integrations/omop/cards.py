"""The OMOP vocabulary implementation of the cards' optional standardiser."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping
from datetime import date
from functools import cached_property
from typing import Any

from ...toolkit.cards.model import ConceptMapping, ConceptRef, MappingAuthority
from .condition_hierarchy import condition_parents
from .diagnostics import vocabulary_versions
from .mapping import (
    OmopConceptReference,
    concept_references,
    map_to_standard,
    numeric_cui,
    resolve_hemonc_concepts,
)
from .queries import (
    HemOncRelationship,
    component_roles,
    regimen_modalities,
    synthetic_regimen_parents,
)
from .schema import require_omop_available
from .standardise import standardise_codes

_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


def _ref(concept: OmopConceptReference | None) -> ConceptRef | None:
    if concept is None:
        return None
    return ConceptRef(
        vocabulary_id=concept.vocabulary_id,
        concept_id=int(concept.concept_id),
        concept_code=str(concept.concept_code),
        concept_name=concept.concept_name,
        standard_concept=concept.standard_concept,
    )


def _cui_links(
    relationships: Iterable[HemOncRelationship],
) -> Iterator[tuple[int, int, str]]:
    """(source CUI, target CUI, relationship id) for links between numeric HemOnc codes."""
    for rel in relationships:
        source = numeric_cui(rel.source.concept_code)
        target = numeric_cui(rel.target.concept_code)
        if source is not None and target is not None:
            yield source, target, rel.relationship_id


def parse_vocabulary_date(version: str | None) -> date | None:
    """The first ISO date in a vocabulary version string."""
    match = _DATE.search(version or "")
    if match is None:
        return None
    try:
        return date(*(int(part) for part in match.groups()))
    except ValueError:
        return None


class OmopStandardiser:
    """Card vocabulary lookups over a session that reaches the OMOP vocabulary."""

    def __init__(self, session: Any) -> None:
        self.session = session

    def vocabulary_release(self) -> tuple[str | None, date | None]:
        found = vocabulary_versions(self.session, ["HemOnc"])
        version = found[0].vocabulary_version if found else None
        return version, parse_vocabulary_date(version)

    def condition_parents(self) -> Mapping[int, tuple[int, ...]]:
        return condition_parents(self.session)

    def condition_mappings(
        self, condition_cui: int, kb_codes: tuple[str, ...], kb_map_type: str | None
    ) -> tuple[ConceptMapping, ...]:
        standard = standardise_codes(self.session, kb_codes)
        concepts = concept_references(
            self.session,
            {cid for code in standard.values() for cid in code.condition_leg},
        )
        kb: list[ConceptMapping] = []
        for code in kb_codes:
            targets = [
                concepts.get(cid)
                for cid in sorted(
                    standard[code].condition_leg if code in standard else ()
                )
            ]
            kb.extend(
                ConceptMapping(MappingAuthority.KB, code, kb_map_type, _ref(target))
                for target in targets or [None]
            )
        vocabulary = [
            ConceptMapping(
                MappingAuthority.VOCABULARY,
                str(condition_cui),
                mapping.relationship_id,
                _ref(mapping.target),
            )
            for mapping in map_to_standard(
                self.session, [condition_cui], source_domain="Condition"
            )
        ]
        return (*kb, *vocabulary)

    def regimen_concept(self, regimen_cui: int) -> ConceptRef | None:
        found = resolve_hemonc_concepts(self.session, [regimen_cui], domain="Regimen")
        return _ref(found[0].concept) if found else None

    @cached_property
    def _synthetic(self) -> dict[int, tuple[int, ...]]:
        parents: dict[int, set[int]] = defaultdict(set)
        for regimen, parent, _ in _cui_links(synthetic_regimen_parents(self.session)):
            parents[regimen].add(parent)
        return {cui: tuple(sorted(found)) for cui, found in parents.items()}

    def synthetic_parents(self, regimen_cui: int) -> tuple[int, ...] | None:
        if not require_omop_available(self.session, require_relationships=True):
            return None
        return self._synthetic.get(int(regimen_cui), ())

    @cached_property
    def _roles_by_regimen(self) -> dict[int, dict[int, tuple[str, ...]]]:
        roles: dict[int, dict[int, set[str]]] = defaultdict(lambda: defaultdict(set))
        for component, regimen, relationship in _cui_links(
            component_roles(self.session)
        ):
            roles[regimen][component].add(relationship)
        return {
            regimen: {cui: tuple(sorted(found)) for cui, found in by_cui.items()}
            for regimen, by_cui in roles.items()
        }

    def component_roles(self, regimen_cui: int) -> Mapping[int, tuple[str, ...]]:
        return self._roles_by_regimen.get(int(regimen_cui), {})

    def regimen_modalities(self, regimen_cui: int) -> tuple[str, ...]:
        return tuple(
            sorted(
                {
                    rel.target.concept_name
                    for rel in regimen_modalities(self.session, [regimen_cui])
                }
            )
        )

    def component_ingredients(
        self, component_cuis: Iterable[int]
    ) -> Mapping[int, tuple[ConceptMapping, ...]]:
        wanted = tuple(dict.fromkeys(int(cui) for cui in component_cuis))
        result: dict[int, list[ConceptMapping]] = defaultdict(list)
        for mapping in map_to_standard(
            self.session,
            wanted,
            target_vocabulary="RxNorm",
            source_domain="Drug",
            target_domain="Drug",
            target_concept_class="Ingredient",
        ):
            result[int(mapping.hemonc_cui)].append(
                ConceptMapping(
                    MappingAuthority.VOCABULARY,
                    mapping.hemonc_cui,
                    mapping.relationship_id,
                    _ref(mapping.target),
                )
            )
        return {cui: tuple(found) for cui, found in result.items()}


__all__ = ["OmopStandardiser", "parse_vocabulary_date"]
