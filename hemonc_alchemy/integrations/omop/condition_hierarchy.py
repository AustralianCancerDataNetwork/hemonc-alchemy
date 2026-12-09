"""HemOnc condition hierarchy, targets and families read from the OMOP vocabulary.

A family's OMOP coverage is an omop-alchemy concept group anchored on its members' accepted targets, so a
patient's families come from their condition concepts in O(1) once a vocabulary's groups are built.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any
from weakref import WeakKeyDictionary

import sqlalchemy as sa
from sqlalchemy.orm import aliased

from ...caching import cached_per_engine
from ...toolkit.core.condition_families import (
    CATEGORY_CUIS,
    DISJOINT_CATEGORIES,
    compute_condition_families,
    compute_family_members,
    variant_conditions,
)
from ...toolkit.core.condition_targets import (
    accepted_snomed_codes,
    broader_codes,
    condition_mappings,
)
from .binding import load_omop_binding, omop_available
from .concept_groups import concept_group_cache_scope, resolve_concept_groups
from .mapping import numeric_cui
from .standardise import StandardisedCode, standardise_codes


def is_conjunction(code: StandardisedCode) -> bool:
    """Whether a code's standard form needs several parts at once (a value leg or more than one condition)."""
    return code.has_value_leg or len(code.condition_leg) > 1


@cached_per_engine
def condition_parents(session: Any) -> dict[int, tuple[int, ...]]:
    """Each HemOnc condition's direct `Is a` parents, from the OMOP vocabulary."""
    binding = load_omop_binding()
    if binding is None or not omop_available(session):
        return {}
    child = aliased(binding.concept, name="child")
    parent = aliased(binding.concept, name="parent")
    relation = binding.concept_relationship
    rows = session.execute(
        sa.select(child.concept_code, parent.concept_code)
        .select_from(
            sa.inspect(child)
            .selectable.join(relation, relation.concept_id_1 == child.concept_id)
            .join(
                sa.inspect(parent).selectable,
                parent.concept_id == relation.concept_id_2,
            )
        )
        .where(
            child.vocabulary_id == "HemOnc",
            child.domain_id == "Condition",
            parent.vocabulary_id == "HemOnc",
            parent.domain_id == "Condition",
            relation.relationship_id == "Is a",
            relation.is_valid_expr(),
            child.is_valid_expr(),
            parent.is_valid_expr(),
        )
    ).all()
    parents: dict[int, set[int]] = defaultdict(set)
    for child_code, parent_code in rows:
        child, parent = numeric_cui(child_code), numeric_cui(parent_code)
        if child is not None and parent is not None and child != parent:
            parents[child].add(parent)
    return {cui: tuple(sorted(found)) for cui, found in parents.items()}


@cached_per_engine
def resolve_condition_targets(session: Any) -> dict[int, frozenset[int]]:
    """Accepted single-concept targets as standard condition concept ids; conjunction codes are left out."""
    codes = accepted_snomed_codes(session)
    standard = standardise_codes(
        session, {code for found in codes.values() for code in found}
    )
    usable = {
        code: found for code, found in standard.items() if not is_conjunction(found)
    }
    return {
        cui: frozenset(
            cid
            for code in found
            if code in usable
            for cid in usable[code].condition_leg
        )
        for cui, found in codes.items()
    }


@cached_per_engine
def condition_families(session: Any) -> dict[int, frozenset[int]]:
    """Each HemOnc condition's families."""
    return compute_condition_families(
        condition_mappings(session), condition_parents(session)
    )


def family_cuis(session: Any) -> frozenset[int]:
    """Every family that some condition belongs to."""
    return frozenset(
        family for found in condition_families(session).values() for family in found
    )


def family_categories(session: Any) -> dict[int, frozenset[int]]:
    """Each family's top-level categories; empty for a family outside every category."""
    parents = condition_parents(session)
    return {
        family: frozenset(set(parents.get(family, ())) & CATEGORY_CUIS)
        for family in family_cuis(session)
    }


@cached_per_engine
def family_members(session: Any) -> dict[int, frozenset[int]]:
    """Each family's member conditions."""
    return compute_family_members(
        condition_families(session), condition_parents(session)
    )


