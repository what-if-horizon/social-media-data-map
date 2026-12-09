# 2_taxonomy

Labels every data-donation path with the DDP taxonomy (the `kmetty2026` prompt in `src/inference/prompts.py`:
19 labels (the codebook of 9 December 2026), five ranked predictions with confidences, and a rationale), and checks the result in three phases:
**smoke** (a handful of paths), **test** and **validation** (the human-annotated sample).

Run everything through the Makefile; `make help` lists the targets. Settings come from `.env` (copy `.env.example`).

## Before you start

- Activate the environment: `source ~/venvs/social-media-data-map/bin/activate`. The pytest targets use plain
  `python`, so they need it (or pass `PYTHON=~/venvs/social-media-data-map/bin/python`). The environment needs
  `pytest` and `sentence-transformers` (both are in `environments/datamap_env.yml`).
- Fill in `.env`: `ROOT_DIR`, `DATA_DIR` (`ddd_processed`), `MODEL_DIR`, and `EMBEDDING_MODEL`, a
  sentence-transformers model on disk (compute nodes have no internet, so download it first, for example
  `all-MiniLM-L6-v2` into `$MODEL_DIR/sentence-transformers/`).
- The merged structures must exist (`<ROOT_DIR>/<DATA_DIR>/00_ingest/005_merged_structures/<platform>/*.csv`) and be cleaned with `make clean_paths` (ingest 0.04) **before** any sample is drawn: the samplers read `006_cleaned_structures`.

## Quick start

```bash
make smoke-select                     # 1. 5 dissimilar paths per platform
make taxonomy-sample                  # 2. the ONE sample of 300 paths to annotate
make taxonomy-split                   # after annotating: annotations per split (test, validation)
make sample-check                     #    pytest on the three samples
make taxonomy-run SPLIT=smoke        # 3. run the taxonomy on the smoke sample (one GPU job; make jobs to follow it)
make inference-check SPLIT=smoke      # 4. pytest on the output; submits the judge if it fails
make report SPLIT=smoke               # 5. open results/02_taxonomy/reports/smoke_report.html
```

Then run the model on the annotation sample with `make taxonomy-run SPLIT=testval`; once the annotators have sent their CSVs, run
`make taxonomy-split`, then
`make eval-human SPLIT=test` (or `validation`) before `make report`. `make cancel` stops all your jobs.

## The three phases

```
smoke-select ──► taxonomy-sample ──► sample-check
                                          │
taxonomy-run SPLIT=smoke|test|validation ◄┘
        │
        ▼
inference-check ── fails ──► judge (other model)
        │
        ▼
eval-human (test, validation, once annotated) ──► report
```

| Phase | Sample | Purpose |
|---|---|---|
| `smoke` | 5 mutually dissimilar paths per platform | Quick end-to-end check that the model, prompt and output format work |
| `testval` | 300 paths over the platforms (`TEST_N` + `VALIDATION_N`), annotated together | The model runs once on all of them (`SPLIT=testval`); after annotating they are split at random into test (tune on this) and validation (final numbers) |
| `full` | all clean paths | Production: `make taxonomy-run SPLIT=full`, the same as `make taxonomy` |

The first two are drawn from the clean paths of the merged structures (no wrapper folders, no part numbers) and share no path. The column `final_path` of a sample file holds the clean path.

### 1. Smoke sample

```bash
make smoke-select            # 2.00, CPU job
make sample-check            # pytest
```

All samples come from the clean paths of the merged structures, `<ROOT_DIR>/<DATA_DIR>/00_ingest/006_cleaned_structures`
(`make clean_paths`, ingest 0.04; `clean_path` column). 2.00 draws up to `SMOKE_POOL` (2000) candidate paths per platform from there, minus any path
already in the test or validation set. It embeds them with the sentence-transformers model in `EMBEDDING_MODEL`,
then picks `SMOKE_K` (5) paths by farthest-point selection and fails if any pair has cosine similarity of
`SMOKE_MAX_SIM` (0.8) or more. Look at the printed paths once to see that they really are different.

Output, per platform, in `<ANNOTATION_ROOT>/sample/smoke/<platform>/`:
`<platform>_smoke_5.csv` (column `final_path`) and `smoke_similarity.json` (model, threshold, similarity matrix).

`sample-check` runs `tests/test_samples.py`: every sample path is a clean path of the cleaned structures; smoke has 5 unique
paths with pairwise similarity below the threshold; smoke, test and validation share no path.

