# HemOnc Alchemy

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25562989.svg)](https://doi.org/10.5281/zenodo.25562989)

HemOnc Alchemy turns an imported [HemOnc.org](https://hemonc.org) terminology database into typed SQLAlchemy models and composable Python queries.

The package sits between source data and an analysis or application:

```text
HemOnc extracts → generated model → toolkit queries and treatment policies → your application
```

The generated model describes the source. The toolkit helps navigate it and makes recurring treatment interpretations explicit. Your application remains responsible for cohort definitions, local protocol policy, OMOP mappings, and presentation.

## Start here

Read the [documentation](docs/index.md), beginning with the [quickstart](docs/getting-started/quickstart.md) if you already have a configured database, or [installation](docs/getting-started/installation.md) and [configuration](docs/getting-started/configuration.md) if you do not.

Before writing analytical joins, read [Understanding the HemOnc model](docs/model/index.md). The important questions are the row grain, the difference between a HemOnc CUI and an OMOP `concept_id`, and whether a latest-version policy is being applied.

## Install

```bash
uv add "hemonc-alchemy[postgres]"
```

For repository development:

```bash
uv sync --extra dev
```

For notebooks and exploratory plots:

```bash
uv sync --extra exploration
```

The optional `omop` extra adds the bridge for resolving HemOnc identifiers against an OMOP vocabulary. Docker, PostgreSQL, pgAdmin, source extracts, and clinical data are not installed by the package.

## Configure and query

```bash
omop-config configure hemonc_alchemy
```

```python
from sqlalchemy.orm import Session

from hemonc_alchemy import create_hemonc_engine, get_hemonc_context

_, database = get_hemonc_context()
engine = create_hemonc_engine(database)

with Session(engine) as session:
    ...
```

The [toolkit guide](docs/toolkit/index.md) explains when to use core model queries, treatment selection, classification, and scheduling. The [local development guide](docs/getting-started/local-development.md) describes the disposable Compose stack.

## Repository layout

```text
hemonc_alchemy/
├── model/       generated entities and hand-written relationships
├── toolkit/     model queries, treatment analytics, schedules, and loading
├── schema/      registry used to generate the model
├── compiler/    model-generation and validation code
└── config.py    database configuration
```

Model generation and source loading are maintainer operations. See [Regenerating the model](docs/maintainers/regeneration.md) before changing generated files.

## Citation

If you use hemonc-alchemy, please cite it using the metadata in [`CITATION.cff`](CITATION.cff). GitHub's **Cite this repository** button gives the citation in APA and BibTeX formats. Releases are archived on Zenodo: [10.5281/zenodo.25562989](https://doi.org/10.5281/zenodo.25562989) refers to all versions, and each archived release also has its own DOI. Please also cite the HemOnc knowledge base, as described under [Licence and attribution](#licence-and-attribution).

## Licence and attribution

hemonc-alchemy is licensed under the [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International licence](https://creativecommons.org/licenses/by-nc-sa/4.0/) (CC BY-NC-SA 4.0). The full text is in [LICENSE](LICENSE). The licence covers the code, the generated model and schema registry, and any HemOnc-derived content in this repository. Commercial use is not permitted.

### HemOnc knowledge base

hemonc-alchemy is built on the HemOnc knowledge base (HemOncKB), a derivative of the [HemOnc.org](https://hemonc.org) website, © HemOnc.org LLC. The HemOncKB is published on Harvard Dataverse ([doi:10.7910/DVN/FPO4HB](https://doi.org/10.7910/DVN/FPO4HB)) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for academic and non-commercial use. hemonc-alchemy uses the same licence because ShareAlike requires adapted HemOnc material to be shared under it.

- **No HemOnc data is bundled.** Neither this repository nor the published package includes HemOncKB files or databases built from them; local builds under `data/` are gitignored. Download the HemOncKB from Dataverse and accept its terms before loading it.
- **Changes made to HemOnc material.** hemonc-alchemy restructures the HemOncKB OMOP-format concept tables and ancillary tables into typed SQLAlchemy models, adds curated corrections and derived relationships, and parses regimen dosing and timing text into structured schedules. These are changes in the sense of the licence's attribution term.
- **No endorsement.** This project is not affiliated with or endorsed by HemOnc.org LLC.
- **Not medical advice.** HemOnc.org content is an educational reference for trained medical professionals. Nothing produced with this package is a substitute for clinical judgement.

If you use hemonc-alchemy, or HemOnc data loaded through it, in a publication, cite the HemOncKB as its licensors request:

> Warner JL, Dymshyts D, Reich CG, Gurley MJ, Hochheiser H, Moldwin ZH, Belenkaya R, Williams AE, Yang PC. HemOnc: A new standard vocabulary for chemotherapy regimen representation in the OMOP common data model. *J Biomed Inform*. 2019;96:103239. doi:[10.1016/j.jbi.2019.103239](https://doi.org/10.1016/j.jbi.2019.103239)

Work you distribute that includes or adapts HemOnc content must carry this attribution, link to the licence, state what you changed, and be shared under CC BY-NC-SA 4.0.

### Other vocabularies

OMOP standard vocabularies downloaded from [Athena](https://athena.ohdsi.org) are licensed separately by their owners, and some (for example CPT4) require their own licence. hemonc-alchemy does not redistribute them; check each vocabulary's terms before sharing a database that contains it.