def variant_families(session: Any) -> dict[int, frozenset[int]]:
    """Latest variants' families, via their studies' conditions; variants with no known condition are omitted."""
    families = condition_families(session)
    result = {
        cui: frozenset(
            f for condition in conditions for f in families.get(condition, ())
        )
        for cui, conditions in variant_conditions(session).items()
    }
    return {cui: found for cui, found in result.items() if found}


@dataclass(frozen=True)
class FamilyAnchors:
    """A family's concept-group anchors; satisfies omop-alchemy's `ConceptGroupAnchors`."""

    parent_ids: frozenset[int]
    excluded_parent_ids: frozenset[int] = frozenset()
    exact_ids: frozenset[int] = frozenset()


@cached_per_engine
def family_anchors(session: Any) -> dict[int, FamilyAnchors]:
    """Each family's anchors in `session`'s vocabulary; families with nothing usable are omitted (fail closed).

    In order: the accepted single-concept targets of the family's members; else, for a solid or haematologic
    family, HemOnc's own `up` target minus the disjoint category's coverage; else nothing.
    """
    targets = resolve_condition_targets(session)
    parents = condition_parents(session)
    accepted = {
        family: frozenset(cid for member in members for cid in targets.get(member, ()))
        for family, members in family_members(session).items()
    }
    anchors = {family: FamilyAnchors(ids) for family, ids in accepted.items() if ids}

    def category_coverage(category: int) -> frozenset[int]:
        return frozenset(
            cid
            for family in anchors
            if category in parents.get(family, ())
            for cid in anchors[family].parent_ids
        )

    up = broader_codes(condition_mappings(session))
    missing = [
        family
        for family in family_cuis(session)
        if family not in anchors and family in up
    ]
    standard = standardise_codes(
        session, {code for family in missing for code in up[family]}
    )
    for family in missing:
        categories = set(parents.get(family, ())) & set(DISJOINT_CATEGORIES)
        legs = frozenset(
            cid
            for code in up[family]
            if code in standard
            for cid in standard[code].condition_leg
        )
        if not categories or not legs:
            continue
        excluded = frozenset(
            cid
            for category in categories
            for cid in category_coverage(DISJOINT_CATEGORIES[category])
        )
        anchors[family] = FamilyAnchors(legs, excluded)
    return anchors


def family_concept_groups(session: Any) -> dict[int, Any]:
    """Each covered family's omop-alchemy `ResolvedConceptGroup`, built once per vocabulary and cached there."""
    return resolve_concept_groups(
        session, family_anchors(session), name_prefix="hemonc_family"
    )


_INDEX_BY_IDENTITY: dict[str, dict[int, frozenset[int]]] = {}
_INDEX_BY_ENGINE: WeakKeyDictionary[Any, dict[int, frozenset[int]]] = (
    WeakKeyDictionary()
)


def _family_index(session: Any) -> dict[int, frozenset[int]]:
    """concept_id -> families, cached on the same vocabulary scope as omop-alchemy's concept groups."""
    scope = concept_group_cache_scope(session)
    store: Any = _INDEX_BY_IDENTITY if isinstance(scope, str) else _INDEX_BY_ENGINE
    if scope not in store:
        index: dict[int, set[int]] = defaultdict(set)
        for family, group in family_concept_groups(session).items():
            for concept_id in group.ids:
                index[concept_id].add(family)
        store[scope] = {
            concept_id: frozenset(found) for concept_id, found in index.items()
        }
    return store[scope]


def families_for_concepts(
    session: Any, concept_ids: Iterable[int | None]
) -> frozenset[int]:
    """The families covering any of `concept_ids` (e.g. a patient's `condition_concept_id`s)."""
    index = _family_index(session)
    return frozenset(
        family
        for concept_id in concept_ids
        if concept_id is not None
        for family in index.get(concept_id, ())
    )


__all__ = [
    "FamilyAnchors",
    "condition_families",
    "condition_parents",
    "families_for_concepts",
    "family_anchors",
    "family_categories",
    "family_concept_groups",
    "family_cuis",
    "family_members",
    "is_conjunction",
    "resolve_condition_targets",
    "variant_families",
]