### 2. Test and validation sets

```bash
make taxonomy-sample         # 2.03, CPU job
```

Samples `TEST_N` + `VALIDATION_N` (60 + 240 = 300) unique paths in total at random (`SEED`) from the clean paths of the merged
structures, shared out over the four annotated platforms in proportion to the square root of their number of clean paths
(`BALANCE_POWER`, 0.5: more data, more cases, but more balanced; 1 = proportional, 0 = equal), after removing the smoke
paths. For facebook and instagram half of the sample (`DIVERSE_SHARE`) is chosen dissimilar, as for the smoke sample
(all pairs with cosine similarity below `SMOKE_MAX_SIM`, from `EMBEDDING_MODEL`; the `selection` column of the CSV says
`diverse` or `random`; if the pool has no such set, the rest is drawn at random and a warning is printed). It is ONE sample, `<ANNOTATION_ROOT>/sample/testval/<platform>/<platform>_testval.csv`: the model runs on it
(`make taxonomy-run SPLIT=testval`), and the interface (2.09) mixes all paths of all platforms for every annotator. Test and
validation are split only after annotating: put the CSVs that the annotators downloaded in
`<ANNOTATION_ROOT>/annotation/testval/` and run `make taxonomy-split` (`2.03 split`). It splits the annotated paths of each
platform at random (`SEED`, 20% test) and writes `<ANNOTATION_ROOT>/annotation/<split>/<platform>/<platform>_<split>_annotated.xlsx`
(`final_path`, the label name, the annotator), which 2.06 reads. Every annotator gets the same paths, so
`make taxonomy-reliability` (2.11) can compute the intercoder reliability from the same CSVs; 2.06 takes the
most frequent label per path as the human label. Existing files are not overwritten unless you pass `--force`
(`python scripts/2_taxonomy/2.03_rnv_sample_test_validation.py draw --force`), because re-sampling would no longer
match annotations already made.

**For the annotators:** use the annotation interface (`annotation/annotation_interface.html`, built by 2.09); it mixes the
platforms, and the annotators email back the CSV it downloads. The label in that CSV is the label name of the
codebook; 2.06 ignores blank labels and reports a label that is not in the taxonomy under "unknown human labels".

### 3. Run the taxonomy

```bash
make taxonomy-run SPLIT=smoke            # all five platforms in ONE GPU job (25 paths)
make taxonomy-run SPLIT=test             # one GPU job per platform
make taxonomy-run-youtube SPLIT=test     # one platform
make taxonomy                             # production: all merged structures, no SPLIT
```

2.01 starts through `launchers/parallel_llm.sh`: vLLM servers on the requested nodes, one worker process per server,
each labelling its share of the input CSVs. Output is one JSON per input CSV, named
`{platform}_{n}_class_ids_{DATA_TAX}_{COUNTRIES}_{model}.json`, in
`<ANNOTATION_ROOT>/inference/<INFERENCE_SUBDIR>/<SPLIT>/<platform>/` (production: `<ROOT_DIR>/<DATA_DIR>/<INFERENCE_SUBDIR>/021_classified_paths/<platform>/`).
A record looks like:

```json
{"path": "...", "predictions": [{"label": "...", "confidence": 85}, {"label": "...", "confidence": 10}, {"label": "...", "confidence": 5}], "rationale": "..."}
```

A path whose output is invalid after three attempts gets `"predictions": null`, an `"error"` and the `"raw_output"`.
Files that already exist in the output folder are skipped, so a job can be resubmitted after a crash.
`SPLIT=smoke` is only 5 paths per platform, so it runs as a single job (1 node, 15 minutes, `smoke_NODES` and
`smoke_TIME` in the Makefile) instead of five: starting the vLLM servers takes longer than the work. Its output still
lands in one sub-folder per platform. The same goes for `make judge SPLIT=smoke`.
Nodes and time per platform are in the Makefile (`taxonomy_NODES_*`, `taxonomy_TIME_*`, and the same for
`taxonomy_run_`); override them with `make taxonomy-run-x SPLIT=test NODES=2 TIME=00:30:00`.

### 4. Check the output, and the judge

```bash
make inference-check SPLIT=smoke
```

Runs `tests/test_inference_output.py` on the output and writes `results/02_taxonomy/reports/<SPLIT>_pytest.json`.
It checks that each record has three distinct labels from the taxonomy, confidences between 0 and 100 that sum to
100 in descending order, a non-empty rationale, and that every input path has exactly one record.

