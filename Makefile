# ---- load .env (MODEL_DIR, ROOT_DIR, DATA_DIR, ...; see .env.example) ----
# Optional here; targets that need it check the variables themselves.
-include .env
export

.DEFAULT_GOAL := help

.PHONY: help
help:  ## List the targets
	@grep -hE '^[a-zA-Z0-9_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-24s %s\n", $$1, $$2}'
	@echo "  <job>-<platform>         Per platform: taxonomy-, path_std-, taxonomy-run-, path_std-run- (facebook|instagram|tiktok|youtube|x)"
	@echo "  CPU jobs: override CPU_TIME, CPU_CPUS, CPU_PARTITION, or LOCAL=1 to run in this shell"


#----------------------------------------------------------------------------------
# SNELLIUS SETTINGS AND CPU JOBS
#----------------------------------------------------------------------------------
# SURF budget account (check with: accinfo)
ACCOUNT       := vusei17670

# CPU jobs (no GPU): launchers/cpu_job.sh, submitted with sbatch.
#   make get_unique_paths                              # submit with the defaults below
#   make merge_csv CPU_TIME=02:00:00 CPU_CPUS=32       # per-run override
#   make sample LOCAL=1                                # no sbatch: run in this shell (interactive node)
# Leave CPU_PARTITION empty for the default CPU partition.
CPU_TIME      ?= 01:00:00
CPU_CPUS      ?= 16
CPU_PARTITION ?=
LOCAL         ?=
# AFTER=<job id>[:<job id>...]: start only after those jobs finished without error (set by `make pipeline`)
AFTER         ?=
DEP            = $(if $(AFTER),--dependency=afterok:$(AFTER) --kill-on-invalid-dep=yes)
CPU = @mkdir -p logs && $(if $(LOCAL),bash launchers/cpu_job.sh $(1) $(2),sbatch -A $(ACCOUNT) $(DEP) $(if $(CPU_PARTITION),-p $(CPU_PARTITION)) --time=$(CPU_TIME) --cpus-per-task=$(CPU_CPUS) --job-name=$(basename $(notdir $(1))) --output=logs/%x_%j.out --error=logs/%x_%j.err launchers/cpu_job.sh $(1) $(2))


#----------------------------------------------------------------------------------
# RUN SERVERS FOR DEVELOPMENT
#----------------------------------------------------------------------------------
MODEL ?= gpt-oss-20b_2agent

.PHONY: start_servers

#To ask for an interative node srun --partition=gpu_h100 --gpus=2 --time=01:00:00 --pty bash

start_servers: ## Start vLLM servers for development (MODEL=...)
	MODEL_YAML=$(PWD)/configs/$(MODEL).yaml bash launchers/run_servers_snellius.sh


# Uses the default model  (gpt-oss-20b)
#make start_servers

# Specify another model
#make start_servers MODEL=Qwen3-30B-A3B
#make start_servers MODEL=DeepSeek-R1
#make start_servers MODEL=Moonlight-16B-A3B-Instruct

#----------------------------------------------------------------------------------
# RUN SEVERAL STEPS IN ORDER (each job waits for the previous one)
#----------------------------------------------------------------------------------
#   make pipeline-steps                                  # list the steps, in order
#   make pipeline FROM=merge_csv TO=smoke-select         # from step merge_csv up to and including smoke-select
#   make pipeline FROM=get_unique_paths                  # from there to the end
#   make pipeline TO=merge_csv                           # from the start up to merge_csv
#   make pipeline STEPS="merge_csv clean_paths"          # your own list of steps, in this order
# Everything is submitted at once; Slurm starts a step when the previous one finished without error, and cancels the
# rest if one fails. Only steps that are submitted with sbatch can be in the list. Variables such as SPLIT=smoke or
# CPU_TIME=02:00:00 are passed on to every step. With LOCAL=1 the steps run one after another in this shell.
PIPELINE_STEPS := ingest_dd flatten_dd get_unique_paths find_largest_donation merge_csv clean_paths smoke-select taxonomy-sample
STEPS ?= $(PIPELINE_STEPS)
FROM ?=
TO ?=

.PHONY: pipeline pipeline-steps
pipeline: ## Run steps in order, each waiting for the previous job: make pipeline FROM=<step> TO=<step> (see pipeline-steps)
	@bash launchers/chain.sh "$(FROM)" "$(TO)" $(STEPS)

