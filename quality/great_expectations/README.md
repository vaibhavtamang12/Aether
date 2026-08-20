# Great Expectations integration

The project keeps critical checks executable in `quality/validate.py` and exposes this directory as the integration point for a Great Expectations Data Context. In a deployment with Great Expectations installed, create a datasource for the Silver or warehouse layer and map the same completeness, uniqueness, range, referential-integrity, and freshness expectations. Invalid rows remain in `data/lake/quarantine` rather than being silently discarded.