If any check fails, the target submits the **judge** (2.02) and exits non-zero. The judge is a different model
(`MODEL_CONFIG_JUDGE` in the Makefile, currently `qwen_2_5_7b_tp1x4.yaml`; the Makefile refuses to run it with
the same config as the taxonomy model). It sees the same taxonomy text, the path and the three predictions, and
answers:

- `correct`: the top label is the best fit
- `plausible`: defensible, but another label fits as well or better
- `incorrect`: the top label does not fit

plus the label it would choose and a rationale. Output goes to `<ANNOTATION_ROOT>/inference/03_judge/<SPLIT>/<platform>/`.
You can also run it on its own with `make judge SPLIT=...`.

### 5. Human annotations and the report

```bash
make eval-human SPLIT=test   # 2.06, once the annotations are in
make report SPLIT=smoke      # 2.07
```

2.06 compares the top-1 and top-3 labels with the human labels in
`<ANNOTATION_ROOT>/annotation/<SPLIT>/<platform>/*.xlsx` (columns `final_path` and the label column, `LABEL_COL`,
default `label`; matching ignores case and whitespace). It writes `results/02_taxonomy/reports/<SPLIT>_human_eval.json`
and skips platforms that have no annotations yet.

2.07 writes `results/02_taxonomy/reports/<SPLIT>_report.html`, a single file that opens in any browser:
the pytest result, a summary of the output (top-1 labels, confidence), the judge verdicts per platform with the
paths it did not mark correct, and, if the human evaluation exists, accuracy per platform, recall per label and a
confusion matrix. Parts that have not been run yet are marked as such, so the report can be built at any stage.

## Annotation interface

```bash
make taxonomy-run SPLIT=testval     # 2.01 with kmetty2026 (five labels) on the annotation sample, no YouTube: ONE GPU job
make inference-check SPLIT=test DATA_TAX=kmetty2026      # optional: pytest (also for validation)
make annotation-retry-prepare       # optional (2.10): paths without a valid prediction; prints how many
make annotation-retry               # one GPU job on those paths (attempts 2-3 get more tokens and some temperature)
make annotation-retry-merge         # valid answers replace the failed records (originals kept as .json.before_retry)
make annotation-interface           # 2.09
make annotation-interface-smoke     # test page from the smoke sample (20 paths, no YouTube): annotation_interface_smoke.html
```

2.09 writes `annotation/annotation_interface.html`: one page for the participants with the test and validation
paths of all platforms except YouTube, in random order. Each path shows the model's five labels (shuffled)
and "None of the above", which opens the table of all 15 labels. It stops when predictions are missing
(`make annotation-interface ALLOW_MISSING=1` builds anyway; those paths show the full table only). The participant
enters a name and downloads `annotations_<name>_<date>.csv`.

## Example paths for the annotation instructions

```bash
make examples-pool              # 2.08: ~500 random paths per platform (EXAMPLES_POOL_N), without smoke/test/validation
make taxonomy-run SPLIT=pool    # the model labels them (one GPU job, all platforms)
make examples                   # 2.08: EXAMPLES_K (3) random paths per platform and category
```

The model's top-1 label decides the category (any confidence), so the categories are suggestions, not human labels:
check them before they go into the instructions. Output in `<ANNOTATION_ROOT>/annotation/examples/`:
`annotation_examples.xlsx` (sheet `examples`: category, platform, path, model confidence, second label, rationale;
sheet `coverage`: how many pool paths each platform/category had) and `annotation_examples.md` (grouped by category,
then platform, to paste into the instructions). Where the pool has fewer than 3 paths for a platform/category, all
of them are listed and the gap is printed. The selected paths are also saved in `sample/examples/`, and
`make taxonomy-sample` keeps them out of the test and validation sets, so annotators are never asked to annotate
their own examples.

## Scripts

