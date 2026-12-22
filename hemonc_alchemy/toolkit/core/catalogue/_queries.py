"""Shared execution and literal-search behaviour for projected statements."""

from enum import Enum

from sqlalchemy import String, and_, cast, func, or_, select

from ....model import Conditions, Studies
from .read_models import Page
from .specs import CatalogueSpec, Pagination


def search_predicate(label, identity, query):
    return or_(label.icontains(query, autoescape=True), cast(identity, String) == query)


def study_condition_predicate(spec: CatalogueSpec):
    """Match a study's condition, or one of the spec's (condition, finding) pairs."""
    return or_(
        Studies.condition_cui.in_(spec.condition_cuis),
        *(
            and_(Studies.condition_cui == cui, Studies.biomarker_finding == finding)
            for cui, finding in spec.condition_findings
        ),
    )


def join_condition(statement, condition_cui, spec: CatalogueSpec):
    """Join evidence to its condition, keeping the spec's regimen classes."""
    on = Conditions.condition_cui == condition_cui
    if not spec.regimen_class_cuis:
        return statement.join(Conditions, on)
    return statement.outerjoin(Conditions, on).where(
        or_(
            Conditions.condition_cui.is_not(None),
            condition_cui.in_(spec.regimen_class_cuis),
        )
    )


def paginate(session, statement, pagination: Pagination, record_type):
    total = session.scalar(
        select(func.count()).select_from(statement.order_by(None).subquery())
    )
    rows = session.execute(
        statement.offset((pagination.page - 1) * pagination.page_size).limit(
            pagination.page_size
        )
    ).mappings()
    records = tuple(
        record_type(
            **{
                key: value.value if isinstance(value, Enum) else value
                for key, value in row.items()
            }
        )
        for row in rows
    )
    return Page(records, total, pagination.page, pagination.page_size)
