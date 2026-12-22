from __future__ import annotations

from datetime import datetime
from typing import Optional

import sqlalchemy as sa
from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, foreign, mapped_column
from sqlalchemy.orm import relationship as sa_relationship

from .base import Base, EntityBase, hemonc_enum


from .enums import (
    Authors_RoleEnum,
    Canonicaltriples_Class_1Enum,
    Conditions_Age_focusEnum,
    Conditions_Condition_typeEnum,
    Conditions_Map_type_icd10cmEnum,
    Conditions_Map_type_icd9cmEnum,
    Conditions_Map_type_icdo3Enum,
    Conditions_Map_type_icdo3_morphEnum,
    Conditions_Map_type_ncitEnum,
    Conditions_Map_type_oncotreeEnum,
    Conditions_Map_type_seerEnum,
    Conditions_Map_type_snomedEnum,
    Conditions_SectionEnum,
    Contexts_IntentEnum,
    Contexts_Risk_stratificationEnum,
    Drugs_AtcEnum,
    Drugs_Class_typeEnum,
    Drugs_SactEnum,
    Exclusions_Rev1Enum,
    Exclusions_Rev2Enum,
    HemoncClasses_Class_typeEnum,
    HemoncClasses_DomainEnum,
    HemoncClasses_Omopdomain_idEnum,
    HemoncClasses_Omopstandard_conceptEnum,
    HemoncRels_In_ohdsiEnum,
    Inclusions_ReasonEnum,
    Indications_AgeEnum,
    Indications_Age_unitEnum,
    Indications_Biomarker2Enum,
    Indications_Biomarker2_findingEnum,
    Indications_Biomarker2_typeEnum,
    Indications_Biomarker3Enum,
    Indications_Biomarker3_findingEnum,
    Indications_Biomarker3_typeEnum,
    Indications_Biomarker4Enum,
    Indications_Biomarker4_findingEnum,
    Indications_Biomarker4_typeEnum,
    Indications_Biomarker_findingEnum,
    Indications_Biomarker_typeEnum,
    Indications_Disease_durationEnum,
    Indications_Exposure_phenotypeEnum,
    Indications_GradeEnum,
    Indications_Menopausal_statusEnum,
    Indications_NoteEnum,
    Indications_Prior_therapy_negationEnum,
    Indications_RegulatorEnum,
    Indications_ResectabilityEnum,
    Indications_SexEnum,
    Indications_StatusEnum,
    Indications_Weight_unitEnum,
    Persons_GenderEnum,
    Persons_Hyphen_typeEnum,
    Persons_Vital_statusEnum,
    Refs_Ref_typeEnum,
    Regimens_All_sact_fdaEnum,
    Regimens_Highest_evidenceEnum,
    Regimens_Regimen_typeEnum,
    Sigs_Class_fieldEnum,
    Sigs_Component_roleEnum,
    Sigs_Cycle_length_unitEnum,
    Sigs_DosecapunitEnum,
    Sigs_DurationunitEnum,
    Sigs_FrequencyEnum,
    Sigs_PhaseEnum,
    Sigs_RouteEnum,
    Sigs_Seq_relEnum,
    Sigs_Seq_rel_what_modifierEnum,
    Sigs_Seq_rel_when_unitEnum,
    Sigs_SequenceEnum,
    Sigs_Step_numberEnum,
    Sigs_SubcomponentEnum,
    Sigs_TargetleveltypeEnum,
    Sigs_TargetlevelunitEnum,
    Sites_DesignationEnum,
    Sites_Site_typeEnum,
    Studies_IntentEnum,
    Studies_PhaseEnum,
    Studies_RegistryEnum,
    Studies_Sponsor_typeEnum,
    Studies_Study_designEnum,
    StudyResults_Arm_typeEnum,
    StudyResults_Comparator_codeEnum,
    StudyResults_Endpoint_classEnum,
    StudyResults_Endpoint_groupEnum,
    StudyResults_Endpoint_typeEnum,
    StudyResults_IntentEnum,
    StudyResults_Landmark_unitEnum,
    StudyResults_Metric_unitEnum,
    StudyResults_P_valueEnum,
    StudyResults_StatisticEnum,
    VariantEligibility_SubtypeEnum,
    VariantEligibility_UnitEnum,
    Variantblob_BlockEnum,
    Variantblob_Chunk_typeEnum,
)