| Script | Target | What it does |
|---|---|---|
| `2.00_rnv_select_smoke_sample.py` | `smoke-select` | Smoke sample (CPU) |
| `2.01_rnv_run_taxonomy.py` | `taxonomy`, `taxonomy-<platform>`, `taxonomy-run`, `taxonomy-run-<platform>` | Taxonomy labelling (GPU, parallel launcher) |
| `2.02_rnv_run_judge.py` | `judge`, `judge-<platform>` | LLM judge (GPU, parallel launcher) |
| `2.03_rnv_sample_test_validation.py` | `taxonomy-sample` | Test and validation paths (one annotation sheet, random split) and, after annotating, the split annotations, from the merged structures (CPU) |
| `2.04_rnv_test_validate_taxonomy.py` | `taxonomy-accuracy` | Accuracy against annotations for the older **verduyn2020** scheme (CPU) |
| `2.05_rnv_visualisation_results_taxonomy.py` | `taxonomy-viz` | Plots for 2.04 (CPU) |
| `2.06_rnv_evaluate_human_annotations.py` | `eval-human` | Accuracy against human labels, kmetty2026 (CPU) |
| `2.07_rnv_build_report.py` | `report` | HTML report per phase (CPU) |
| `2.08_rnv_annotation_examples.py` | `examples-pool`, `examples` | Example paths per platform and category (CPU) |
| `2.11_rnv_intercoder_reliability.py` | `taxonomy-reliability` | Krippendorff's alpha and Cohen's kappa between annotators (CPU) |
| `2.10_rnv_retry_failed_annotation.py` | `annotation-retry-prepare`, `annotation-retry`, `annotation-retry-merge` | Re-run the annotation paths without a valid prediction (CPU + GPU) |
| `2.09_rnv_build_annotation_interface.py` | `annotation-interface` | HTML annotation interface from test + validation and the model output (CPU) |

2.04 and 2.05 belong to the earlier Verduyn active/passive scheme and are not part of the flow above. They
expect their own annotation files and results, which no longer exist in `ddd_annotation`.
`scripts/0_ingest/0.07_rnv_sample_annotation.py` (`make annotation_sample`) is superseded by 2.03.

## Tests

`make test` runs all unit tests. The data checks skip unless they are given a folder; the Makefile targets
`sample-check` and `inference-check` pass the right ones. To run them by hand:

```bash
pytest tests/test_inference_output.py --inference-dir <dir> [--input-dir <dir>] [--results-json out.json]
pytest tests/test_samples.py --sample-root <ANNOTATION_ROOT>/sample --cleaned-dir <cleaned structures>
```

Shared code is in `src/inference/`: `taxonomy.py` (prompt filling, label list, output parsing and validation),
`parallel.py` (worker plumbing and output naming), `similarity.py`, `judge.py`, `evaluation.py`, `report.py`.

## Settings

All scripts read their settings from `src/config.py`, which loads `.env` from the repository root. Order of
precedence: environment variables (including what `make` exports, so a Makefile value or `make ... VAR=x` wins),
then `.env`, then the defaults in `config.py`. The scripts therefore also work when started directly, for example
`python scripts/2_taxonomy/2.07_rnv_build_report.py --split smoke`, as long as `.env` is filled in. A missing
required setting stops the script with a message naming it.

| Variable | Where | Meaning |
|---|---|---|
| `ROOT_DIR`, `DATA_DIR`, `MODEL_DIR` | `.env` | Data root, processed-data folder, models |
| `EMBEDDING_MODEL` | `.env` | Sentence-transformers model for 2.00 |
| `LABEL_COL` | `.env` or environment | Human label column in the annotation files (2.06) |
| `ANNOTATION_ROOT` | Makefile (`$(ROOT_DIR)/ddd_annotation`) | Annotation sample, annotations and inference outputs |
| `SMOKE_K`, `SMOKE_MAX_SIM`, `SMOKE_POOL`, `TEST_N`, `VALIDATION_N`, `SEED` | `.env` | Smoke sample size, similarity limit, candidate pool, test and validation sizes, random seed |
| `MODEL_CONFIG`, `MODEL_CONFIG_JUDGE` | Makefile | Config in `configs/` for the taxonomy model and the judge |
| `DATA_TAX`, `COUNTRIES` | Makefile | Prompt to use (`kmetty2026`) and the tag used in output file names |
| `INFERENCE_SUBDIR` | Makefile | Storage folder for outputs (`02_path_classification_<DATA_TAX>`) |

To use another prompt, add it to `PROMPTS` in 2.01 and 2.02, and set `DATA_TAX`.

Prompt `kmetty2026`: the codebook of 9 December 2026 (`annotation/09122026_annotation_instructions_and_codebook.md`):
19 labels (6 split into 6a and 6b, 11 into 11a and 11b, new Unshared content split into 16a and 16b), decision rules, five ranked labels.
Each prompt has its own output folder, so outputs are never mixed.