pipeline-steps: ## List the steps of make pipeline, in order
	@n=0; for s in $(PIPELINE_STEPS); do n=$$((n+1)); printf '  %2d  %s\n' $$n $$s; done

#----------------------------------------------------------------------------------
# DATA INGEST
#----------------------------------------------------------------------------------
ingest_dd: ## Ingest data donation structures
	$(call CPU,scripts/0_ingest/0.00_rnv_ingest_dd_structures.py)

flatten_dd_fb:
	$(call CPU,src/ingest/FB_json_to_csv.py)

flatten_dd_ig:
	$(call CPU,src/ingest/IG_json_to_csv.py)

flatten_dd_tt:
	$(call CPU,src/ingest/TT_json_to_csv.py)

flatten_dd_x:
	$(call CPU,src/ingest/X_json_to_csv.py)

flatten_dd_yt:
	$(call CPU,src/ingest/YT_json_to_csv.py)

flatten_dd: ## Flatten all platform JSON exports to CSV
	$(call CPU,src/ingest/FB_json_to_csv.py)
	$(call CPU,src/ingest/IG_json_to_csv.py)
	$(call CPU,src/ingest/TT_json_to_csv.py)
	$(call CPU,src/ingest/X_json_to_csv.py)
	$(call CPU,src/ingest/YT_json_to_csv.py)


get_unique_paths: ## Get unique paths
	$(call CPU,scripts/0_ingest/0.01_rnv_get_unique_paths.py)

find_largest_donation: ## Find the largest donation
	$(call CPU,scripts/0_ingest/0.02_rnv_find_largest_donation.py)

merge_csv: ## Merge structures
	$(call CPU,scripts/0_ingest/0.03_rnv_merge_structures.py)

clean_paths: ## Add clean_path (no wrapper folders, no part numbers) to the merged structures and the catalogue
	$(call CPU,scripts/0_ingest/0.04_rnv_clean_paths.py)

clean_steps: ## HTML: paths explained and left unexplained after each cleaning step (needs no clean_paths)
	$(call CPU,scripts/0_ingest/0.05_rnv_visualise_clean_steps.py)

sample: ## Sample for inference
	$(call CPU,scripts/0_ingest/0.06_rnv_sample_for_inference.py)

annotation_sample: ## Sample for annotation
	$(call CPU,scripts/0_ingest/0.07_rnv_sample_annotation.py)

donation_stats: ## Donations per platform and country, and how many survive the ingest -> results/00_ingest/donation_statistics.csv
	$(call CPU,scripts/0_ingest/0.09_rnv_donation_statistics.py)

# Local only (internet and a browser; not via sbatch). Setup: pip install playwright && playwright install chromium
meta_policy: ## Scrape the Meta Privacy Policy section 'What information do we collect?' + pop-ups to data/meta_policy/
	python -I scripts/0_ingest/0.08_rnv_scrape_meta_policy.py $(ARGS)


#----------------------------------------------------------------------------------
# LLM JOBS (parallel_llm.sh: vLLM servers on N nodes, one job per platform)
#----------------------------------------------------------------------------------
#make taxonomy-youtube                                   # one platform with its configured resources
#make taxonomy                                           # submit all five as separate jobs
#make path_std-youtube / make path_std                   # path standardisation (1.02)
#make taxonomy-run-youtube SPLIT=test                   # run the taxonomy on the annotation sample (test|validation)
# Any job can be overridden on the command line, e.g. make taxonomy-youtube NODES=2 TIME=01:00:00

