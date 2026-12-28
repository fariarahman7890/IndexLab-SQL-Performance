# IndexLab — SQL performance engineering

An independent query optimization microbenchmark with fictional portfolio positions. Compares a table scan with a composite account/date index without changing query results.

## Reproduce

```bash
python -m app --rows 100000 --repeats 5
python -m unittest discover -s tests -v
```

The seeded generator builds a SQLite database. Twenty account/range queries are warmed up and each timed repeatedly before and after the index. The engine verifies exact result equivalence, captures EXPLAIN QUERY PLAN, median and p95 latency, index build time, and writes CSV/JSON artifacts.

```mermaid
flowchart LR
 A[Synthetic positions] --> B[Baseline scan]
 A --> C[Composite index]
 B --> D[Result equivalence]
 C --> D
 D --> E[Timing and query plans]
```

Timing varies by environment. The sequential before/after design may favor warmed caches; this is a demonstration rather than a rigorous production or PostgreSQL performance claim. Index write overhead and concurrency are not measured. See [provenance](docs/PROVENANCE.md).

## Attribution

Portfolio owner: Subrina Rahman Faria. Newly developed with AI assistance; see the provenance note for the distinction from original internship work.
