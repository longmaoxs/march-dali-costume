# Three-branch photo candidate pool

This directory holds web images collected for branch research. A candidate is a
lead for source tracing and visual review, not an `E-P` evidence record.

- Candidates do not count toward branch evidence totals.
- Candidates do not satisfy G1.5, G1.5b, consent, licence, or publication gates.
- The default rights status is unknown and the default publication status is
  prohibited.
- Each fetched image keeps its query, source page, image URL, dimensions,
  SHA-256, perceptual hash, and branch-attribution hint.
- A candidate may become an `E-P` record only after its branch, viewpoint,
  author, date, provenance, consent, and licence have been checked separately.

Refresh the candidate pool with:

```sh
.venv-atlas/bin/python system/tools/collect_photo_candidates.py \
  --per-branch 50 --max-pages 2 --timeout 25
```
- Candidate images stay local (unknown rights); only manifests and indexes are committed.