# ---- shared settings ----
MODEL_CONFIG := gpt-oss-20b_tp1x4tp.yaml
MODEL_NAME   := $(basename $(MODEL_CONFIG))
# DATA_TAX must be a key in PROMPTS in scripts/2_taxonomy/2.01_rnv_run_taxonomy.py; both go into output file names
# (no inline comments after these: make would keep the trailing spaces in the value)
DATA_TAX     := kmetty2026
COUNTRIES    := ES_NL
LAUNCHER     := launchers/parallel_llm.sh
SOURCE_ROOT  := $(ROOT_DIR)/$(DATA_DIR)/00_ingest/005_merged_structures
# Merged structures with a clean_path column (make clean_paths): the samples are drawn from the clean paths
CLEANED_ROOT := $(ROOT_DIR)/$(DATA_DIR)/00_ingest/006_cleaned_structures
REF_DIR      := $(ROOT_DIR)/$(DATA_DIR)/00_ingest/004_largest_donation
# Method of the path standardisation (1.02): path_embed2026 (shortlist of whole paths), path_shortlist2026 (shortlists of
# files, then fields; both need `make clean_paths` first) or path_std2026 (whole catalogue in the prompt). Outputs of the
# methods go to different folders.
PATH_STD     := path_embed2026
ANNOTATION_ROOT := $(ROOT_DIR)/ddd_annotation
# smoke | test | validation
SPLIT        ?= validation
SAMPLE_ROOT  := $(ANNOTATION_ROOT)/sample
# Folder names under the data root / ANNOTATION_ROOT. These are existing storage folders; to rename them, mv the
# folders on /projects and change them here (the scripts read INFERENCE_SUBDIR from the environment).
# Every prompt gets its own folder (02_path_classification_<DATA_TAX>), so outputs are never mixed.
INFERENCE_SUBDIR := 02_path_classification_$(DATA_TAX)
TAXONOMY_OUT := $(ROOT_DIR)/$(DATA_DIR)/$(INFERENCE_SUBDIR)/021_classified_paths
INFERENCE_DIR := $(ANNOTATION_ROOT)/inference/$(INFERENCE_SUBDIR)/$(SPLIT)
STD_DIR      := $(ANNOTATION_ROOT)/inference/04_path_std/$(PATH_STD)/$(SPLIT)
JUDGE_DIR    := $(ANNOTATION_ROOT)/inference/03_judge/$(SPLIT)
REPORT_DIR   := results/02_taxonomy/reports
# The judge must be a different model than MODEL_CONFIG
MODEL_CONFIG_JUDGE := qwen_2_5_7b_tp1x4.yaml
PYTHON       ?= python

# ---- GPU settings ----
# gpu_a100 or gpu_h100
PARTITION     := gpu_a100
# matches tp1x4 (4 GPUs per node)
GPUS_PER_NODE := 4
# gpu_a100/h100 have 18 cores per GPU; 16 leaves headroom
CPUS_PER_GPU  := 16

# ---- per-job, per-platform resources: edit these ----
# Variables are <job>_NODES_<platform> and <job>_TIME_<platform>.
PLATFORMS := facebook instagram tiktok youtube x

# Taxonomy (production)
taxonomy_NODES_facebook  := 1
taxonomy_TIME_facebook   := 00:30:00
taxonomy_NODES_instagram := 1
taxonomy_TIME_instagram  := 00:30:00
taxonomy_NODES_tiktok    := 1
taxonomy_TIME_tiktok     := 00:15:00
taxonomy_NODES_youtube   := 1
taxonomy_TIME_youtube    := 00:15:00
taxonomy_NODES_x         := 1
taxonomy_TIME_x          := 00:15:00

# Path standardisation: every prompt carries the whole reference catalogue, so it is slower per row.
# TODO: guesses (same nodes, double the time); adjust after the first run.
path_std_NODES_facebook  := 2
path_std_TIME_facebook   := 01:00:00
path_std_NODES_instagram := 2
path_std_TIME_instagram  := 01:00:00
path_std_NODES_tiktok    := 1
path_std_TIME_tiktok     := 00:30:00
path_std_NODES_youtube   := 1
path_std_TIME_youtube    := 00:30:00
path_std_NODES_x         := 1
path_std_TIME_x          := 00:30:00

# Path standardisation of the test and validation sample (300 paths over the platforms; most of the time is reading
# the catalogue once per server). SPLIT=smoke is one job, see smoke_NODES/smoke_TIME below.
path_std_run_NODES_facebook  := 1
path_std_run_TIME_facebook   := 00:30:00
path_std_run_NODES_instagram := 1
path_std_run_TIME_instagram  := 00:30:00
path_std_run_NODES_tiktok    := 1
path_std_run_TIME_tiktok     := 00:30:00
path_std_run_NODES_youtube   := 1
path_std_run_TIME_youtube    := 00:30:00
path_std_run_NODES_x         := 1
path_std_run_TIME_x          := 00:30:00