class Affiliations(EntityBase, Base):
    __tablename__ = 'affiliations'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'affiliations.csv'
    natural_key_columns = ['pmid', 'sequence', 'aff_no']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['affiliation_europmc', 'affiliation_hemonc', 'affiliation_journal']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {}

    __table_args__ = {'schema': 'primary'}
    aff_no: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    degree: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    full_name_europmc: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    full_name_hemonc: Mapped[str] = mapped_column(String(255), nullable=False)
    pmid: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sequence: Mapped[int] = mapped_column(BigInteger, nullable=False)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    valid_city: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    valid_country: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    valid_region: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    valid_site: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    affiliation_europmc_items: Mapped[list['affiliations_Affiliation_europmcMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='affiliations_Affiliation_europmcMap.position')
    affiliation_hemonc_items: Mapped[list['affiliations_Affiliation_hemoncMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='affiliations_Affiliation_hemoncMap.position')
    affiliation_journal_items: Mapped[list['affiliations_Affiliation_journalMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='affiliations_Affiliation_journalMap.position')
    pmid_exclusions_obj: Mapped[Optional['Exclusions']] = sa_relationship(
        'Exclusions',
        primaryjoin="Affiliations.pmid == foreign(Exclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )

    pmid_inclusions_obj: Mapped[Optional['Inclusions']] = sa_relationship(
        'Inclusions',
        primaryjoin="Affiliations.pmid == foreign(Inclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )


class affiliations_Affiliation_europmcMap(EntityBase, Base):
    __tablename__ = 'affiliations_affiliation_europmc'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.affiliations.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    affiliation_europmc: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Affiliations'] = sa_relationship(back_populates='affiliation_europmc_items')

class affiliations_Affiliation_hemoncMap(EntityBase, Base):
    __tablename__ = 'affiliations_affiliation_hemonc'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.affiliations.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    affiliation_hemonc: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Affiliations'] = sa_relationship(back_populates='affiliation_hemonc_items')

class affiliations_Affiliation_journalMap(EntityBase, Base):
    __tablename__ = 'affiliations_affiliation_journal'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.affiliations.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    affiliation_journal: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Affiliations'] = sa_relationship(back_populates='affiliation_journal_items')

class Authors(EntityBase, Base):
    __tablename__ = 'authors'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'authors.csv'
    natural_key_columns = ['pmid', 'sequence', 'aff_no']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'role': Authors_RoleEnum,
    }

    __table_args__ = {'schema': 'primary'}
    aff_no: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    city: Mapped[str] = mapped_column(String(255), nullable=False)
    city_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    country: Mapped[str] = mapped_column(String(255), nullable=False)
    country_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_added: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    department: Mapped[str] = mapped_column(String(255), nullable=False)
    flag: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fore_name_europmc: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    fore_name_hemonc: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name_europmc: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    full_name_hemonc: Mapped[str] = mapped_column(String(255), nullable=False)
    imputed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    initials: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    last_name_europmc: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    last_name_hemonc: Mapped[str] = mapped_column(String(255), nullable=False)
    orcid: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    person_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    pmid: Mapped[int] = mapped_column(BigInteger, nullable=False)
    region: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[Authors_RoleEnum] = mapped_column(hemonc_enum(Authors_RoleEnum), nullable=False)
    sequence: Mapped[int] = mapped_column(BigInteger, nullable=False)
    site: Mapped[str] = mapped_column(String(255), nullable=False)
    site_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    suffix: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    person_cui_obj: Mapped[Optional['Persons']] = sa_relationship(
        'Persons',
        primaryjoin="Authors.person_cui == foreign(Persons.person_cui)",
        lazy='selectin',
        viewonly=True,
    )

    pmid_exclusions_obj: Mapped[Optional['Exclusions']] = sa_relationship(
        'Exclusions',
        primaryjoin="Authors.pmid == foreign(Exclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )

    pmid_inclusions_obj: Mapped[Optional['Inclusions']] = sa_relationship(
        'Inclusions',
        primaryjoin="Authors.pmid == foreign(Inclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )

    site_obj: Mapped[Optional['Sites']] = sa_relationship(
        'Sites',
        primaryjoin="Authors.site == foreign(Sites.site)",
        lazy='selectin',
        viewonly=True,
    )


class Canonicaltriples(EntityBase, Base):
    __tablename__ = 'canonicaltriples'
    filename = 'canonical_triples.csv'
    natural_key_columns = ['class_1', 'relationship', 'class_2']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['class_1_provenance', 'class_2_provenance']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'class_1': Canonicaltriples_Class_1Enum,
    }

    __table_args__ = {'schema': 'primary'}
    class_1: Mapped[Canonicaltriples_Class_1Enum] = mapped_column(hemonc_enum(Canonicaltriples_Class_1Enum), primary_key=True, nullable=False)
    class_2: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    date_added: Mapped[str] = mapped_column(String(255), nullable=False)
    date_deprecated: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    in_ohdsi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    internal: Mapped[bool] = mapped_column(Boolean, nullable=False)
    relationship: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    used_in: Mapped[str] = mapped_column(String(255), nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    class_1_provenance_items: Mapped[list['canonicaltriples_Class_1_provenanceMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='canonicaltriples_Class_1_provenanceMap.position')
    class_2_provenance_items: Mapped[list['canonicaltriples_Class_2_provenanceMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='canonicaltriples_Class_2_provenanceMap.position')

class canonicaltriples_Class_1_provenanceMap(EntityBase, Base):
    __tablename__ = 'canonicaltriples_class_1_provenance'

    class_1: Mapped[Canonicaltriples_Class_1Enum] = mapped_column(hemonc_enum(Canonicaltriples_Class_1Enum), primary_key=True)
    relationship: Mapped[str] = mapped_column(String(255), primary_key=True)
    class_2: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['class_1', 'class_2', 'relationship'], ['primary.canonicaltriples.class_1', 'primary.canonicaltriples.class_2', 'primary.canonicaltriples.relationship']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    class_1_provenance: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Canonicaltriples'] = sa_relationship(back_populates='class_1_provenance_items')

class canonicaltriples_Class_2_provenanceMap(EntityBase, Base):
    __tablename__ = 'canonicaltriples_class_2_provenance'

    class_1: Mapped[Canonicaltriples_Class_1Enum] = mapped_column(hemonc_enum(Canonicaltriples_Class_1Enum), primary_key=True)
    relationship: Mapped[str] = mapped_column(String(255), primary_key=True)
    class_2: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['class_1', 'class_2', 'relationship'], ['primary.canonicaltriples.class_1', 'primary.canonicaltriples.class_2', 'primary.canonicaltriples.relationship']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    class_2_provenance: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Canonicaltriples'] = sa_relationship(back_populates='class_2_provenance_items')

class Conditions(EntityBase, Base):
    __tablename__ = 'conditions'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'conditions.csv'
    natural_key_columns = ['condition_cui']
    source_defined_keys: list[str] = ['condition', 'condition_cui']
    identity_keys: list[str] = ['condition_cui']
    denormalised_columns: list[str] = ['map_icd10cm', 'map_icd9cm', 'map_icdo3', 'map_icdo3_morph', 'map_oncotree', 'map_seer', 'map_type_icd10cm', 'map_type_icd9cm', 'map_type_icdo3', 'map_type_icdo3_morph', 'map_type_oncotree', 'map_type_seer']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'age_focus': Conditions_Age_focusEnum,
        'condition_type': Conditions_Condition_typeEnum,
        'map_type_icd10cm': Conditions_Map_type_icd10cmEnum,
        'map_type_icd9cm': Conditions_Map_type_icd9cmEnum,
        'map_type_icdo3': Conditions_Map_type_icdo3Enum,
        'map_type_icdo3_morph': Conditions_Map_type_icdo3_morphEnum,
        'map_type_ncit': Conditions_Map_type_ncitEnum,
        'map_type_oncotree': Conditions_Map_type_oncotreeEnum,
        'map_type_seer': Conditions_Map_type_seerEnum,
        'map_type_snomed': Conditions_Map_type_snomedEnum,
        'section': Conditions_SectionEnum,
    }

    __table_args__ = (
        sa.UniqueConstraint('condition_cui', name='uq_conditions_natural_key'),
        {'schema': 'primary'},
    )

    age_focus: Mapped[Conditions_Age_focusEnum] = mapped_column(hemonc_enum(Conditions_Age_focusEnum), nullable=False)
    condition: Mapped[str] = mapped_column(String(255), nullable=False)
    condition_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    condition_type: Mapped[Conditions_Condition_typeEnum] = mapped_column(hemonc_enum(Conditions_Condition_typeEnum), nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    map_ncit: Mapped[str] = mapped_column(String(255), nullable=False)
    map_snomed: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    map_type_ncit: Mapped[Conditions_Map_type_ncitEnum] = mapped_column(hemonc_enum(Conditions_Map_type_ncitEnum), nullable=False)
    map_type_snomed: Mapped[Optional[Conditions_Map_type_snomedEnum]] = mapped_column(hemonc_enum(Conditions_Map_type_snomedEnum), nullable=True)
    parent_condition: Mapped[str] = mapped_column(String(255), nullable=False)
    parent_condition_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    regimens_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    regimens_count_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    section: Mapped[str] = mapped_column(String(255), nullable=False)
    variants_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    variants_count_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    map_icd10cm_items: Mapped[list['conditions_Map_icd10cmMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_icd10cmMap.position')
    map_icd9cm_items: Mapped[list['conditions_Map_icd9cmMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_icd9cmMap.position')
    map_icdo3_items: Mapped[list['conditions_Map_icdo3Map']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_icdo3Map.position')
    map_icdo3_morph_items: Mapped[list['conditions_Map_icdo3_morphMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_icdo3_morphMap.position')
    map_oncotree_items: Mapped[list['conditions_Map_oncotreeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_oncotreeMap.position')
    map_seer_items: Mapped[list['conditions_Map_seerMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_seerMap.position')
    map_type_icd10cm_items: Mapped[list['conditions_Map_type_icd10cmMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_icd10cmMap.position')
    map_type_icd9cm_items: Mapped[list['conditions_Map_type_icd9cmMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_icd9cmMap.position')
    map_type_icdo3_items: Mapped[list['conditions_Map_type_icdo3Map']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_icdo3Map.position')
    map_type_icdo3_morph_items: Mapped[list['conditions_Map_type_icdo3_morphMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_icdo3_morphMap.position')
    map_type_oncotree_items: Mapped[list['conditions_Map_type_oncotreeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_oncotreeMap.position')
    map_type_seer_items: Mapped[list['conditions_Map_type_seerMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='conditions_Map_type_seerMap.position')

class conditions_Map_icd10cmMap(EntityBase, Base):
    __tablename__ = 'conditions_map_icd10cm'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_icd10cm: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_icd10cm_items')

class conditions_Map_icd9cmMap(EntityBase, Base):
    __tablename__ = 'conditions_map_icd9cm'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_icd9cm: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_icd9cm_items')

class conditions_Map_icdo3Map(EntityBase, Base):
    __tablename__ = 'conditions_map_icdo3'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_icdo3: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_icdo3_items')

class conditions_Map_icdo3_morphMap(EntityBase, Base):
    __tablename__ = 'conditions_map_icdo3_morph'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_icdo3_morph: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_icdo3_morph_items')

class conditions_Map_oncotreeMap(EntityBase, Base):
    __tablename__ = 'conditions_map_oncotree'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_oncotree: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_oncotree_items')

class conditions_Map_seerMap(EntityBase, Base):
    __tablename__ = 'conditions_map_seer'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_seer: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_seer_items')

class conditions_Map_type_icd10cmMap(EntityBase, Base):
    __tablename__ = 'conditions_map_type_icd10cm'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_icd10cm: Mapped[Conditions_Map_type_icd10cmEnum] = mapped_column(hemonc_enum(Conditions_Map_type_icd10cmEnum), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_icd10cm_items')

class conditions_Map_type_icd9cmMap(EntityBase, Base):
    __tablename__ = 'conditions_map_type_icd9cm'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_icd9cm: Mapped[float] = mapped_column(Float, primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_icd9cm_items')

class conditions_Map_type_icdo3Map(EntityBase, Base):
    __tablename__ = 'conditions_map_type_icdo3'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_icdo3: Mapped[Conditions_Map_type_icdo3Enum] = mapped_column(hemonc_enum(Conditions_Map_type_icdo3Enum), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_icdo3_items')

class conditions_Map_type_icdo3_morphMap(EntityBase, Base):
    __tablename__ = 'conditions_map_type_icdo3_morph'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_icdo3_morph: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_icdo3_morph_items')

class conditions_Map_type_oncotreeMap(EntityBase, Base):
    __tablename__ = 'conditions_map_type_oncotree'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_oncotree: Mapped[Conditions_Map_type_oncotreeEnum] = mapped_column(hemonc_enum(Conditions_Map_type_oncotreeEnum), primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_oncotree_items')

class conditions_Map_type_seerMap(EntityBase, Base):
    __tablename__ = 'conditions_map_type_seer'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.conditions.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    map_type_seer: Mapped[float] = mapped_column(Float, primary_key=False, nullable=False)

    parent: Mapped['Conditions'] = sa_relationship(back_populates='map_type_seer_items')

class Contexts(EntityBase, Base):
    __tablename__ = 'contexts'
    filename = 'contexts.csv'
    natural_key_columns = ['context_raw']
    source_defined_keys: list[str] = ['context_raw', 'context_pretty']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['context', 'phase', 'phenotype', 'setting', 'stage_or_status']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'intent': Contexts_IntentEnum,
        'risk_stratification': Contexts_Risk_stratificationEnum,
    }

    __table_args__ = {'schema': 'primary'}
    context_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    context_pretty: Mapped[str] = mapped_column(String(255), nullable=False)
    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    intent: Mapped[Contexts_IntentEnum] = mapped_column(hemonc_enum(Contexts_IntentEnum), nullable=False)
    intent_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    prior_therapy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    prior_therapy_negation: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    risk_stratification: Mapped[Optional[Contexts_Risk_stratificationEnum]] = mapped_column(hemonc_enum(Contexts_Risk_stratificationEnum), nullable=True)
    therapy_type: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    context_items: Mapped[list['contexts_ContextMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='contexts_ContextMap.position')
    phase_items: Mapped[list['contexts_PhaseMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='contexts_PhaseMap.position')
    phenotype_items: Mapped[list['contexts_PhenotypeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='contexts_PhenotypeMap.position')
    setting_items: Mapped[list['contexts_SettingMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='contexts_SettingMap.position')
    stage_or_status_items: Mapped[list['contexts_Stage_or_statusMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='contexts_Stage_or_statusMap.position')

class contexts_ContextMap(EntityBase, Base):
    __tablename__ = 'contexts_context'

    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['context_raw'], ['primary.contexts.context_raw']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    context: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Contexts'] = sa_relationship(back_populates='context_items')

class contexts_PhaseMap(EntityBase, Base):
    __tablename__ = 'contexts_phase'

    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['context_raw'], ['primary.contexts.context_raw']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    phase: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Contexts'] = sa_relationship(back_populates='phase_items')

class contexts_PhenotypeMap(EntityBase, Base):
    __tablename__ = 'contexts_phenotype'

    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['context_raw'], ['primary.contexts.context_raw']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    phenotype: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Contexts'] = sa_relationship(back_populates='phenotype_items')

class contexts_SettingMap(EntityBase, Base):
    __tablename__ = 'contexts_setting'

    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['context_raw'], ['primary.contexts.context_raw']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    setting: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Contexts'] = sa_relationship(back_populates='setting_items')

class contexts_Stage_or_statusMap(EntityBase, Base):
    __tablename__ = 'contexts_stage_or_status'

    context_raw: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['context_raw'], ['primary.contexts.context_raw']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    stage_or_status: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Contexts'] = sa_relationship(back_populates='stage_or_status_items')

class Drugs(EntityBase, Base):
    __tablename__ = 'drugs'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'drugs.csv'
    natural_key_columns = ['drug_cui']
    source_defined_keys: list[str] = ['drug', 'drug_cui']
    identity_keys: list[str] = ['drug_cui']
    denormalised_columns: list[str] = ['atc', 'canmed_major_class', 'canmed_major_class_cui', 'canmed_minor_class', 'canmed_minor_class_cui']
    derived_columns: list[str] = []
    chains = [{'name': 'canmed_pairs', 'columns': ('canmed_major_class', 'canmed_major_class_cui'), 'fields': ('canmed_major_class', 'canmed_major_class_cui'), 'slot': None}]
    canmed_major_class_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    canmed_major_class_cui_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    enum_lookup: dict[str, type] = {
        'atc': Drugs_AtcEnum,
        'class_type': Drugs_Class_typeEnum,
        'sact': Drugs_SactEnum,
    }

    __table_args__ = (
        sa.UniqueConstraint('drug_cui', name='uq_drugs_natural_key'),
        {'schema': 'primary'},
    )

    class_type: Mapped[Drugs_Class_typeEnum] = mapped_column(hemonc_enum(Drugs_Class_typeEnum), nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    drug: Mapped[str] = mapped_column(String(255), nullable=False)
    drug_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    drug_inn: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    investigational: Mapped[bool] = mapped_column(Boolean, nullable=False)
    main_class: Mapped[str] = mapped_column(String(255), nullable=False)
    multiagent: Mapped[bool] = mapped_column(Boolean, nullable=False)
    ncit: Mapped[str] = mapped_column(String(255), nullable=False)
    sact: Mapped[Drugs_SactEnum] = mapped_column(hemonc_enum(Drugs_SactEnum), nullable=False)

    normalisation_groups: list[list[str]] = [
        ['canmed_major_class', 'canmed_major_class_cui'],
    ]
    atc_items: Mapped[list['drugs_AtcMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='drugs_AtcMap.position')
    canmed_major_class_items: Mapped[list['drugs_Canmed_major_classMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan')
    canmed_major_class_cui_items: Mapped[list['drugs_Canmed_major_class_cuiMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan')
    canmed_minor_class_items: Mapped[list['drugs_Canmed_minor_classMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='drugs_Canmed_minor_classMap.position')
    canmed_minor_class_cui_items: Mapped[list['drugs_Canmed_minor_class_cuiMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='drugs_Canmed_minor_class_cuiMap.position')

class drugs_AtcMap(EntityBase, Base):
    __tablename__ = 'drugs_atc'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    atc: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Drugs'] = sa_relationship(back_populates='atc_items')

class drugs_Canmed_major_classMap(EntityBase, Base):
    __tablename__ = 'drugs_canmed_major_class'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    canmed_major_class: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False)

    parent: Mapped['Drugs'] = sa_relationship(back_populates='canmed_major_class_items')

class drugs_Canmed_major_class_cuiMap(EntityBase, Base):
    __tablename__ = 'drugs_canmed_major_class_cui'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    canmed_major_class_cui: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False)

    parent: Mapped['Drugs'] = sa_relationship(back_populates='canmed_major_class_cui_items')

class drugs_Canmed_minor_classMap(EntityBase, Base):
    __tablename__ = 'drugs_canmed_minor_class'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    canmed_minor_class: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Drugs'] = sa_relationship(back_populates='canmed_minor_class_items')

class drugs_Canmed_minor_class_cuiMap(EntityBase, Base):
    __tablename__ = 'drugs_canmed_minor_class_cui'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    canmed_minor_class_cui: Mapped[int] = mapped_column(BigInteger, primary_key=False, nullable=False)

    parent: Mapped['Drugs'] = sa_relationship(back_populates='canmed_minor_class_cui_items')

class drugs_CanmedPairs(EntityBase, Base):
    __tablename__ = 'drugs_canmed_pairs'
    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.drugs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    aligned: Mapped[bool] = mapped_column(Boolean, nullable=False)
    canmed_major_class: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    canmed_major_class_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    canmed_major_class_cui_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class Exclusions(EntityBase, Base):
    __tablename__ = 'exclusions'
    filename = 'exclusions.csv'
    natural_key_columns = ['pmid']
    source_defined_keys: list[str] = ['pmid']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['title']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'rev1': Exclusions_Rev1Enum,
        'rev2': Exclusions_Rev2Enum,
    }

    __table_args__ = {'schema': 'primary'}
    date_added: Mapped[str] = mapped_column(String(255), nullable=False)
    pmid: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    reason: Mapped[str] = mapped_column(String(255), nullable=False)
    rev1: Mapped[Exclusions_Rev1Enum] = mapped_column(hemonc_enum(Exclusions_Rev1Enum), nullable=False)
    rev2: Mapped[Optional[Exclusions_Rev2Enum]] = mapped_column(hemonc_enum(Exclusions_Rev2Enum), nullable=True)
    rev3: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    year: Mapped[str] = mapped_column(String(255), nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    title_items: Mapped[list['exclusions_TitleMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='exclusions_TitleMap.position')
    pmid_obj: Mapped[Optional['Inclusions']] = sa_relationship(
        'Inclusions',
        primaryjoin="Exclusions.pmid == foreign(Inclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )


class exclusions_TitleMap(EntityBase, Base):
    __tablename__ = 'exclusions_title'

    pmid: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['pmid'], ['primary.exclusions.pmid']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Exclusions'] = sa_relationship(back_populates='title_items')

class HemoncClasses(EntityBase, Base):
    __tablename__ = 'hemonc_classes'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'hemonc_classes.csv'
    natural_key_columns = ['concept_class_id']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['secondary_home_as_cui', 'secondary_home_as_string']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'class_type': HemoncClasses_Class_typeEnum,
        'domain': HemoncClasses_DomainEnum,
        'omopdomain_id': HemoncClasses_Omopdomain_idEnum,
        'omopstandard_concept': HemoncClasses_Omopstandard_conceptEnum,
    }

    __table_args__ = {'schema': 'primary'}
    class_type: Mapped[HemoncClasses_Class_typeEnum] = mapped_column(hemonc_enum(HemoncClasses_Class_typeEnum), nullable=False)
    concept_class_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    date_added: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    date_deprecated: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[Optional[HemoncClasses_DomainEnum]] = mapped_column(hemonc_enum(HemoncClasses_DomainEnum), nullable=True)
    in_ohdsi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    omopdomain_id: Mapped[Optional[HemoncClasses_Omopdomain_idEnum]] = mapped_column(hemonc_enum(HemoncClasses_Omopdomain_idEnum), nullable=True)
    omopstandard_concept: Mapped[Optional[HemoncClasses_Omopstandard_conceptEnum]] = mapped_column(hemonc_enum(HemoncClasses_Omopstandard_conceptEnum), nullable=True)
    primary_field: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    primary_table: Mapped[str] = mapped_column(String(255), nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    secondary_home_as_cui_items: Mapped[list['hemonc_classes_Secondary_home_as_cuiMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='hemonc_classes_Secondary_home_as_cuiMap.position')
    secondary_home_as_string_items: Mapped[list['hemonc_classes_Secondary_home_as_stringMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='hemonc_classes_Secondary_home_as_stringMap.position')

class hemonc_classes_Secondary_home_as_cuiMap(EntityBase, Base):
    __tablename__ = 'hemonc_classes_secondary_home_as_cui'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.hemonc_classes.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    secondary_home_as_cui: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['HemoncClasses'] = sa_relationship(back_populates='secondary_home_as_cui_items')

class hemonc_classes_Secondary_home_as_stringMap(EntityBase, Base):
    __tablename__ = 'hemonc_classes_secondary_home_as_string'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.hemonc_classes.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    secondary_home_as_string: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['HemoncClasses'] = sa_relationship(back_populates='secondary_home_as_string_items')

class HemoncRels(EntityBase, Base):
    __tablename__ = 'hemonc_rels'
    filename = 'hemonc_rels.csv'
    natural_key_columns = ['relationship_id']
    source_defined_keys: list[str] = ['relationship_id']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'in_ohdsi': HemoncRels_In_ohdsiEnum,
    }

    __table_args__ = {'schema': 'primary'}
    date_added: Mapped[str] = mapped_column(String(255), nullable=False)
    date_deprecated: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    heritable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    in_ohdsi: Mapped[HemoncRels_In_ohdsiEnum] = mapped_column(hemonc_enum(HemoncRels_In_ohdsiEnum), nullable=False)
    relationship_id: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')

    normalisation_groups: list[list[str]] = [
    ]

class Inclusions(EntityBase, Base):
    __tablename__ = 'inclusions'
    filename = 'inclusions.csv'
    natural_key_columns = ['pmid']
    source_defined_keys: list[str] = ['pmid']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['ref_type']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'reason': Inclusions_ReasonEnum,
    }

    __table_args__ = {'schema': 'primary'}
    date_added: Mapped[str] = mapped_column(String(255), nullable=False)
    pmid: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, default=-1)
    reason: Mapped[Inclusions_ReasonEnum] = mapped_column(hemonc_enum(Inclusions_ReasonEnum), nullable=False)
    reason_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    ref_type_items: Mapped[list['inclusions_Ref_typeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='inclusions_Ref_typeMap.position')
    pmid_obj: Mapped[Optional['Exclusions']] = sa_relationship(
        'Exclusions',
        primaryjoin="Inclusions.pmid == foreign(Exclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )


class inclusions_Ref_typeMap(EntityBase, Base):
    __tablename__ = 'inclusions_ref_type'

    pmid: Mapped[int] = mapped_column(BigInteger, primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['pmid'], ['primary.inclusions.pmid']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    ref_type: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Inclusions'] = sa_relationship(back_populates='ref_type_items')

class Indications(EntityBase, Base):
    __tablename__ = 'indications'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'indications.csv'
    natural_key_columns = ['component_cui', 'condition_cui', 'regulator', 'withdrawn', 'stage', 'status', 'stage_or_status', 'age', 'ineligibility', 'prior_therapy', 'with_field', 'biomarker', 'biomarker_finding', 'study', 'substudy']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = ['component_cui']
    denormalised_columns: list[str] = ['clinical_phenotype', 'context', 'prior_therapy_negation', 'prior_therapy_setting', 'response_contingency', 'risk_stratification']
    derived_columns: list[str] = []
    chains = [{'name': 'biomarker_slots', 'columns': ('biomarker', 'biomarker_finding', 'biomarker_type'), 'fields': ('biomarker', 'biomarker_finding', 'biomarker_type'), 'slot': 1}, {'name': 'biomarker_slots', 'columns': ('biomarker2', 'biomarker2_finding', 'biomarker2_type'), 'fields': ('biomarker', 'biomarker_finding', 'biomarker_type'), 'slot': 2}, {'name': 'biomarker_slots', 'columns': ('biomarker3', 'biomarker3_finding', 'biomarker3_type'), 'fields': ('biomarker', 'biomarker_finding', 'biomarker_type'), 'slot': 3}, {'name': 'biomarker_slots', 'columns': ('biomarker4', 'biomarker4_finding', 'biomarker4_type'), 'fields': ('biomarker', 'biomarker_finding', 'biomarker_type'), 'slot': 4}, {'name': 'regimen_links', 'columns': ('with_field', 'regimen', 'regimen_cui'), 'fields': ('with_field', 'regimen', 'regimen_cui'), 'slot': None}]
    biomarker_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker2_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker2_finding_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker2_type_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker3_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker3_finding_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker3_type_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker4_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker4_finding_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker4_type_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker_finding_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker_type_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen_cui_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    with_field_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    enum_lookup: dict[str, type] = {
        'age': Indications_AgeEnum,
        'age_unit': Indications_Age_unitEnum,
        'biomarker2': Indications_Biomarker2Enum,
        'biomarker2_finding': Indications_Biomarker2_findingEnum,
        'biomarker2_type': Indications_Biomarker2_typeEnum,
        'biomarker3': Indications_Biomarker3Enum,
        'biomarker3_finding': Indications_Biomarker3_findingEnum,
        'biomarker3_type': Indications_Biomarker3_typeEnum,
        'biomarker4': Indications_Biomarker4Enum,
        'biomarker4_finding': Indications_Biomarker4_findingEnum,
        'biomarker4_type': Indications_Biomarker4_typeEnum,
        'biomarker_finding': Indications_Biomarker_findingEnum,
        'biomarker_type': Indications_Biomarker_typeEnum,
        'disease_duration': Indications_Disease_durationEnum,
        'exposure_phenotype': Indications_Exposure_phenotypeEnum,
        'grade': Indications_GradeEnum,
        'menopausal_status': Indications_Menopausal_statusEnum,
        'note': Indications_NoteEnum,
        'prior_therapy_negation': Indications_Prior_therapy_negationEnum,
        'regulator': Indications_RegulatorEnum,
        'resectability': Indications_ResectabilityEnum,
        'sex': Indications_SexEnum,
        'status': Indications_StatusEnum,
        'weight_unit': Indications_Weight_unitEnum,
    }

    __table_args__ = {'schema': 'primary'}
    accelerated: Mapped[bool] = mapped_column(Boolean, nullable=False)
    age: Mapped[Optional[Indications_AgeEnum]] = mapped_column(hemonc_enum(Indications_AgeEnum), nullable=True)
    age_lb: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    age_ub: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    age_unit: Mapped[Optional[Indications_Age_unitEnum]] = mapped_column(hemonc_enum(Indications_Age_unitEnum), nullable=True)
    biomarker: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    biomarker2: Mapped[Optional[Indications_Biomarker2Enum]] = mapped_column(hemonc_enum(Indications_Biomarker2Enum), nullable=True)
    biomarker2_finding: Mapped[Optional[Indications_Biomarker2_findingEnum]] = mapped_column(hemonc_enum(Indications_Biomarker2_findingEnum), nullable=True)
    biomarker2_type: Mapped[Optional[Indications_Biomarker2_typeEnum]] = mapped_column(hemonc_enum(Indications_Biomarker2_typeEnum), nullable=True)
    biomarker3: Mapped[Optional[Indications_Biomarker3Enum]] = mapped_column(hemonc_enum(Indications_Biomarker3Enum), nullable=True)
    biomarker3_finding: Mapped[Optional[Indications_Biomarker3_findingEnum]] = mapped_column(hemonc_enum(Indications_Biomarker3_findingEnum), nullable=True)
    biomarker3_type: Mapped[Optional[Indications_Biomarker3_typeEnum]] = mapped_column(hemonc_enum(Indications_Biomarker3_typeEnum), nullable=True)
    biomarker4: Mapped[Optional[Indications_Biomarker4Enum]] = mapped_column(hemonc_enum(Indications_Biomarker4Enum), nullable=True)
    biomarker4_finding: Mapped[Optional[Indications_Biomarker4_findingEnum]] = mapped_column(hemonc_enum(Indications_Biomarker4_findingEnum), nullable=True)
    biomarker4_type: Mapped[Optional[Indications_Biomarker4_typeEnum]] = mapped_column(hemonc_enum(Indications_Biomarker4_typeEnum), nullable=True)
    biomarker_finding: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    biomarker_type: Mapped[Optional[Indications_Biomarker_typeEnum]] = mapped_column(hemonc_enum(Indications_Biomarker_typeEnum), nullable=True)
    component: Mapped[str] = mapped_column(String(255), nullable=False)
    component_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    condition: Mapped[str] = mapped_column(String(255), nullable=False)
    condition_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    disease_duration: Mapped[Optional[Indications_Disease_durationEnum]] = mapped_column(hemonc_enum(Indications_Disease_durationEnum), nullable=True)
    exposure_phenotype: Mapped[Optional[Indications_Exposure_phenotypeEnum]] = mapped_column(hemonc_enum(Indications_Exposure_phenotypeEnum), nullable=True)
    first_in_class: Mapped[bool] = mapped_column(Boolean, nullable=False)
    grade: Mapped[Optional[Indications_GradeEnum]] = mapped_column(hemonc_enum(Indications_GradeEnum), nullable=True)
    ineligibility: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    menopausal_status: Mapped[Optional[Indications_Menopausal_statusEnum]] = mapped_column(hemonc_enum(Indications_Menopausal_statusEnum), nullable=True)
    note: Mapped[Optional[Indications_NoteEnum]] = mapped_column(hemonc_enum(Indications_NoteEnum), nullable=True)
    prior_biomarker: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    prior_therapy: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    regimen_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    regulator: Mapped[Indications_RegulatorEnum] = mapped_column(hemonc_enum(Indications_RegulatorEnum), nullable=False)
    resectability: Mapped[Optional[Indications_ResectabilityEnum]] = mapped_column(hemonc_enum(Indications_ResectabilityEnum), nullable=True)
    sex: Mapped[Optional[Indications_SexEnum]] = mapped_column(hemonc_enum(Indications_SexEnum), nullable=True)
    stage: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    stage_or_status: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    status: Mapped[Optional[Indications_StatusEnum]] = mapped_column(hemonc_enum(Indications_StatusEnum), nullable=True)
    string: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    study: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    study_cui: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    study_yn: Mapped[bool] = mapped_column(Boolean, nullable=False)
    substudy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    substudy_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    time_contingency: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    weight: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    weight_unit: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    with_field: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    withdrawn: Mapped[bool] = mapped_column(Boolean, nullable=False)
    withdrawn_reference_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    date_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    withdrawn_reference_date_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    normalisation_groups: list[list[str]] = [
        ['biomarker', 'biomarker_finding', 'biomarker_type'],
        ['biomarker2', 'biomarker2_finding', 'biomarker2_type'],
        ['biomarker3', 'biomarker3_finding', 'biomarker3_type'],
        ['biomarker4', 'biomarker4_finding', 'biomarker4_type'],
        ['with_field', 'regimen', 'regimen_cui'],
    ]
    clinical_phenotype_items: Mapped[list['indications_Clinical_phenotypeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_Clinical_phenotypeMap.position')
    context_items: Mapped[list['indications_ContextMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_ContextMap.position')
    prior_therapy_negation_items: Mapped[list['indications_Prior_therapy_negationMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_Prior_therapy_negationMap.position')
    prior_therapy_setting_items: Mapped[list['indications_Prior_therapy_settingMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_Prior_therapy_settingMap.position')
    response_contingency_items: Mapped[list['indications_Response_contingencyMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_Response_contingencyMap.position')
    risk_stratification_items: Mapped[list['indications_Risk_stratificationMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='indications_Risk_stratificationMap.position')
    condition_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Indications.condition == foreign(Conditions.condition)",
        lazy='selectin',
        viewonly=True,
    )

    condition_cui_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Indications.condition_cui == foreign(Conditions.condition_cui)",
        lazy='selectin',
        viewonly=True,
    )

    regimen_cui_obj: Mapped[Optional['Regimens']] = sa_relationship(
        'Regimens',
        primaryjoin="Indications.regimen_cui == foreign(Regimens.regimen_cui)",
        lazy='selectin',
        viewonly=True,
    )


class indications_Clinical_phenotypeMap(EntityBase, Base):
    __tablename__ = 'indications_clinical_phenotype'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    clinical_phenotype: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='clinical_phenotype_items')

class indications_ContextMap(EntityBase, Base):
    __tablename__ = 'indications_context'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    context: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='context_items')

class indications_Prior_therapy_negationMap(EntityBase, Base):
    __tablename__ = 'indications_prior_therapy_negation'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    prior_therapy_negation: Mapped[Indications_Prior_therapy_negationEnum] = mapped_column(hemonc_enum(Indications_Prior_therapy_negationEnum), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='prior_therapy_negation_items')

class indications_Prior_therapy_settingMap(EntityBase, Base):
    __tablename__ = 'indications_prior_therapy_setting'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    prior_therapy_setting: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='prior_therapy_setting_items')

class indications_Response_contingencyMap(EntityBase, Base):
    __tablename__ = 'indications_response_contingency'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    response_contingency: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='response_contingency_items')

class indications_Risk_stratificationMap(EntityBase, Base):
    __tablename__ = 'indications_risk_stratification'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    risk_stratification: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Indications'] = sa_relationship(back_populates='risk_stratification_items')

class indications_BiomarkerSlots(EntityBase, Base):
    __tablename__ = 'indications_biomarker_slots'
    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    slot: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    aligned: Mapped[bool] = mapped_column(Boolean, nullable=False)
    biomarker: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker_finding: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    biomarker_type: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class indications_RegimenLinks(EntityBase, Base):
    __tablename__ = 'indications_regimen_links'
    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.indications.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    aligned: Mapped[bool] = mapped_column(Boolean, nullable=False)
    with_field: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    regimen_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    regimen_cui_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

class Persons(EntityBase, Base):
    __tablename__ = 'persons'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'persons.csv'
    natural_key_columns = ['name', 'person_cui']
    source_defined_keys: list[str] = ['name', 'person_cui']
    identity_keys: list[str] = ['person_cui']
    denormalised_columns: list[str] = ['condition_types', 'conditions', 'location', 'orcid', 'site', 'study_groups', 'study_sponsors']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'gender': Persons_GenderEnum,
        'hyphen_type': Persons_Hyphen_typeEnum,
        'vital_status': Persons_Vital_statusEnum,
    }

    __table_args__ = (
        sa.UniqueConstraint('name', 'person_cui', name='uq_persons_natural_key'),
        {'schema': 'primary'},
    )

    co_authors: Mapped[int] = mapped_column(BigInteger, nullable=False)
    co_authorships: Mapped[int] = mapped_column(BigInteger, nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    first_active_year: Mapped[str] = mapped_column(String(255), nullable=False)
    gender: Mapped[Persons_GenderEnum] = mapped_column(hemonc_enum(Persons_GenderEnum), nullable=False)
    guideline_pubs: Mapped[str] = mapped_column(String(255), nullable=False)
    hyphen_type: Mapped[Optional[Persons_Hyphen_typeEnum]] = mapped_column(hemonc_enum(Persons_Hyphen_typeEnum), nullable=True)
    last_active_year: Mapped[str] = mapped_column(String(255), nullable=False)
    multi_site: Mapped[bool] = mapped_column(Boolean, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    person_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    ph3_studies: Mapped[str] = mapped_column(String(255), nullable=False)
    pivotal_studies: Mapped[str] = mapped_column(String(255), nullable=False)
    senior_pubs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    total_pubs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    vital_status: Mapped[int] = mapped_column(BigInteger, nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    condition_types_items: Mapped[list['persons_Condition_typesMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_Condition_typesMap.position')
    conditions_items: Mapped[list['persons_ConditionsMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_ConditionsMap.position')
    location_items: Mapped[list['persons_LocationMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_LocationMap.position')
    orcid_items: Mapped[list['persons_OrcidMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_OrcidMap.position')
    site_items: Mapped[list['persons_SiteMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_SiteMap.position')
    study_groups_items: Mapped[list['persons_Study_groupsMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_Study_groupsMap.position')
    study_sponsors_items: Mapped[list['persons_Study_sponsorsMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='persons_Study_sponsorsMap.position')
    site_objects: Mapped[list['Sites']] = sa_relationship(
        'Sites',
        secondary=lambda: Base.metadata.tables['primary.persons_site'],
        primaryjoin=lambda: Persons.id == Base.metadata.tables['primary.persons_site'].c.parent_id,
        secondaryjoin=lambda: Sites.site == Base.metadata.tables['primary.persons_site'].c.site,
        lazy='selectin',
        viewonly=True,
    )


class persons_Condition_typesMap(EntityBase, Base):
    __tablename__ = 'persons_condition_types'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    condition_types: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='condition_types_items')

class persons_ConditionsMap(EntityBase, Base):
    __tablename__ = 'persons_conditions'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    conditions: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='conditions_items')

class persons_LocationMap(EntityBase, Base):
    __tablename__ = 'persons_location'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    location: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='location_items')

class persons_OrcidMap(EntityBase, Base):
    __tablename__ = 'persons_orcid'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    orcid: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='orcid_items')

class persons_SiteMap(EntityBase, Base):
    __tablename__ = 'persons_site'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    site: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='site_items')

class persons_Study_groupsMap(EntityBase, Base):
    __tablename__ = 'persons_study_groups'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study_groups: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='study_groups_items')

class persons_Study_sponsorsMap(EntityBase, Base):
    __tablename__ = 'persons_study_sponsors'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.persons.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study_sponsors: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Persons'] = sa_relationship(back_populates='study_sponsors_items')

class Refs(EntityBase, Base):
    __tablename__ = 'refs'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'refs.csv'
    natural_key_columns = ['study_cui', 'substudy_cui', 'condition_cui', 'biomarker_finding', 'pmid']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['title']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'ref_type': Refs_Ref_typeEnum,
    }

    __table_args__ = {'schema': 'primary'}
    biblio: Mapped[str] = mapped_column(String(255), nullable=False)
    biomarker_finding: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    citations: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    citations_as_of: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    condition: Mapped[str] = mapped_column(String(255), nullable=False)
    condition_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    doi: Mapped[str] = mapped_column(String(255), nullable=False)
    errata: Mapped[bool] = mapped_column(Boolean, nullable=False)
    journal: Mapped[str] = mapped_column(String(255), nullable=False)
    journal_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    pmcid: Mapped[str] = mapped_column(String(255), nullable=False)
    pmid: Mapped[int] = mapped_column(BigInteger, nullable=False)
    prop_valid_aff_city: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    prop_valid_aff_country: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    prop_valid_aff_region: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    prop_valid_aff_site: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pub_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    ref_type: Mapped[str] = mapped_column(String(255), nullable=False)
    reference: Mapped[str] = mapped_column(String(255), nullable=False)
    reference_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    study: Mapped[str] = mapped_column(String(255), nullable=False)
    study_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    substudy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    substudy_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    url: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    title_items: Mapped[list['refs_TitleMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='refs_TitleMap.position')
    condition_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Refs.condition == foreign(Conditions.condition)",
        lazy='selectin',
        viewonly=True,
    )

    condition_cui_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Refs.condition_cui == foreign(Conditions.condition_cui)",
        lazy='selectin',
        viewonly=True,
    )

    pmid_exclusions_obj: Mapped[Optional['Exclusions']] = sa_relationship(
        'Exclusions',
        primaryjoin="Refs.pmid == foreign(Exclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )

    pmid_inclusions_obj: Mapped[Optional['Inclusions']] = sa_relationship(
        'Inclusions',
        primaryjoin="Refs.pmid == foreign(Inclusions.pmid)",
        lazy='selectin',
        viewonly=True,
    )


class refs_TitleMap(EntityBase, Base):
    __tablename__ = 'refs_title'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.refs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    title: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Refs'] = sa_relationship(back_populates='title_items')

class Regimens(EntityBase, Base):
    __tablename__ = 'regimens'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'regimens.csv'
    natural_key_columns = ['regimen_cui']
    source_defined_keys: list[str] = ['regimen_name', 'regimen_cui']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'all_sact_fda': Regimens_All_sact_fdaEnum,
        'highest_evidence': Regimens_Highest_evidenceEnum,
        'regimen_type': Regimens_Regimen_typeEnum,
    }

    __table_args__ = (
        sa.UniqueConstraint('regimen_cui', name='uq_regimens_natural_key'),
        {'schema': 'primary'},
    )

    all_sact_fda: Mapped[Optional[Regimens_All_sact_fdaEnum]] = mapped_column(hemonc_enum(Regimens_All_sact_fdaEnum), nullable=True)
    all_sact_fda_as_of: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    components: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    contains_rt: Mapped[bool] = mapped_column(Boolean, nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    first_studied: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    highest_evidence: Mapped[Regimens_Highest_evidenceEnum] = mapped_column(hemonc_enum(Regimens_Highest_evidenceEnum), nullable=False)
    last_published: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    map_ncit: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    regimen_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    regimen_name: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen_type: Mapped[Regimens_Regimen_typeEnum] = mapped_column(hemonc_enum(Regimens_Regimen_typeEnum), nullable=False)
    sact: Mapped[bool] = mapped_column(Boolean, nullable=False)
    sact_modalities: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    studies: Mapped[int] = mapped_column(BigInteger, nullable=False)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    variant_count: Mapped[int] = mapped_column(BigInteger, nullable=False)
    variant_count_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    all_sact_fda_as_of_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]

class SigBranchTypes(EntityBase, Base):
    __tablename__ = 'sig_branch_types'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'sig_branch_types.csv'
    natural_key_columns = ['value']
    source_defined_keys: list[str] = ['value']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {}

    __table_args__ = {'schema': 'primary'}
    description: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    value: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    normalisation_groups: list[list[str]] = [
    ]

class Sigs(EntityBase, Base):
    __tablename__ = 'sigs'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'sigs.csv'
    natural_key_columns = ['variant_cui', 'portion', 'component_cui', 'subcomponent_cui', 'frequency_cui', 'timing_sequence', 'step_number']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['seq_rel', 'seq_rel_what', 'seq_rel_when', 'seq_rel_when_unit', 'study']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'class_field': Sigs_Class_fieldEnum,
        'component_role': Sigs_Component_roleEnum,
        'cycle_length_unit': Sigs_Cycle_length_unitEnum,
        'dosecapunit': Sigs_DosecapunitEnum,
        'durationunit': Sigs_DurationunitEnum,
        'frequency': Sigs_FrequencyEnum,
        'phase': Sigs_PhaseEnum,
        'route': Sigs_RouteEnum,
        'seq_rel': Sigs_Seq_relEnum,
        'seq_rel_what_modifier': Sigs_Seq_rel_what_modifierEnum,
        'seq_rel_when_unit': Sigs_Seq_rel_when_unitEnum,
        'sequence': Sigs_SequenceEnum,
        'step_number': Sigs_Step_numberEnum,
        'subcomponent': Sigs_SubcomponentEnum,
        'targetleveltype': Sigs_TargetleveltypeEnum,
        'targetlevelunit': Sigs_TargetlevelunitEnum,
    }

    __table_args__ = {'schema': 'primary'}
    alldays: Mapped[str] = mapped_column(String(255), nullable=False)
    class_field: Mapped[Optional[Sigs_Class_fieldEnum]] = mapped_column(hemonc_enum(Sigs_Class_fieldEnum), nullable=True)
    component: Mapped[str] = mapped_column(String(255), nullable=False)
    component_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    component_role: Mapped[Sigs_Component_roleEnum] = mapped_column(hemonc_enum(Sigs_Component_roleEnum), nullable=False)
    cycle_length_lb: Mapped[str] = mapped_column(String(255), nullable=False)
    cycle_length_ub: Mapped[str] = mapped_column(String(255), nullable=False)
    cycle_length_unit: Mapped[Sigs_Cycle_length_unitEnum] = mapped_column(hemonc_enum(Sigs_Cycle_length_unitEnum), nullable=False)
    cyclesigs: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    cyclesigs_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    divided: Mapped[bool] = mapped_column(Boolean, nullable=False)
    dosecapnum: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    dosecapunit: Mapped[Optional[Sigs_DosecapunitEnum]] = mapped_column(hemonc_enum(Sigs_DosecapunitEnum), nullable=True)
    dosecapunit_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    dosemaxnum: Mapped[str] = mapped_column(String(255), nullable=False)
    doseminnum: Mapped[str] = mapped_column(String(255), nullable=False)
    doseunit: Mapped[str] = mapped_column(String(255), nullable=False)
    doseunit_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    durationmaxnum: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    durationminnum: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    durationunit: Mapped[Optional[Sigs_DurationunitEnum]] = mapped_column(hemonc_enum(Sigs_DurationunitEnum), nullable=True)
    durationunit_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    frequency: Mapped[Sigs_FrequencyEnum] = mapped_column(hemonc_enum(Sigs_FrequencyEnum), nullable=False)
    frequency_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    inparens: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phase: Mapped[Optional[Sigs_PhaseEnum]] = mapped_column(hemonc_enum(Sigs_PhaseEnum), nullable=True)
    phase_step: Mapped[int] = mapped_column(BigInteger, nullable=False)
    portion: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    route: Mapped[Sigs_RouteEnum] = mapped_column(hemonc_enum(Sigs_RouteEnum), nullable=False)
    route_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    seq_rel_what_modifier: Mapped[Optional[Sigs_Seq_rel_what_modifierEnum]] = mapped_column(hemonc_enum(Sigs_Seq_rel_what_modifierEnum), nullable=True)
    sequence: Mapped[Optional[Sigs_SequenceEnum]] = mapped_column(hemonc_enum(Sigs_SequenceEnum), nullable=True)
    step_number: Mapped[str] = mapped_column(String(255), nullable=False)
    subcomponent: Mapped[Sigs_SubcomponentEnum] = mapped_column(hemonc_enum(Sigs_SubcomponentEnum), nullable=False)
    subcomponent_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    tail: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    targetlevel: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    targetleveltype: Mapped[Optional[Sigs_TargetleveltypeEnum]] = mapped_column(hemonc_enum(Sigs_TargetleveltypeEnum), nullable=True)
    targetlevelunit: Mapped[Optional[Sigs_TargetlevelunitEnum]] = mapped_column(hemonc_enum(Sigs_TargetlevelunitEnum), nullable=True)
    targetlevelunit_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    timing: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    timing_sequence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    variant: Mapped[str] = mapped_column(String(255), nullable=False)
    variant_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    seq_rel_items: Mapped[list['sigs_Seq_relMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sigs_Seq_relMap.position')
    seq_rel_what_items: Mapped[list['sigs_Seq_rel_whatMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sigs_Seq_rel_whatMap.position')
    seq_rel_when_items: Mapped[list['sigs_Seq_rel_whenMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sigs_Seq_rel_whenMap.position')
    seq_rel_when_unit_items: Mapped[list['sigs_Seq_rel_when_unitMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sigs_Seq_rel_when_unitMap.position')
    study_items: Mapped[list['sigs_StudyMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sigs_StudyMap.position')
    regimen_cui_obj: Mapped[Optional['Regimens']] = sa_relationship(
        'Regimens',
        primaryjoin="Sigs.regimen_cui == foreign(Regimens.regimen_cui)",
        lazy='selectin',
        viewonly=True,
    )

    study_objects: Mapped[list['Studies']] = sa_relationship(
        'Studies',
        secondary=lambda: Base.metadata.tables['primary.sigs_study'],
        primaryjoin=lambda: Sigs.id == Base.metadata.tables['primary.sigs_study'].c.parent_id,
        secondaryjoin=lambda: sa.or_(Studies.study == Base.metadata.tables['primary.sigs_study'].c.study, Studies.study + '--' + Studies.substudy == Base.metadata.tables['primary.sigs_study'].c.study),
        lazy='selectin',
        viewonly=True,
    )


class sigs_Seq_relMap(EntityBase, Base):
    __tablename__ = 'sigs_seq_rel'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.sigs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    seq_rel: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sigs'] = sa_relationship(back_populates='seq_rel_items')

class sigs_Seq_rel_whatMap(EntityBase, Base):
    __tablename__ = 'sigs_seq_rel_what'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.sigs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    seq_rel_what: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sigs'] = sa_relationship(back_populates='seq_rel_what_items')

class sigs_Seq_rel_whenMap(EntityBase, Base):
    __tablename__ = 'sigs_seq_rel_when'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.sigs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    seq_rel_when: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sigs'] = sa_relationship(back_populates='seq_rel_when_items')

class sigs_Seq_rel_when_unitMap(EntityBase, Base):
    __tablename__ = 'sigs_seq_rel_when_unit'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.sigs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    seq_rel_when_unit: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sigs'] = sa_relationship(back_populates='seq_rel_when_unit_items')

class sigs_StudyMap(EntityBase, Base):
    __tablename__ = 'sigs_study'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.sigs.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sigs'] = sa_relationship(back_populates='study_items')

class Sites(EntityBase, Base):
    __tablename__ = 'sites'
    filename = 'sites.csv'
    natural_key_columns = ['site']
    source_defined_keys: list[str] = ['site']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['city', 'country', 'region', 'ror_city', 'ror_country']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'designation': Sites_DesignationEnum,
        'site_type': Sites_Site_typeEnum,
    }

    __table_args__ = {'schema': 'primary'}
    city_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    count: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    country_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    designation: Mapped[Optional[Sites_DesignationEnum]] = mapped_column(hemonc_enum(Sites_DesignationEnum), nullable=True)
    flag: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    openalex_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ror_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ror_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    site: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    site_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    site_type: Mapped[Optional[Sites_Site_typeEnum]] = mapped_column(hemonc_enum(Sites_Site_typeEnum), nullable=True)
    valid: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    city_items: Mapped[list['sites_CityMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sites_CityMap.position')
    country_items: Mapped[list['sites_CountryMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sites_CountryMap.position')
    region_items: Mapped[list['sites_RegionMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sites_RegionMap.position')
    ror_city_items: Mapped[list['sites_Ror_cityMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sites_Ror_cityMap.position')
    ror_country_items: Mapped[list['sites_Ror_countryMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='sites_Ror_countryMap.position')

class sites_CityMap(EntityBase, Base):
    __tablename__ = 'sites_city'

    site: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['site'], ['primary.sites.site']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    city: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sites'] = sa_relationship(back_populates='city_items')

class sites_CountryMap(EntityBase, Base):
    __tablename__ = 'sites_country'

    site: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['site'], ['primary.sites.site']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    country: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sites'] = sa_relationship(back_populates='country_items')

class sites_RegionMap(EntityBase, Base):
    __tablename__ = 'sites_region'

    site: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['site'], ['primary.sites.site']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    region: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sites'] = sa_relationship(back_populates='region_items')

class sites_Ror_cityMap(EntityBase, Base):
    __tablename__ = 'sites_ror_city'

    site: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['site'], ['primary.sites.site']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    ror_city: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sites'] = sa_relationship(back_populates='ror_city_items')

class sites_Ror_countryMap(EntityBase, Base):
    __tablename__ = 'sites_ror_country'

    site: Mapped[str] = mapped_column(String(255), primary_key=True)

    __table_args__ = (
        ForeignKeyConstraint(['site'], ['primary.sites.site']),
        {'schema': 'primary'},
    )
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    ror_country: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Sites'] = sa_relationship(back_populates='ror_country_items')

class Studies(EntityBase, Base):
    __tablename__ = 'studies'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'studies.csv'
    natural_key_columns = ['study_cui', 'substudy_cui', 'condition_cui', 'biomarker_finding']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = ['study']
    denormalised_columns: list[str] = ['intent', 'sponsor', 'study_group']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'intent': Studies_IntentEnum,
        'phase': Studies_PhaseEnum,
        'registry': Studies_RegistryEnum,
        'sponsor_type': Studies_Sponsor_typeEnum,
        'study_design': Studies_Study_designEnum,
    }

    __table_args__ = {'schema': 'primary'}
    biomarker_finding: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    carp: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    condition: Mapped[str] = mapped_column(String(255), nullable=False)
    condition_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    earp: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    end: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    enrollment: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phase: Mapped[str] = mapped_column(String(255), nullable=False)
    pubs_in_hemonc: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    reg_study: Mapped[bool] = mapped_column(Boolean, nullable=False)
    registry: Mapped[Optional[Studies_RegistryEnum]] = mapped_column(hemonc_enum(Studies_RegistryEnum), nullable=True)  # type: ignore[misc,assignment]  # collides with DeclarativeBase ClassVar
    sact: Mapped[bool] = mapped_column(Boolean, nullable=False)
    sponsor_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    sponsor_type: Mapped[Optional[Studies_Sponsor_typeEnum]] = mapped_column(hemonc_enum(Studies_Sponsor_typeEnum), nullable=True)
    start: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    study: Mapped[str] = mapped_column(String(255), nullable=False)
    study_arms: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    study_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    study_design: Mapped[Studies_Study_designEnum] = mapped_column(hemonc_enum(Studies_Study_designEnum), nullable=False)
    study_design_imputed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    substudy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    substudy_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    trial_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    unreg_study: Mapped[bool] = mapped_column(Boolean, nullable=False)
    start_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    end_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    intent_items: Mapped[list['studies_IntentMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='studies_IntentMap.position')
    sponsor_items: Mapped[list['studies_SponsorMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='studies_SponsorMap.position')
    study_group_items: Mapped[list['studies_Study_groupMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='studies_Study_groupMap.position')
    condition_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Studies.condition == foreign(Conditions.condition)",
        lazy='selectin',
        viewonly=True,
    )

    condition_cui_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="Studies.condition_cui == foreign(Conditions.condition_cui)",
        lazy='selectin',
        viewonly=True,
    )


class studies_IntentMap(EntityBase, Base):
    __tablename__ = 'studies_intent'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.studies.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    intent: Mapped[Studies_IntentEnum] = mapped_column(hemonc_enum(Studies_IntentEnum), primary_key=False, nullable=False)

    parent: Mapped['Studies'] = sa_relationship(back_populates='intent_items')

class studies_SponsorMap(EntityBase, Base):
    __tablename__ = 'studies_sponsor'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.studies.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    sponsor: Mapped[str] = mapped_column(Text, primary_key=False, nullable=False)

    parent: Mapped['Studies'] = sa_relationship(back_populates='sponsor_items')

class studies_Study_groupMap(EntityBase, Base):
    __tablename__ = 'studies_study_group'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.studies.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study_group: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Studies'] = sa_relationship(back_populates='study_group_items')

class StudyResults(EntityBase, Base):
    __tablename__ = 'study_results'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'study_results.csv'
    natural_key_columns = ['study_cui', 'substudy_cui', 'condition_cui', 'biomarker_finding', 'context', 'regimen', 'r_modifier', 'comparator', 'c_modifier', 'endpoint', 'metric', 'metric_version']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['comparator_code']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'arm_type': StudyResults_Arm_typeEnum,
        'comparator_code': StudyResults_Comparator_codeEnum,
        'endpoint_class': StudyResults_Endpoint_classEnum,
        'endpoint_group': StudyResults_Endpoint_groupEnum,
        'endpoint_type': StudyResults_Endpoint_typeEnum,
        'intent': StudyResults_IntentEnum,
        'landmark_unit': StudyResults_Landmark_unitEnum,
        'metric_unit': StudyResults_Metric_unitEnum,
        'p_value': StudyResults_P_valueEnum,
        'statistic': StudyResults_StatisticEnum,
    }

    __table_args__ = {'schema': 'primary'}
    arm_type: Mapped[Optional[StudyResults_Arm_typeEnum]] = mapped_column(hemonc_enum(StudyResults_Arm_typeEnum), nullable=True)
    biomarker_finding: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    c_modifier: Mapped[str] = mapped_column(String(255), nullable=False)
    comparator: Mapped[str] = mapped_column(Text, nullable=False)
    condition: Mapped[str] = mapped_column(String(255), nullable=False)
    condition_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    context: Mapped[str] = mapped_column(String(255), nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    efficacy: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    endpoint: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    endpoint_class: Mapped[Optional[StudyResults_Endpoint_classEnum]] = mapped_column(hemonc_enum(StudyResults_Endpoint_classEnum), nullable=True)
    endpoint_group: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    endpoint_type: Mapped[Optional[StudyResults_Endpoint_typeEnum]] = mapped_column(hemonc_enum(StudyResults_Endpoint_typeEnum), nullable=True)
    error: Mapped[bool] = mapped_column(Boolean, nullable=False)
    est_ci: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    est_lb: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    est_ub: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    estimate: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    intent: Mapped[StudyResults_IntentEnum] = mapped_column(hemonc_enum(StudyResults_IntentEnum), nullable=False)
    landmark_event: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    landmark_num: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    landmark_unit: Mapped[Optional[StudyResults_Landmark_unitEnum]] = mapped_column(hemonc_enum(StudyResults_Landmark_unitEnum), nullable=True)
    metric: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_ci: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_lb: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_num_that_arm: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_num_this_arm: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_ub: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    metric_unit: Mapped[Optional[StudyResults_Metric_unitEnum]] = mapped_column(hemonc_enum(StudyResults_Metric_unitEnum), nullable=True)
    metric_version: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    p_value: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    r_modifier: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    statistic: Mapped[Optional[StudyResults_StatisticEnum]] = mapped_column(hemonc_enum(StudyResults_StatisticEnum), nullable=True)
    study: Mapped[str] = mapped_column(String(255), nullable=False)
    study_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    substudy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    substudy_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    toxicity: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    normalisation_groups: list[list[str]] = [
    ]
    comparator_code_items: Mapped[list['study_results_Comparator_codeMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='study_results_Comparator_codeMap.position')
    condition_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="StudyResults.condition == foreign(Conditions.condition)",
        lazy='selectin',
        viewonly=True,
    )

    condition_cui_obj: Mapped[Optional['Conditions']] = sa_relationship(
        'Conditions',
        primaryjoin="StudyResults.condition_cui == foreign(Conditions.condition_cui)",
        lazy='selectin',
        viewonly=True,
    )

    regimen_cui_obj: Mapped[Optional['Regimens']] = sa_relationship(
        'Regimens',
        primaryjoin="StudyResults.regimen_cui == foreign(Regimens.regimen_cui)",
        lazy='selectin',
        viewonly=True,
    )


class study_results_Comparator_codeMap(EntityBase, Base):
    __tablename__ = 'study_results_comparator_code'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.study_results.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    comparator_code: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['StudyResults'] = sa_relationship(back_populates='comparator_code_items')

class Units(EntityBase, Base):
    __tablename__ = 'units'
    filename = 'units.csv'
    natural_key_columns = ['unit']
    source_defined_keys: list[str] = ['unit', 'concept_code']
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {}

    __table_args__ = {'schema': 'primary'}
    concept_code: Mapped[int] = mapped_column(BigInteger, nullable=False)
    date_added: Mapped[str] = mapped_column(String(255), nullable=False)
    fixed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    parameterbased: Mapped[bool] = mapped_column(Boolean, nullable=False)
    timebased: Mapped[bool] = mapped_column(Boolean, nullable=False)
    unit: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    unit_type: Mapped[str] = mapped_column(String(255), nullable=False)

    normalisation_groups: list[list[str]] = [
    ]

class VariantEligibility(EntityBase, Base):
    __tablename__ = 'variant_eligibility'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'variant_eligibility.csv'
    natural_key_columns = ['variant_cui', 'logic_count']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = ['study']
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'subtype': VariantEligibility_SubtypeEnum,
        'unit': VariantEligibility_UnitEnum,
    }

    __table_args__ = {'schema': 'primary'}
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    logic: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    logic_count: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    regimen: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    string: Mapped[str] = mapped_column(String(255), nullable=False)
    subtype: Mapped[Optional[VariantEligibility_SubtypeEnum]] = mapped_column(hemonc_enum(VariantEligibility_SubtypeEnum), nullable=True)
    temp: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    type: Mapped[str] = mapped_column(String(255), nullable=False)
    unit: Mapped[Optional[VariantEligibility_UnitEnum]] = mapped_column(hemonc_enum(VariantEligibility_UnitEnum), nullable=True)
    unit_cui: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    variant_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    study_items: Mapped[list['variant_eligibility_StudyMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='variant_eligibility_StudyMap.position')
    regimen_cui_obj: Mapped[Optional['Regimens']] = sa_relationship(
        'Regimens',
        primaryjoin="VariantEligibility.regimen_cui == foreign(Regimens.regimen_cui)",
        lazy='selectin',
        viewonly=True,
    )

    unit_obj: Mapped[Optional['Units']] = sa_relationship(
        'Units',
        primaryjoin="VariantEligibility.unit == foreign(Units.unit)",
        lazy='selectin',
        viewonly=True,
    )

    study_objects: Mapped[list['Studies']] = sa_relationship(
        'Studies',
        secondary=lambda: Base.metadata.tables['primary.variant_eligibility_study'],
        primaryjoin=lambda: VariantEligibility.id == Base.metadata.tables['primary.variant_eligibility_study'].c.parent_id,
        secondaryjoin=lambda: sa.or_(Studies.study == Base.metadata.tables['primary.variant_eligibility_study'].c.study, Studies.study + '--' + Studies.substudy == Base.metadata.tables['primary.variant_eligibility_study'].c.study),
        lazy='selectin',
        viewonly=True,
    )


class variant_eligibility_StudyMap(EntityBase, Base):
    __tablename__ = 'variant_eligibility_study'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.variant_eligibility.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['VariantEligibility'] = sa_relationship(back_populates='study_items')

class Variantblob(EntityBase, Base):
    __tablename__ = 'variantblob'
    filename = 'variant_blob.csv'
    natural_key_columns = ['version', 'chunk']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = []
    denormalised_columns: list[str] = []
    derived_columns: list[str] = []

    enum_lookup: dict[str, type] = {
        'block': Variantblob_BlockEnum,
        'chunk_type': Variantblob_Chunk_typeEnum,
    }

    __table_args__ = {'schema': 'primary'}
    block: Mapped[Variantblob_BlockEnum] = mapped_column(hemonc_enum(Variantblob_BlockEnum), nullable=False)
    chunk: Mapped[str] = mapped_column(String(255), primary_key=True, nullable=False, default='')
    chunk_type: Mapped[Variantblob_Chunk_typeEnum] = mapped_column(hemonc_enum(Variantblob_Chunk_typeEnum), nullable=False)
    date_created: Mapped[str] = mapped_column(String(255), nullable=False)
    date_retired: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    order: Mapped[int] = mapped_column(BigInteger, nullable=False)
    version: Mapped[int] = mapped_column(BigInteger, primary_key=True, nullable=False, default=-1)

    normalisation_groups: list[list[str]] = [
    ]

class Variants(EntityBase, Base):
    __tablename__ = 'variants'
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    filename = 'variants.csv'
    natural_key_columns = ['variant_cui', 'version']
    source_defined_keys: list[str] = []
    identity_keys: list[str] = ['variant_cui']
    denormalised_columns: list[str] = ['blob', 'study', 'tracer']
    derived_columns: list[str] = []
    opaque_columns = ['blob']
    blob_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    enum_lookup: dict[str, type] = {}

    __table_args__ = (
        sa.UniqueConstraint('variant_cui', 'version', name='uq_variants_natural_key'),
        {'schema': 'primary'},
    )

    allsigshavecyclesigs: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshavedose: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshavedoseunit: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshaveduration: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshavedurationunit: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshavefrequency: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshaveroute: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshaveschedule: Mapped[bool] = mapped_column(Boolean, nullable=False)
    allsigshavesequence: Mapped[bool] = mapped_column(Boolean, nullable=False)
    blob_version: Mapped[int] = mapped_column(BigInteger, nullable=False)
    components: Mapped[int] = mapped_column(BigInteger, nullable=False)
    cyclesigs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    date_added: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    date_study_modified: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    date_tracer_modified: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    fullyspecified: Mapped[bool] = mapped_column(Boolean, nullable=False)
    portions: Mapped[int] = mapped_column(BigInteger, nullable=False)
    regimen: Mapped[str] = mapped_column(String(255), nullable=False)
    regimen_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    routes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sigs: Mapped[int] = mapped_column(BigInteger, nullable=False)
    temp: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    variant: Mapped[str] = mapped_column(String(255), nullable=False)
    variant_cui: Mapped[int] = mapped_column(BigInteger, nullable=False)
    version: Mapped[int] = mapped_column(BigInteger, nullable=False)

    normalisation_groups: list[list[str]] = [
    ]
    blob_items: Mapped[list['variants_BlobMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan')
    study_items: Mapped[list['variants_StudyMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='variants_StudyMap.position')
    tracer_items: Mapped[list['variants_TracerMap']] = sa_relationship(back_populates='parent', lazy='selectin', cascade='all, delete-orphan', order_by='variants_TracerMap.position')
    regimen_cui_obj: Mapped[Optional['Regimens']] = sa_relationship(
        'Regimens',
        primaryjoin="Variants.regimen_cui == foreign(Regimens.regimen_cui)",
        lazy='selectin',
        viewonly=True,
    )

    study_objects: Mapped[list['Studies']] = sa_relationship(
        'Studies',
        secondary=lambda: Base.metadata.tables['primary.variants_study'],
        primaryjoin=lambda: Variants.id == Base.metadata.tables['primary.variants_study'].c.parent_id,
        secondaryjoin=lambda: sa.or_(Studies.study == Base.metadata.tables['primary.variants_study'].c.study, Studies.study + '--' + Studies.substudy == Base.metadata.tables['primary.variants_study'].c.study),
        lazy='selectin',
        viewonly=True,
    )


class variants_BlobMap(EntityBase, Base):
    __tablename__ = 'variants_blob'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.variants.id'), primary_key=True)
    blob: Mapped[str] = mapped_column(Text, primary_key=True, nullable=False)

    parent: Mapped['Variants'] = sa_relationship(back_populates='blob_items')

class variants_StudyMap(EntityBase, Base):
    __tablename__ = 'variants_study'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.variants.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    study: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Variants'] = sa_relationship(back_populates='study_items')

class variants_TracerMap(EntityBase, Base):
    __tablename__ = 'variants_tracer'

    __table_args__ = {'schema': 'primary'}
    parent_id: Mapped[int] = mapped_column(BigInteger, ForeignKey('primary.variants.id'), primary_key=True)
    position: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    tracer: Mapped[str] = mapped_column(String(255), primary_key=False, nullable=False)

    parent: Mapped['Variants'] = sa_relationship(back_populates='tracer_items')

__all__ = [
    'Affiliations',
    'Authors',
    'Canonicaltriples',
    'Conditions',
    'Contexts',
    'Drugs',
    'Exclusions',
    'HemoncClasses',
    'HemoncRels',
    'Inclusions',
    'Indications',
    'Persons',
    'Refs',
    'Regimens',
    'SigBranchTypes',
    'Sigs',
    'Sites',
    'Studies',
    'StudyResults',
    'Units',
    'VariantEligibility',
    'Variantblob',
    'Variants',
    'affiliations_Affiliation_europmcMap',
    'affiliations_Affiliation_hemoncMap',
    'affiliations_Affiliation_journalMap',
    'canonicaltriples_Class_1_provenanceMap',
    'canonicaltriples_Class_2_provenanceMap',
    'conditions_Map_icd10cmMap',
    'conditions_Map_icd9cmMap',
    'conditions_Map_icdo3Map',
    'conditions_Map_icdo3_morphMap',
    'conditions_Map_oncotreeMap',
    'conditions_Map_seerMap',
    'conditions_Map_type_icd10cmMap',
    'conditions_Map_type_icd9cmMap',
    'conditions_Map_type_icdo3Map',
    'conditions_Map_type_icdo3_morphMap',
    'conditions_Map_type_oncotreeMap',
    'conditions_Map_type_seerMap',
    'contexts_ContextMap',
    'contexts_PhaseMap',
    'contexts_PhenotypeMap',
    'contexts_SettingMap',
    'contexts_Stage_or_statusMap',
    'drugs_AtcMap',
    'drugs_CanmedPairs',
    'drugs_Canmed_major_classMap',
    'drugs_Canmed_major_class_cuiMap',
    'drugs_Canmed_minor_classMap',
    'drugs_Canmed_minor_class_cuiMap',
    'exclusions_TitleMap',
    'hemonc_classes_Secondary_home_as_cuiMap',
    'hemonc_classes_Secondary_home_as_stringMap',
    'inclusions_Ref_typeMap',
    'indications_BiomarkerSlots',
    'indications_Clinical_phenotypeMap',
    'indications_ContextMap',
    'indications_Prior_therapy_negationMap',
    'indications_Prior_therapy_settingMap',
    'indications_RegimenLinks',
    'indications_Response_contingencyMap',
    'indications_Risk_stratificationMap',
    'persons_Condition_typesMap',
    'persons_ConditionsMap',
    'persons_LocationMap',
    'persons_OrcidMap',
    'persons_SiteMap',
    'persons_Study_groupsMap',
    'persons_Study_sponsorsMap',
    'refs_TitleMap',
    'sigs_Seq_relMap',
    'sigs_Seq_rel_whatMap',
    'sigs_Seq_rel_whenMap',
    'sigs_Seq_rel_when_unitMap',
    'sigs_StudyMap',
    'sites_CityMap',
    'sites_CountryMap',
    'sites_RegionMap',
    'sites_Ror_cityMap',
    'sites_Ror_countryMap',
    'studies_IntentMap',
    'studies_SponsorMap',
    'studies_Study_groupMap',
    'study_results_Comparator_codeMap',
    'variant_eligibility_StudyMap',
    'variants_BlobMap',
    'variants_StudyMap',
    'variants_TracerMap',
]
