"""HemOnc condition families: clinically coherent slices of the condition hierarchy, and associated variants.

A family is a child of one of HemOnc's top-level categories (e.g. Gastrointestinal cancer, Lymphoma,
Hemoglobinopathy). A condition belongs to the families among its ancestors-or-self; a category or a node
above one stands for every family beneath it; a condition outside every category belongs to its topmost
non-category ancestor-or-self, so e.g. Atrial fibrillation is its own family.

The hierarchy comes from the OMOP vocabulary, so these helpers take the parents as an argument.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable, Mapping
from typing import Any

from sqlalchemy import select

from ...model import Studies, Variants, variants_StudyMap
from ...model.relationships import join_mapped_studies
from .catalogue.variants import latest_variant_ids

ROOT_CUI = 30789  # Condition
# Malignant solid neoplasm, Malignant hematologic neoplasm, Pediatric cancer,
# Cross-disciplinary condition, Classical hematologic condition.
CATEGORY_CUIS = frozenset({44382, 46212, 46085, 46218, 46208})
# Solid and haematologic malignancy are disjoint: a fallback target in one excludes the other's coverage.
DISJOINT_CATEGORIES = {44382: 46212, 46212: 44382}


def _closure(edges: Mapping[int, Any], start: int) -> set[int]:
    seen: set[int] = set()
    stack = list(edges.get(start, ()))
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack.extend(edges.get(node, ()))
    return seen


def compute_condition_families(
    condition_cuis: Iterable[int], parents: Mapping[int, tuple[int, ...]]
) -> dict[int, frozenset[int]]:
    """Each condition's families, from the condition set and its `Is a` parents."""
    children: dict[int, set[int]] = defaultdict(set)
    for child, found in parents.items():
        for parent in found:
            children[parent].add(child)
    in_categories = {
        cui for cui, found in parents.items() if CATEGORY_CUIS & set(found)
    }
    # The root, the categories and anything above a category are never families themselves.
    structural = (
        {ROOT_CUI}
        | CATEGORY_CUIS
        | {a for category in CATEGORY_CUIS for a in _closure(parents, category)}
    )

    result: dict[int, frozenset[int]] = {}
    for cui in condition_cuis:
        lineage = {cui} | _closure(parents, cui)
        families = lineage & in_categories
        if not families and cui in structural:
            families = _closure(children, cui) & in_categories
        elif not families:
            # Outside every category: its topmost non-structural ancestor(s)-or-self.
            families = {
                node
                for node in lineage - structural
                if set(parents.get(node, ())) <= structural
            }
        result[cui] = frozenset(families)
    return result


def compute_family_members(
    families: Mapping[int, frozenset[int]], parents: Mapping[int, tuple[int, ...]]
) -> dict[int, frozenset[int]]:
    """Each family's member conditions: the family and the conditions beneath it, never a structural node above it."""
    all_families = {family for found in families.values() for family in found}
    members: dict[int, set[int]] = defaultdict(set)
    for cui in families:
        for family in ({cui} | _closure(parents, cui)) & all_families:
            members[family].add(cui)
    return {family: frozenset(found) for family, found in members.items()}


def variant_conditions(session: Any) -> dict[int, frozenset[int]]:
    """Latest variants' conditions, via their studies; variants with no study condition are omitted."""
    ranked = latest_variant_ids()
    rows = session.execute(
        join_mapped_studies(
            select(Variants.variant_cui, Studies.condition_cui)
            .select_from(Variants)
            .join(ranked, ranked.c.variant_id == Variants.id)
            .join(variants_StudyMap, variants_StudyMap.parent_id == Variants.id)
        )
        .where(ranked.c.version_rank == 1)
        .distinct()
    ).all()
    result: dict[int, set[int]] = defaultdict(set)
    for variant_cui, condition_cui in rows:
        if condition_cui is not None:
            result[int(variant_cui)].add(int(condition_cui))
    return {cui: frozenset(found) for cui, found in result.items()}


__all__ = [
    "CATEGORY_CUIS",
    "DISJOINT_CATEGORIES",
    "ROOT_CUI",
    "compute_condition_families",
    "compute_family_members",
    "variant_conditions",
]