# Taxonomy of the annotation sample (small)
taxonomy_run_NODES_facebook  := 1
taxonomy_run_TIME_facebook   := 00:15:00
taxonomy_run_NODES_instagram := 1
taxonomy_run_TIME_instagram  := 00:15:00
taxonomy_run_NODES_tiktok    := 1
taxonomy_run_TIME_tiktok     := 00:15:00
taxonomy_run_NODES_youtube   := 1
taxonomy_run_TIME_youtube    := 00:15:00
taxonomy_run_NODES_x         := 1
taxonomy_run_TIME_x          := 00:15:00

# LLM judge (small: the smoke sample is 25 paths, test and validation are 300 rows in total)
judge_NODES_facebook  := 1
judge_TIME_facebook   := 00:15:00
judge_NODES_instagram := 1
judge_TIME_instagram  := 00:15:00
judge_NODES_tiktok    := 1
judge_TIME_tiktok     := 00:15:00
judge_NODES_youtube   := 1
judge_TIME_youtube    := 00:15:00
judge_NODES_x         := 1
judge_TIME_x          := 00:15:00

# ---- jobs: arguments for llm-run; @P@ is replaced by the platform ----
# Output name placeholders: {platform} {n} {stem} (see src/inference/parallel.py)
taxonomy_ARGS = MODULE_PATH=scripts/2_taxonomy/2.01_rnv_run_taxonomy.py \
	SOURCE_FOLDER=$(SOURCE_ROOT)/@P@ \
	OUTPUT_FOLDER=$(TAXONOMY_OUT)/@P@ \
	OUTPUT_PATTERN='{platform}_{n}_class_ids_$(DATA_TAX)_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',DATA_TAX=$(DATA_TAX)'

path_std_ARGS = MODULE_PATH=scripts/1_path_standardisation/1.02_rnv_run_path_standardisation.py \
	SOURCE_FOLDER=$(SOURCE_ROOT)/@P@ \
	OUTPUT_FOLDER=$(ROOT_DIR)/$(DATA_DIR)/01_path_standardisation/011_classified_paths/@P@ \
	OUTPUT_PATTERN='{platform}_{n}_std_ids_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',REF_DIR=$(REF_DIR),PATH_STD=$(PATH_STD)'

path_std_run_ARGS = MODULE_PATH=scripts/1_path_standardisation/1.02_rnv_run_path_standardisation.py \
	SOURCE_FOLDER=$(SAMPLE_ROOT)/$(SPLIT)/@P@ \
	OUTPUT_FOLDER=$(STD_DIR)/@P@ \
	OUTPUT_PATTERN='{platform}_{n}_std_ids_$(PATH_STD)_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',REF_DIR=$(REF_DIR),PATH_STD=$(PATH_STD)'

path_std_run_smoke_ARGS = MODULE_PATH=scripts/1_path_standardisation/1.02_rnv_run_path_standardisation.py \
	INPUT_GLOB='*/*.csv' \
	SOURCE_FOLDER=$(SAMPLE_ROOT)/$(SPLIT) \
	OUTPUT_FOLDER=$(STD_DIR) \
	OUTPUT_PATTERN='{platform}_{n}_std_ids_$(PATH_STD)_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',REF_DIR=$(REF_DIR),PATH_STD=$(PATH_STD)'

taxonomy_run_ARGS = MODULE_PATH=scripts/2_taxonomy/2.01_rnv_run_taxonomy.py \
	SOURCE_FOLDER=$(ANNOTATION_ROOT)/sample/$(SPLIT)/@P@ \
	OUTPUT_FOLDER=$(INFERENCE_DIR)/@P@ \
	OUTPUT_PATTERN='{platform}_{n}_class_ids_$(DATA_TAX)_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',DATA_TAX=$(DATA_TAX)'

judge_ARGS = MODULE_PATH=scripts/2_taxonomy/2.02_rnv_run_judge.py \
	MODEL_CONFIG=$(MODEL_CONFIG_JUDGE) INPUT_GLOB='*.json' \
	SOURCE_FOLDER=$(INFERENCE_DIR)/@P@ \
	OUTPUT_FOLDER=$(JUDGE_DIR)/@P@ \
	OUTPUT_PATTERN='{stem}_judge_$(basename $(MODEL_CONFIG_JUDGE)).json' \
	EXTRA_EXPORT=',DATA_TAX=$(DATA_TAX)'

