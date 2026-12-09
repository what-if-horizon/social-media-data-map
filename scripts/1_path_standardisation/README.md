# 1_path_standardisation

Some paths look different but hold the same data (another language setting, a wrapper folder around the export, a
numbered part of a file, a renamed folder). For every path, the model decides whether a path in the **catalogue** (the
largest donation of the platform, `<ROOT_DIR>/<DATA_DIR>/00_ingest/004_largest_donation/<platform>/*.csv`) holds the
same data, and returns that catalogue path, or `NA`.

## Steps

```bash
make clean_paths                     # once, ingest step 0.04: add clean_path to the merged structures and the catalogue
make path_std-run SPLIT=smoke        # smoke sample: 5 paths per platform, one GPU job
make path_std-check SPLIT=smoke      # pytest on the output
make path_std-run SPLIT=test         # test and validation sample: one GPU job per platform
make path_std-run SPLIT=validation
make path_std                        # all merged structures, one GPU job per platform
```

### 1. Cleaning (ingest, `scripts/0_ingest/0.04_rnv_clean_paths.py`)

Removes exactly two things from a path and stores the result in a new column `clean_path`, next to the unchanged
`final_path` (rules and their tests: `src/ingest/cleanPaths.py`, `tests/test_clean_paths.py`):

- wrapper folders around an export: `ig/`, `instagram_takeout_dutch/`, `meta-2025-Dec-05-…/instagram-<name>-…/`,
  `takeout-20251118T144647Z-3-001/`
- the part number of a split file: `posts_1.json`, `posts_2.json` become `posts.json`

It does not translate anything and does not change case, so it cannot merge two different fields. It writes new folders
(`006_cleaned_structures`, `006_cleaned_largest_donation`) and leaves `005_merged_structures` as it is. **Cleaning comes before sampling:** the samplers (`2.00`, `2.03`, `2.08`) draw from the clean paths and write them as `final_path` (see `scripts/2_taxonomy/README.md`), so run `make clean_paths` first.
On the current data, 1,061 of the 4,455 Instagram paths that are not in the catalogue are found after cleaning (24%),
36 of 1,669 for Facebook, 19 of 234 for TikTok, none for YouTube and X (their differences are language).

**Metadata files are left out earlier, in ingest step 0.01.** Some files only describe the export itself, not the
user's data (X: `data/manifest.js` lists the archive, the account id, the generation date and the files). `0.01` drops
their paths (`METADATA_FILES` and `is_metadata_path` in `src/ingest/cleanPaths.py`), so they never reach the merged
structures, the catalogue or the samples. This only takes effect when the ingest is run again from `0.01` (then `make clean_paths`, then the samplers); the merged
structures and the samples that exist now are not changed by it. To catch data that is older than this step, `0.04` and the samplers (`2.00`,
`2.03`, `2.08`) stop with an error when their input still has such paths (`require_no_metadata`); the removal itself
only happens in `0.01`.

### 2. Matching (`1.02`, method `path_embed2026`, the default)

1. **exact**: the path is in the catalogue.
2. **clean**: the clean path is the same as a clean catalogue path (case, spaces, `_` and `-` do not matter).
3. **embed**: for the other paths the catalogue is reduced with multilingual embeddings
   (`paraphrase-multilingual-MiniLM-L12-v2`, on the CPU) to the `SHORTLIST_K` (15) whole catalogue paths most similar to
   the path (the last four parts of the path, so the file and the field). File and field names may have changed between
   versions of the data download, so the model decides: it gets the numbered shortlist and answers with a number, or 0
   for none, which gives `NA` (prompt `path_embed2026`).

The model answers with a number, so it can never return a path that is not in the catalogue. The prompts are a few
hundred tokens, against about 30,000 for the whole Facebook or Instagram catalogue in `path_std2026`. Records have
`method` `exact`, `clean` or `llm`, and `shortlist` with the candidates shown (`src/inference/pathembed.py`).

A variant with a split between file and field is `PATH_STD=path_shortlist2026` (`src/inference/pathshortlist.py`).
Exact and clean are the same. Then the remaining paths are grouped by the file they come from and the model chooses the
catalogue file from a shortlist of the `SHORTLIST_K` files with the most similar names, each with some of its field
names, so a renamed file can be recognised by its content (prompt `path_file2026`); if none, every path of the file is
`NA` (`file_na`). In a matched file, a field with the same name is matched directly; otherwise the model chooses among
the fields of the catalogue file (a shortlist of at most `SHORTLIST_K`; prompt `path_field2026`).

The earlier method, with the whole catalogue in the prompt, stays available to compare (the outputs of the methods go
to different folders): `make path_std-run SPLIT=smoke
PATH_STD=path_std2026`.

## Output

One JSON per input CSV in `<ANNOTATION_ROOT>/inference/04_path_std/<PATH_STD>/<split>/<platform>/`
(production: `<ROOT_DIR>/<DATA_DIR>/01_path_standardisation/011_classified_paths/<platform>/`):

```json
{"path": "...", "match": "<catalogue path or NA>", "rationale": "...", "method": "exact|clean|llm|file_na", "file_match": "<catalogue file or NA>"}
```

During development, records of the file/field method also hold `file_shortlist` (the catalogue files, with
field names, as shown to the model) and, if a field was matched by the model, `field_shortlist` (the fields shown).

Paths without a valid answer after three tries go to a `*_failed.json` next to the output. `path_std-check` runs
`tests/test_path_std_output.py`: every record has a match that is `NA` or in the catalogue, a rationale, no path failed,
and every input path has one record.

## Settings

`PATH_STD` (method, Makefile), `SHORTLIST_K`, `PATH_EMBEDDING_MODEL` (a multilingual sentence-transformers model on disk,
default `$MODEL_DIR/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`; compute nodes have no internet) in
`.env`. Resources per platform: `path_std_run_NODES_*` and `path_std_run_TIME_*` in the Makefile.

## Not built yet

- A human check of the matches on the test and validation sample (an annotation sheet, and an accuracy script like
  `2_taxonomy/2.06`). Until then the checks only show that the output is well formed, not that the matches are right.
- A measure of how often the right catalogue file is in the shortlist. The model cannot pick what is not offered, so this
  caps the accuracy; it needs the human-checked matches.
- Files that sit in the wrong platform folder (Instagram data holds Facebook and TikTok files, Facebook data holds
  YouTube files). They come out as `NA` against the catalogue of the folder they are in.

## Files

| File | What it does |
|---|---|
| `../0_ingest/0.01_rnv_get_unique_paths.py` | Also drops metadata files of the export (see above) |
| `../0_ingest/0.04_rnv_clean_paths.py` | Cleaning of the paths (ingest, CPU) |
| `1.02_rnv_run_path_standardisation.py` | The model matches paths to the catalogue (GPU, parallel launcher) |
| `1.01.01`, `1.01.02` | Validation and plots of the earlier id-standardisation test run (older prompt) |
| `src/ingest/cleanPaths.py` | The cleaning rules, `match_key` and `split_unit` (file and field of a path) |
| `src/inference/pathshortlist.py` | The steps exact, clean, file and field, with the model and the embedder passed in |
| `src/inference/retrieval.py` | The embedder (CPU) and the shortlists |
| `src/inference/pathmatch.py` | Prompt filling, parsing and validation for the whole-catalogue method and the output check |
| `src/inference/prompts.py` | `path_file2026`, `path_field2026` (shortlists) and `path_std2026` (whole catalogue) |
| `tests/test_clean_paths.py`, `test_path_shortlist.py`, `test_path_std.py`, `test_path_std_output.py` | Unit tests, and the check of the output |