# SPLIT=smoke is only 5 paths per platform, so all platforms run in ONE job (INPUT_GLOB with a platform level;
# the output still goes to <platform>/ sub-folders). Starting the vLLM servers takes longer than the work.
smoke_NODES := 1
smoke_TIME  := 00:15:00
# SPLIT=pool (the paths the model labels for the annotation examples, 2.08) is also one job: ~500 paths per platform
pool_NODES  := 1
pool_TIME   := 00:30:00
# SPLIT=testval (the 300 paths to annotate, 2.03) is one job too
testval_NODES := 1
testval_TIME  := 00:30:00
taxonomy_run_smoke_ARGS = MODULE_PATH=scripts/2_taxonomy/2.01_rnv_run_taxonomy.py \
	INPUT_GLOB='*/*.csv' \
	SOURCE_FOLDER=$(SAMPLE_ROOT)/$(SPLIT) \
	OUTPUT_FOLDER=$(INFERENCE_DIR) \
	OUTPUT_PATTERN='{platform}_{n}_class_ids_$(DATA_TAX)_$(COUNTRIES)_$(MODEL_NAME).json' \
	EXTRA_EXPORT=',DATA_TAX=$(DATA_TAX)'

judge_smoke_ARGS = MODULE_PATH=scripts/2_taxonomy/2.02_rnv_run_judge.py \
	MODEL_CONFIG=$(MODEL_CONFIG_JUDGE) INPUT_GLOB='*/*.json' \
	SOURCE_FOLDER=$(INFERENCE_DIR) \
	OUTPUT_FOLDER=$(JUDGE_DIR) \
	OUTPUT_PATTERN='{stem}_judge_$(basename $(MODEL_CONFIG_JUDGE)).json' \
	EXTRA_EXPORT=',DATA_TAX=$(DATA_TAX)'

# ---- generic submit: needs JOB SUB NODES TIME MODULE_PATH SOURCE_FOLDER OUTPUT_FOLDER OUTPUT_PATTERN; optional INPUT_GLOB (default *.csv) ----
.PHONY: llm-run
llm-run:
	@test -n "$(MODEL_DIR)" && test -n "$(ROOT_DIR)" && test -n "$(DATA_DIR)" || (echo "ERROR: MODEL_DIR, ROOT_DIR and DATA_DIR must be set in .env (see .env.example)" && exit 1)
	@test -n "$(SUB)"   || (echo "ERROR: SUB is required" && exit 1)
	@test -n "$(NODES)" || (echo "ERROR: NODES is required" && exit 1)
	@test -n "$(TIME)"  || (echo "ERROR: TIME is required" && exit 1)
	@echo ">>> [$(JOB) $(SUB)] nodes=$(NODES) time=$(TIME) partition=$(PARTITION)"
	@echo ">>> Input:  $(SOURCE_FOLDER)"
	@echo ">>> Output: $(OUTPUT_FOLDER)/$(OUTPUT_PATTERN)"
	@mkdir -p "$(OUTPUT_FOLDER)" logs
	sbatch -A $(ACCOUNT) $(DEP) -p $(PARTITION) --time=$(TIME) \
		--job-name=$(JOB)_$(SUB) \
		--nodes=$(NODES) --ntasks-per-node=1 \
		--gpus-per-node=$(GPUS_PER_NODE) \
		--cpus-per-task=$$(( $(GPUS_PER_NODE) * $(CPUS_PER_GPU) )) \
		--output="logs/$(JOB)_$(SUB)_%j.out" \
		--error="logs/$(JOB)_$(SUB)_%j.err" \
		--export="ALL,MODEL_DIR=$(MODEL_DIR),MODEL_CONFIG=$(MODEL_CONFIG),SOURCE_FOLDER=$(SOURCE_FOLDER),OUTPUT_FOLDER=$(OUTPUT_FOLDER),MODULE_PATH=$(MODULE_PATH),OUTPUT_PATTERN=$(OUTPUT_PATTERN),INPUT_GLOB=$(INPUT_GLOB),GPUS_PER_NODE=$(GPUS_PER_NODE)$(EXTRA_EXPORT)" \
		$(LAUNCHER)

# $(1) = target prefix (e.g. taxonomy-run), $(2) = variable prefix (e.g. taxonomy_run), $(3) = platform
define LLM_RULE
.PHONY: $(1)-$(3)
$(1)-$(3):
	@$$(MAKE) --no-print-directory llm-run JOB=$(1) SUB=$(3) NODES=$$(or $$(NODES),$$($(2)_NODES_$(3))) TIME=$$(or $$(TIME),$$($(2)_TIME_$(3))) $$(subst @P@,$(3),$$($(2)_ARGS))
endef
$(foreach p,$(PLATFORMS),$(eval $(call LLM_RULE,taxonomy,taxonomy,$(p))))
$(foreach p,$(PLATFORMS),$(eval $(call LLM_RULE,path_std,path_std,$(p))))
$(foreach p,$(PLATFORMS),$(eval $(call LLM_RULE,path_std-run,path_std_run,$(p))))
$(foreach p,$(PLATFORMS),$(eval $(call LLM_RULE,taxonomy-run,taxonomy_run,$(p))))
$(foreach p,$(PLATFORMS),$(eval $(call LLM_RULE,judge,judge,$(p))))

.PHONY: taxonomy path_std taxonomy-run path_std-run path_std-check
taxonomy: $(addprefix taxonomy-,$(PLATFORMS)) ## Submit the taxonomy for all platforms
path_std: $(addprefix path_std-,$(PLATFORMS)) ## Submit path standardisation (1.02) for all platforms
ifeq ($(SPLIT),smoke)
path_std-run:
	@$(MAKE) --no-print-directory llm-run JOB=path_std-run SUB=$(SPLIT) NODES=$(or $(NODES),$($(SPLIT)_NODES)) TIME=$(or $(TIME),$($(SPLIT)_TIME)) $(path_std_run_smoke_ARGS)
else
path_std-run: $(addprefix path_std-run-,$(PLATFORMS)) ## Path standardisation of a sample (SPLIT=smoke|test|validation; smoke = one job)
endif

path_std-check: ## pytest on the path standardisation output (SPLIT=...)
	@mkdir -p $(REPORT_DIR)
	$(PYTHON) -m pytest tests/test_path_std_output.py -v --inference-dir=$(STD_DIR) --input-dir=$(SAMPLE_ROOT)/$(SPLIT) --ref-dir=$(REF_DIR) --results-json=$(REPORT_DIR)/$(SPLIT)_path_std_pytest.json

ifeq ($(SPLIT),full)
# the production run on all clean paths of the merged structures: same as `make taxonomy`
taxonomy-run: taxonomy
else ifneq ($(filter smoke pool testval,$(SPLIT)),)
# one job for all platforms
taxonomy-run:
	@$(MAKE) --no-print-directory llm-run JOB=taxonomy-run SUB=$(SPLIT) NODES=$(or $(NODES),$($(SPLIT)_NODES)) TIME=$(or $(TIME),$($(SPLIT)_TIME)) $(taxonomy_run_smoke_ARGS)
else
taxonomy-run: $(addprefix taxonomy-run-,$(PLATFORMS)) ## Run the taxonomy on a sample (SPLIT=smoke|pool|testval|full; smoke, pool and testval = one job; full = all paths, as make taxonomy)
endif

.PHONY: judge judge-check-model
judge-check-model:
	@test "$(MODEL_CONFIG)" != "$(MODEL_CONFIG_JUDGE)" || (echo "ERROR: the judge must be a different model than the taxonomy model ($(MODEL_CONFIG))" && exit 1)
ifeq ($(SPLIT),smoke)
judge: judge-check-model
	@$(MAKE) --no-print-directory llm-run JOB=judge SUB=smoke NODES=$(or $(NODES),$(smoke_NODES)) TIME=$(or $(TIME),$(smoke_TIME)) $(judge_smoke_ARGS)
else
judge: judge-check-model $(addprefix judge-,$(PLATFORMS)) ## Run the LLM judge on the taxonomy output (SPLIT=smoke|test|validation; smoke = one job)
endif


#----------------------------------------------------------------------------------
# JOB CONTROL
#----------------------------------------------------------------------------------
.PHONY: jobs cancel
jobs: ## Show your queued and running jobs
	squeue -u $(USER) -o "%.10i %.22j %.9P %.8T %.10M %.10l %.6D %R"

# make cancel                      cancels ALL your jobs
# make cancel NAME=taxonomy_tiktok cancels only jobs with that name
cancel: ## Cancel all your jobs (NAME=<job name> for one job only)
	scancel -u $(USER) $(if $(NAME),--name=$(NAME))
	@echo "Cancelled $(if $(NAME),jobs named $(NAME),all jobs of $(USER))"


#----------------------------------------------------------------------------------
# TAXONOMY PHASES: smoke -> test -> validation
#----------------------------------------------------------------------------------
# 0. make clean_paths                        0.04: clean paths of the merged structures; the samples are drawn from them
# 1. make smoke-select                       2.00: 5 dissimilar paths per platform (needs EMBEDDING_MODEL in .env)
#    make sample-check                       pytest: samples from the cleaned structures, disjoint; smoke dissimilar
#    make taxonomy-sample                    2.03: ONE sample of 300 paths over the platforms (more data, more paths), without smoke paths
# 2. make taxonomy-run SPLIT=smoke          run the taxonomy (GPU; smoke is one job for all platforms)
#    make inference-check SPLIT=smoke        pytest on the output; on failure the judge is submitted
#    make report SPLIT=smoke                 HTML report: pytest, judge, (human evaluation)
# 3. test and validation: make taxonomy-run SPLIT=testval (the model on the one annotation sample), annotate in the interface, then make taxonomy-split; once the human annotations are in:
#    make eval-human SPLIT=test              2.06: accuracy against the annotations
#    make report SPLIT=test

.PHONY: smoke-select sample-check inference-check eval-human report test
smoke-select: ## Select the smoke sample: 5 dissimilar paths per platform
	@test -n "$(EMBEDDING_MODEL)" || (echo "ERROR: set EMBEDDING_MODEL in .env (sentence-transformers model, see .env.example)" && exit 1)
	$(call CPU,scripts/2_taxonomy/2.00_rnv_select_smoke_sample.py)

sample-check: ## pytest: samples come from the cleaned structures, are disjoint; smoke is small and dissimilar
	$(PYTHON) -m pytest tests/test_samples.py -v --sample-root=$(SAMPLE_ROOT) --cleaned-dir=$(CLEANED_ROOT)

inference-check: ## pytest on the taxonomy output; submits the judge if it fails (SPLIT=...)
	@mkdir -p $(REPORT_DIR)
	$(PYTHON) -m pytest tests/test_inference_output.py -v --inference-dir=$(INFERENCE_DIR) --input-dir=$(SAMPLE_ROOT)/$(SPLIT) --results-json=$(REPORT_DIR)/$(SPLIT)_pytest.json \
		|| (echo ">>> pytest failed: submitting the judge ($(MODEL_CONFIG_JUDGE))" && $(MAKE) --no-print-directory judge SPLIT=$(SPLIT) && exit 1)

eval-human: ## Accuracy against the human annotations (SPLIT=test|validation)
	$(call CPU,scripts/2_taxonomy/2.06_rnv_evaluate_human_annotations.py,--split $(SPLIT))

report: ## Build the HTML report (SPLIT=smoke|test|validation)
	$(call CPU,scripts/2_taxonomy/2.07_rnv_build_report.py,--split $(SPLIT))

test: ## Run the unit tests (the data checks need their options and skip otherwise)
	$(PYTHON) -m pytest tests -v


#----------------------------------------------------------------------------------
# VALIDATION AND VISUALISATION (CPU only)
#----------------------------------------------------------------------------------
id_std_val: ## Validate the id standardisation test run
	$(call CPU,scripts/1_path_standardisation/1.01.01_rnv_validate_test_id_standardisation.py)

id_std_viz: ## Visualise id standardisation validation
	$(call CPU,scripts/1_path_standardisation/1.01.02_rnv_visualisation_validation_id_standardisation.py)

taxonomy-sample: ## Draw the 300 paths to annotate (FORCE=1 to re-draw; one sample, test/validation are split after annotating; without the smoke sample)
	$(call CPU,scripts/2_taxonomy/2.03_rnv_sample_test_validation.py,draw $(if $(FORCE),--force))

taxonomy-reliability: ## Intercoder reliability (Krippendorff's alpha, Cohen's kappa) of the interface CSVs in annotation/testval/
	$(call CPU,scripts/2_taxonomy/2.11_rnv_intercoder_reliability.py)

taxonomy-split: ## After annotating: split the interface CSVs (annotation/testval/*.csv) into test and validation annotations
	$(call CPU,scripts/2_taxonomy/2.03_rnv_sample_test_validation.py,split)

# The model's predictions for the annotation interface: prompt kmetty2026 (five labels), the annotation sample (testval), no
# YouTube, in ONE job (300 paths; starting the servers takes longer than the work). Output is saved per split and
# platform: <ANNOTATION_ROOT>/inference/02_path_classification_kmetty2026/<split>/<platform>/
ANNOTATION_PLATFORMS := facebook instagram tiktok x
ANNOTATION_TAX       := kmetty2026
ANNOTATION_GLOB      := $(subst $(eval ) ,:,$(foreach p,$(ANNOTATION_PLATFORMS),testval/$(p)/*.csv))
.PHONY: annotation-interface-smoke
annotation-interface-smoke: ## Test version of the interface from the smoke sample (20 paths) -> annotation/annotation_interface_smoke.html
	PYTHONPATH=. $(PYTHON) scripts/2_taxonomy/2.09_rnv_build_annotation_interface.py --smoke

# Paths of taxonomy-run SPLIT=testval without a valid prediction (2.10): prepare (CPU, seconds) -> annotation-retry (one GPU job) -> merge.
.PHONY: annotation-retry-prepare annotation-retry annotation-retry-merge
annotation-retry-prepare: ## Collect the failed paths of taxonomy-run SPLIT=testval into sample_retry/
	PYTHONPATH=. $(PYTHON) scripts/2_taxonomy/2.10_rnv_retry_failed_annotation.py prepare

annotation-retry: ## Re-run the failed paths (one GPU job; run annotation-retry-prepare first)
	@test -d $(ANNOTATION_ROOT)/sample_retry || (echo "ERROR: run make annotation-retry-prepare first" && exit 1)
	@$(MAKE) --no-print-directory llm-run JOB=annotation-retry SUB=all NODES=$(or $(NODES),1) TIME=$(or $(TIME),00:20:00) \
		MODULE_PATH=scripts/2_taxonomy/2.01_rnv_run_taxonomy.py \
		INPUT_GLOB='$(ANNOTATION_GLOB)' \
		SOURCE_FOLDER=$(ANNOTATION_ROOT)/sample_retry \
		OUTPUT_FOLDER=$(ANNOTATION_ROOT)/inference/02_path_classification_$(ANNOTATION_TAX)_retry \
		OUTPUT_PATTERN='{platform}_{n}_class_ids_$(ANNOTATION_TAX)_$(COUNTRIES)_$(MODEL_NAME).json' \
		EXTRA_EXPORT=',DATA_TAX=$(ANNOTATION_TAX)'

annotation-retry-merge: ## Merge the valid retry answers into the taxonomy-run SPLIT=testval output
	PYTHONPATH=. $(PYTHON) scripts/2_taxonomy/2.10_rnv_retry_failed_annotation.py merge

# Annotation interface for the participants (2.09): needs taxonomy-sample and taxonomy-run SPLIT=testval.
.PHONY: annotation-interface
annotation-interface: ## Build annotation/annotation_interface.html from the annotation sample and the model output (ALLOW_MISSING=1 to build without predictions)
	$(call CPU,scripts/2_taxonomy/2.09_rnv_build_annotation_interface.py,$(if $(ALLOW_MISSING),--allow-missing))

# Example paths per platform and category for the annotation instructions (2.08):
#   make examples-pool  ->  make taxonomy-run SPLIT=pool  ->  make examples
.PHONY: examples-pool examples
examples-pool: ## Draw ~500 random paths per platform for the model to label (annotation examples)
	$(call CPU,scripts/2_taxonomy/2.08_rnv_annotation_examples.py,pool)

examples: ## Pick 3 random example paths per platform and category from the labelled pool
	$(call CPU,scripts/2_taxonomy/2.08_rnv_annotation_examples.py,examples)

taxonomy-accuracy: ## Validate the taxonomy test run
	$(call CPU,scripts/2_taxonomy/2.04_rnv_test_validate_taxonomy.py)

taxonomy-viz: ## Visualise taxonomy results
	$(call CPU,scripts/2_taxonomy/2.05_rnv_visualisation_results_taxonomy.py)
