# Active Fedference source API glossary

Generated from top-level public functions and classes under `src/` using AST parsing. Presence in this inventory does not itself make a symbol stable; consult the API stability policy.

| Module | Name | Kind | Summary |
| --- | --- | --- | --- |
| `analysis.artifacts` | `expected_artifacts` | function | Return the source-declared Stage-02 artifact paths. |
| `analysis.figure_exact_values` | `ConditionalDisplaySummary` | class | One grouped descriptive cell shared by a figure and its fallback. |
| `analysis.figure_exact_values` | `ExactValueTable` | class | One identifier-addressable table derived from a plotted report. |
| `analysis.figure_exact_values` | `FigureExactValuesPayload` | class | Complete accessibility fallback artifact for the declared figure set. |
| `analysis.figure_exact_values` | `build_figure_exact_values` | function | Build every declared exact-value fallback from the reports used to plot it. |
| `analysis.figure_exact_values` | `conditional_display_summaries` | function | Return the review grid's grouped means and half min/max spans. |
| `analysis.figure_exact_values` | `render_figure_exact_values_markdown` | function | Render deterministic, human-readable Markdown tables from exact values. |
| `analysis.producers.bnn` | `BnnTorchOptions` | class | Validated optional keyword arguments for the Torch complement. |
| `analysis.report_schemas` | `check_figure_contract` | function | Validate the declared report fields consumed by one figure generator. |
| `analysis.report_schemas` | `validate_report` | function | Validate one report or figure-registry payload before it is written. |
| `analysis.schemas.aggregation_diagnostics` | `HeuristicCharacterizationReport` | class | Top-level payload written to ``heuristic_characterization.json``. |
| `analysis.schemas.aggregation_diagnostics` | `RobustInfluenceWeightsReport` | class | Top-level payload written to ``robust_influence_weights.json``. |
| `analysis.schemas.aggregation_diagnostics` | `VariationalAggregationReport` | class | Top-level payload written to ``variational_aggregation.json``. |
| `analysis.schemas.application_integrity_flow` | `ApplicationIntegrityFlowReport` | class | Source-owned payload for the application integrity flow figure. |
| `analysis.schemas.belief_sharing` | `BeliefSharingReport` | class | Top-level payload written to ``belief_sharing.json``. |
| `analysis.schemas.bnn_robustness` | `BnnRobustnessReport` | class | Top-level payload written to ``bnn_robustness.json``. |
| `analysis.schemas.bnn_torch` | `BnnTorchOkReport` | class | Executed PyTorch complement payload written to ``bnn_torch.json``. |
| `analysis.schemas.bnn_torch` | `BnnTorchSkippedReport` | class | Degradation payload when the PyTorch optional extra is unavailable. |
| `analysis.schemas.contamination` | `ContaminationGalleryCell` | class | One seed-aggregated contamination-gallery mechanism cell. |
| `analysis.schemas.contamination` | `ContaminationGalleryReport` | class | Top-level payload written to ``contamination_gallery.json``. |
| `analysis.schemas.contamination` | `RobustnessOnsetCell` | class | One pooled-method, seed-aggregated robustness-onset rate cell. |
| `analysis.schemas.contamination` | `RobustnessOnsetReport` | class | Top-level payload written to ``robustness_onset.json``. |
| `analysis.schemas.evidence_replication_map` | `EvidenceReplicationMapReport` | class | Source-owned payload for the evidence and replication map. |
| `analysis.schemas.figure_registry` | `FigureMetadataEntry` | class | Per-figure metadata payload written inside ``figure_registry.json``. |
| `analysis.schemas.figure_registry` | `FigureRegistryPayload` | class | Top-level figure registry payload. |
| `analysis.schemas.hierarchical_bmr` | `HierarchicalBmrReport` | class | Top-level payload written to ``hierarchical_bmr.json``. |
| `analysis.schemas.learning` | `EfeDecompositionReport` | class | Top-level payload written to ``efe_decomposition.json``. |
| `analysis.schemas.learning` | `EmergenceReport` | class | Top-level payload written to ``emergence.json``. |
| `analysis.schemas.learning` | `LanguageAcquisitionReport` | class | Top-level payload written to ``language_acquisition.json``. |
| `analysis.schemas.observer_worlds` | `ComplexityScalingReport` | class | Top-level payload written to ``complexity_scaling.json``. |
| `analysis.schemas.observer_worlds` | `ConditionalWorldReport` | class | Top-level payload written to ``conditional_world.json``. |
| `analysis.schemas.observer_worlds` | `DisjointFovWorldReport` | class | Top-level payload written to ``disjoint_fov_world.json``. |
| `analysis.schemas.parameter_recovery` | `ParameterRecoveryReport` | class | Top-level payload written to ``parameter_recovery.json``. |
| `analysis.schemas.primitives` | `FigureDependencyContract` | class | Declared top-level report fields consumed by one figure generator. |
| `analysis.schemas.primitives` | `ReportSchemaError` | class | Raised when a report or figure-registry payload violates its schema. |
| `analysis.schemas.primitives` | `SchemaDefinition` | class | Shallow top-level schema definition. |
| `analysis.schemas.review_grid` | `ReviewGridReport` | class | Top-level payload written to ``robustness_review_grid.json``. |
| `analysis.schemas.robustness_sweep` | `RobustnessSweepReport` | class | Top-level payload written to ``robustness_sweep.json``. |
| `analysis.schemas.sensitivity` | `SensitivityReport` | class | Source-bound payload for the two configured sensitivity grids. |
| `analysis.schemas.source_render_provenance` | `SourceRenderProvenanceReport` | class | Source-owned payload for producer order and stale invalidation. |
| `analysis.schemas.study_summaries` | `BeliefQualityReport` | class | Top-level payload written to ``belief_quality.json``. |
| `analysis.schemas.study_summaries` | `CrossStudySummaryReport` | class | Top-level payload written to ``cross_study_summary.json``. |
| `analysis.schemas.worlds` | `HierarchicalWorldReport` | class | Top-level payload written to ``hierarchical_world.json``. |
| `analysis.schemas.worlds` | `MovingWorldReport` | class | Top-level payload written to ``moving_world.json``. |
| `analysis.schemas.worlds` | `NLevel3WorldReport` | class | Top-level payload written to ``nlevel3_world.json``. |
| `analysis.stage_bundle` | `assemble_bundle` | function | Generate derivatives without rerunning any completed scientific report. |
| `analysis.stage_bundle` | `bundle_files` | function | Use the existing producer's declared artifact boundary, not a second roster. |
| `analysis.stage_bundle` | `import_bundle` | function | Caller holds a short destination lease; partial imports cannot mint acceptance. |
| `analysis.stage_bundle` | `validate_bundle` | function | Rehash the complete source-owned output inventory, including added/removed files. |
| `analysis.stage_catalog` | `report_producers` | function | Bind lazy producers to an already effective configuration and explicit root. |
| `analysis.stage_checkpoint` | `import_report` | function | Import one checked report under a short repository lease; no analysis receipt. |
| `analysis.stage_checkpoint` | `load_checkpoint` | function | A filename alone is never a reusable checkpoint. |
| `analysis.stage_checkpoint` | `preserve_import_target` | function | Refuse concurrent output edits and retain the previous admitted bytes. |
| `analysis.stage_identity` | `output_baseline` | function | Bind replaceable outputs so later peer edits cannot be clobbered by import. |
| `analysis.stage_identity` | `runtime_identity` | function | Bind actual Python, numerical packages and thread selectors, without host paths. |
| `analysis.stage_identity` | `source_names` | function | Bind the full admitted source/resource roster, including additions. |
| `analysis.stage_identity` | `validate_source_tree` | function | Reject source links before fingerprinting can read through them. |
| `analysis.stage_io` | `StageError` | class | A staged run's identity, artifact or operation is inadmissible. |
| `analysis.stage_io` | `atomic_bytes` | function | Replace one validated artifact atomically; retain interrupted temporaries. |
| `analysis.stage_io` | `confined` | function | Refuse noncanonical names, symlinks and escapes beneath an owned root. |
| `analysis.stage_io` | `digest` | function | Hash exact bytes rather than a path or modification time. |
| `analysis.stage_io` | `encode` | function | Produce one finite canonical JSON representation. |
| `analysis.stage_io` | `read_json` | function | Reject ambiguous JSON before interpreting a marker or report. |
| `analysis.stage_process` | `StageCancelled` | class | A Python producer observed its owned supervisor's termination request. |
| `analysis.stage_process` | `StageTimedOut` | class | The worker's own budget expired, independently of its supervisor. |
| `analysis.stage_process` | `inherit_workspace_lock` | function | Keep the same kernel lock alive across supervisor death, before recording a PID. |
| `analysis.stage_process` | `request_cancel` | function | Request cooperative cancellation of one named attempt, without signalling others. |
| `analysis.stage_process` | `workspace_lock` | function | Serialize this external workspace only; never acquire a collection lease. |
| `analysis.stage_process` | `writer_held` | function | Observe the kernel lock without creating files or trusting an active record. |
| `analysis.stage_runner` | `run_stage` | function | Run or reuse exactly one requested stage, with fail-closed identity validation. |
| `analysis.stage_worker` | `worker` | function | Execute the admitted frozen producer and commit its report before its marker. |
| `analysis.stage_workspace` | `admit_workspace` | function | Revalidate the complete identity before compute, reuse or import. |
| `analysis.stage_workspace` | `prepare_workspace` | function | Freeze source/config/seed inputs under a short caller-held repository lease. |
| `analysis.visual_contracts` | `ApplicationIntegrityFlowReport` | class | Typed payload for the application integrity and solver-health figure. |
| `analysis.visual_contracts` | `EvidenceLane` | class | One claim-owner lane in the evidence and replication map. |
| `analysis.visual_contracts` | `EvidenceReplicationMapReport` | class | Typed payload for the evidence-class and replication-unit map. |
| `analysis.visual_contracts` | `FlowEdge` | class | One directed relation in a source-owned explanatory flow. |
| `analysis.visual_contracts` | `FlowNode` | class | One labeled node in a source-owned explanatory flow. |
| `analysis.visual_contracts` | `SourceRenderProvenanceReport` | class | Typed payload for the source-to-render provenance and invalidation map. |
| `analysis.visual_contracts` | `VerificationLevel` | class | One application-receipt verification level and its interpretation. |
| `analysis.visual_contracts` | `application_integrity_flow_contract` | function | Return a defensive copy of the application integrity flow contract. |
| `analysis.visual_contracts` | `evidence_replication_map_contract` | function | Return a defensive copy of the evidence and replication map contract. |
| `analysis.visual_contracts` | `source_render_provenance_contract` | function | Return a defensive copy of the source-to-render provenance contract. |
| `analysis.workflow` | `DuplicateArtifactError` | class | A report producer attempted to reuse an accepted artifact key or path. |
| `analysis.workflow` | `effective_analysis_config` | function | Resolve unchanged scientific budgets for direct and staged producers. |
| `analysis.workflow` | `main` | function | Run the analysis pipeline and print every artifact path to stdout. |
| `analysis.workflow` | `resolve_analysis_profile` | function | Return the effective workflow budget profile for a project root. |
| `analysis.workflow` | `run_analysis_pipeline` | function | Run every fedference experiment, write reports + figures, return paths. |
| `documentation` | `build_api_reference_markdown` | function | Return the source-owned static API reference. |
| `documentation` | `run_api_doc_generation` | function | Generate the source-derived glossary and static API reference. |
| `experiment_config` | `ExperimentConfig` | class | Frozen Active Fedference parameters from ``config.yaml`` -> ``experiment:``. |
| `experiment_config` | `load_experiment_config` | function | Load the canonical publication config, failing closed on malformed YAML. |
| `experiment_config` | `load_manuscript_config` | function | Load and validate the canonical manuscript YAML structure. |
| `fedference.agents` | `Observation` | class | One multi-factor observation for a sentinel. |
| `fedference.agents` | `Sentinel` | class | A single active-inference sentinel with a Markov-blanket partition. |
| `fedference.agents` | `SentinelEnsemble` | class | A colony of sentinels with private gaze and shared location/proximity/pose. |
| `fedference.aggregation` | `AggregationConfig` | class | Validated, serializable configuration shared by every aggregation adapter. |
| `fedference.aggregation` | `AggregationResult` | class | Consensus plus per-agent influence diagnostics. |
| `fedference.aggregation` | `AggregatorProtocol` | class | Callable server-side aggregation boundary used by federation adapters. |
| `fedference.aggregation` | `aggregate_result` | function | Canonical aggregation dispatcher returning consensus and diagnostics. |
| `fedference.aggregation` | `aggregation_free_energy` | function | Variational free energy minimized by :func:`variational_aggregate`. |
| `fedference.aggregation` | `log_linear_pool` | function | Return the project's product-of-experts consensus. |
| `fedference.aggregation` | `robust_aggregate` | function | Robustly fuse agent beliefs by iterative divergence-reweighting. |
| `fedference.aggregation` | `variational_aggregate` | function | Objective-backed conservative fusion on the stated finite-simplex free energy. |
| `fedference.aggregation_comparators` | `ComparatorResult` | class | Consensus and convergence diagnostics for an experimental comparator. |
| `fedference.aggregation_comparators` | `clr_geometric_median_pool` | function | Pool beliefs by a weighted geometric median in CLR coordinates. |
| `fedference.aggregation_comparators` | `linear_opinion_pool` | function | Weighted arithmetic mixture of categorical beliefs. |
| `fedference.application` | `AgentPosterior` | class | One identified caller-supplied categorical posterior and base weight. |
| `fedference.application` | `LabeledAggregationRequest` | class | Validated labeled input envelope for one categorical aggregation. |
| `fedference.application` | `LabeledAggregationResult` | class | Labeled consensus and complete solver diagnostics; no decision semantics. |
| `fedference.application` | `aggregate_labeled` | function | Aggregate one labeled request through the canonical domain dispatcher once. |
| `fedference.application` | `load_labeled_aggregation_request` | function | Load strict labeled-request JSON from an explicit caller-owned path. |
| `fedference.bayesian_model_reduction` | `greedy_reduce` | function | Greedy multi-hypothesis structure learning by iterated model reduction. |
| `fedference.bayesian_model_reduction` | `hierarchical_reduce` | function | Score which levels of a hierarchical POMDP earn their structural keep. |
| `fedference.bayesian_model_reduction` | `log_beta` | function | Return ``lnB(a) = sum_k gammaln(a_k) - gammaln(sum_k a_k)``. |
| `fedference.bayesian_model_reduction` | `reduce` | function | Score a Dirichlet model reduction via the Beta-function free energy. |
| `fedference.bayesian_model_reduction` | `reduced_posterior` | function | Closed-form reduced posterior ``post + reduced_prior - prior``. |
| `fedference.belief_sharing` | `SharingRoundResult` | class | Complete diagnostics for one in-process belief-sharing round. |
| `fedference.belief_sharing` | `share_round_result` | function | Run one federated belief-sharing round over a shared factor. |
| `fedference.belief_updating` | `infer_states` | function | One-step variational posterior over hidden states (Friston Eq. 4). |
| `fedference.belief_updating` | `vfe` | function | Variational free energy ``F[q]`` for a belief ``qs`` (Friston 2024). |
| `fedference.benchmark` | `load_tabular_csv` | function | Load a numeric-feature + integer-``label`` CSV into ``(features, labels)``. |
| `fedference.benchmark` | `run_benchmark` | function | Federated tabular classification with contaminated clients. |
| `fedference.benchmark` | `run_external_benchmark_pack` | function | Run the preregistered three-dataset pack without pooling nested seeds. |
| `fedference.benchmark` | `run_external_dataset_benchmark` | function | Fetch, verify, and run one registered UCI benchmark. |
| `fedference.benchmark` | `summarize_external_benchmark_rows` | function | Summarize seed-level rows without treating seeds as datasets. |
| `fedference.bnn_baseline` | `contaminate` | function | Flip a ``fraction`` of binary labels, biased toward high-leverage outliers. |
| `fedference.bnn_baseline` | `fed_gvi_logreg` | function | Run the federated logistic-regression baseline and return its result. |
| `fedference.bnn_baseline` | `make_blobs` | function | Synthetic 2-D, 2-class Gaussian blobs. |
| `fedference.bnn_baseline_torch` | `PointMassMLP` | class | Deterministic point-estimate MLP with a beta-loss FedGVI objective. |
| `fedference.bnn_baseline_torch` | `federated_bnn_round` | function | One round of federated point-mass MLP training. |
| `fedference.bnn_baseline_torch` | `run_bnn_torch_experiment` | function | Run the PyTorch point-mass MLP FedGVI complement end-to-end. |
| `fedference.bnn_fedgvi` | `DiagonalGaussian` | class | Normalized diagonal Gaussian posterior parameters. |
| `fedference.bnn_fedgvi` | `FedGVIServerState` | class | Prior, client sites, and round counter for resumable FedGVI updates. |
| `fedference.bnn_fedgvi` | `GaussianSiteFactor` | class | Possibly unnormalized client factor in Gaussian natural coordinates. |
| `fedference.bnn_fedgvi` | `load_server_checkpoint` | function | Read once, optionally bind to a caller-trusted digest, then validate. |
| `fedference.bnn_fedgvi` | `save_server_checkpoint` | function | Exclusively publish one round-level server checkpoint. |
| `fedference.bnn_variational_torch` | `VariationalMLP` | class | Mean-field variational MLP: diagonal-Gaussian ``q(w)`` over every weight. |
| `fedference.bnn_variational_torch` | `gaussian_kl_reference` | function | One-weight KL via the tested categorical-sibling :func:`gaussian_kl` — the independent reference the module's summed KL is checked against. |
| `fedference.calibration` | `CalibrationEpisode` | class | One independent world used only for hyperparameter calibration. |
| `fedference.calibration` | `CalibrationResult` | class | Frozen selected configuration and self-verifying calibration provenance. |
| `fedference.calibration` | `CandidateScore` | class | Calibration score for one candidate configuration. |
| `fedference.calibration` | `calibrate_aggregation` | function | Select and freeze the highest-log-score candidate on calibration data. |
| `fedference.calibration` | `evaluate_locked_aggregation` | function | Evaluate a frozen configuration and reject calibration/evaluation overlap. |
| `fedference.colonies` | `healthy_colony` | function | Build a colony of healthy beliefs; optional jitter when ``rng`` is given. |
| `fedference.colonies` | `soft_colony` | function | Build ``n_agents`` soft healthy beliefs peaked on ``true_state``. |
| `fedference.complexity` | `ComplexityBenchmarkConfig` | class | Seeded, bounded grid for the machine scaling experiment. |
| `fedference.complexity` | `ComplexityEstimate` | class | Concrete dominant-work proxy for one operation and parameter setting. |
| `fedference.complexity` | `ComplexitySpec` | class | One source-bound asymptotic accounting row. |
| `fedference.complexity` | `complexity_catalog` | function | Return the immutable catalog of implementation-derived complexity rows. |
| `fedference.complexity` | `estimate_complexity` | function | Calculate a concrete dominant-work proxy for a catalogued operation. |
| `fedference.contamination` | `contaminate` | function | Corrupt a sentinel belief into an adversarial / miscalibrated report. |
| `fedference.continuous_recovery` | `conjugate_gaussian_posterior` | function | Closed-form Normal-Normal posterior for a mean with known ``obs_var``. |
| `fedference.continuous_recovery` | `recovery_residuals` | function | Off-corner recovery witness: the robust-vs-conjugate posterior gap as a function of ``beta``. |
| `fedference.continuous_recovery` | `robust_gaussian_posterior` | function | Density-power (beta) robust Normal-Normal posterior via weighted fixed point. |
| `fedference.dirichlet_learning` | `DirichletLearningResult` | class | Trajectory of a Dirichlet likelihood-learning run. |
| `fedference.dirichlet_learning` | `expected_likelihood` | function | Expected likelihood ``E[A] = a / sum_o(a)`` (column-normalized). |
| `fedference.dirichlet_learning` | `learn_likelihood` | function | Learn the likelihood ``A`` via conjugate Dirichlet updates (Eqs. 9-12). |
| `fedference.divergences` | `alpha_renyi_divergence` | function | Return FedGVI's Alpha-Rényi divergence. |
| `fedference.divergences` | `divergence` | function | Dispatch a named categorical divergence (``KLD``, ``RKL``, ``AR``, ``TV``). |
| `fedference.divergences` | `gaussian_alpha_renyi` | function | Return the Gaussian Alpha-Rényi divergence used by FedGVI. |
| `fedference.divergences` | `gaussian_kl` | function | Closed-form ``KL(N(mu_q, var_q) \|\| N(mu_p, var_p))`` for 1-D Gaussians. |
| `fedference.divergences` | `gaussian_renyi` | function | Closed-form standard Rényi divergence between two 1-D Gaussians. |
| `fedference.divergences` | `kl_divergence` | function | Return ``KL(q \|\| p) = sum_k q_k log(q_k / p_k)`` in nats (>= 0). |
| `fedference.divergences` | `renyi_divergence` | function | Return the standard Rényi divergence ``D_alpha(q \|\| p)``. |
| `fedference.divergences` | `reverse_kl` | function | Return the reverse KL ``KL(p \|\| q)`` — FedGVI's ``RKL`` client divergence. |
| `fedference.divergences` | `total_variation` | function | Return total-variation distance ``0.5 * sum_k \|q_k - p_k\|`` in [0, 1]. |
| `fedference.evidence_contracts.application_schema` | `ApplicationReceipt` | class | Integrity receipt for one labeled categorical aggregation operation. |
| `fedference.evidence_contracts.application_verification` | `verify_application_receipt` | function | Verify artifact/envelope bindings, source, and the requested solver policy. |
| `fedference.evidence_contracts.custody` | `load_application_receipt` | function | Load and validate one strict application receipt. |
| `fedference.evidence_contracts.custody` | `load_receipt` | function | Auto-detect and load a research or application receipt. |
| `fedference.evidence_contracts.custody` | `load_run_receipt` | function | Load and validate a JSON run receipt. |
| `fedference.evidence_contracts.custody` | `make_artifact_record` | function | Create a receipt record for an existing file below ``root``. |
| `fedference.evidence_contracts.custody` | `write_application_receipt` | function | Exclusively publish one canonical application receipt. |
| `fedference.evidence_contracts.custody` | `write_run_receipt` | function | Exclusively publish a canonical run receipt. |
| `fedference.evidence_contracts.hashing` | `canonical_sha256` | function | Hash a JSON-compatible value using canonical key and separator order. |
| `fedference.evidence_contracts.hashing` | `sha256_file` | function | Return the SHA-256 digest of ``path`` without loading it all into memory. |
| `fedference.evidence_contracts.run_schema` | `RunReceipt` | class | Content-bound receipt for one executed experiment profile. |
| `fedference.evidence_contracts.run_verification` | `verify_run_receipt` | function | Return exact provenance/artifact findings; empty means verified. |
| `fedference.evidence_contracts.schema` | `ArtifactRecord` | class | One output file bound into a run receipt. |
| `fedference.evidence_contracts.specifications` | `DatasetSpec` | class | Legally and byte-level reproducible external dataset declaration. |
| `fedference.evidence_contracts.specifications` | `ExperimentSpec` | class | Decision-complete declaration for one research experiment family. |
| `fedference.evidence_contracts.specifications` | `SourceReference` | class | Pinned scholarly or implementation source used by an experiment. |
| `fedference.evidence_contracts.specifications` | `validate_evidence_report` | function | Validate the typed top-level contract for an executable run report. |
| `fedference.expected_free_energy` | `EFETerms` | class | The four EFE terms for one policy, summed over its horizon. |
| `fedference.expected_free_energy` | `decompose` | function | Closed-form EFE decomposition for one policy over a categorical POMDP. |
| `fedference.expected_free_energy` | `preferred_outcomes` | function | Preferred-outcome distribution ``p(o) = softmax(C)`` from log-preferences ``C``. |
| `fedference.experiments.belief_sharing` | `run_belief_sharing` | function | Run the categorical belief-sharing source-mechanism analogue. |
| `fedference.experiments.belief_sharing` | `run_emergence` | function | Run the categorical BMR source-mechanism analogue related to Fig. 9. |
| `fedference.experiments.belief_sharing` | `run_language_acquisition` | function | Run one categorical language-learning trajectory. |
| `fedference.experiments.belief_sharing` | `summarize_language_acquisition` | function | Summarize language learning across independent seeded trajectories. |
| `fedference.experiments.complexity` | `run_complexity_scaling` | function | Run and return the source-bound complexity calculation and measurements. |
| `fedference.experiments.conditional_world` | `ConditionalScenario` | class | One preregistered world/target/observability/weighting cell. |
| `fedference.experiments.conditional_world` | `conditional_scenario_grid` | function | Return the source-owned finite grid before results are inspected. |
| `fedference.experiments.conditional_world` | `run_belief_quality_sensitivity` | function | Score naive and robust consensus beliefs on a fixed conditional subset. |
| `fedference.experiments.conditional_world` | `run_conditional_world_generalization` | function | Run the pre-registered world/target/observability attack grid. |
| `fedference.experiments.cross_study` | `summarize_cross_study` | function | Collect per-study signed contrasts across multiple seeds. |
| `fedference.experiments.diagnostics` | `run_bnn_robustness_report` | function | Exploratory two-configuration point-estimate proxy under contamination. |
| `fedference.experiments.diagnostics` | `run_efe_decomposition_report` | function | Closed-form EFE decomposition of one sentinel policy. |
| `fedference.experiments.diagnostics` | `run_influence_weights_report` | function | Server-side robust pooling influence weights on a contaminated colony. |
| `fedference.experiments.diagnostics` | `run_variational_aggregation_report` | function | Diagnostics for the objective-backed variational aggregator. |
| `fedference.experiments.gallery` | `run_contamination_gallery` | function | Descriptive pooled-method summary under each contamination mechanism. |
| `fedference.experiments.gallery` | `run_robustness_onset` | function | Per-mechanism descriptive onset for a pooled display robust member. |
| `fedference.experiments.heuristic_characterization` | `characterization_grid` | function | Run a small declared MAJ-1 scenario grid. |
| `fedference.experiments.heuristic_characterization` | `empirical_breakdown` | function | Measure the breakdown point of both server aggregators on the same colony. |
| `fedference.experiments.heuristic_characterization` | `numerical_influence_function` | function | Finite-difference empirical influence of one agent under ``robust_aggregate``. |
| `fedference.experiments.heuristic_characterization` | `run_heuristic_characterization` | function | JSON-serialisable characterization report: breakdown points plus a numerical influence sweep of one contaminating agent at the study settings. |
| `fedference.experiments.navigation` | `run_disjoint_fov_world` | function | Multi-agent moving world: each agent sees only ``fov_width`` consecutive positions. |
| `fedference.experiments.navigation` | `run_efe_navigation_test` | function | Compare EFE-guided vs. random movement combined with belief sharing. |
| `fedference.experiments.parameter_recovery` | `run_parameter_recovery` | function | Measure finite-grid acuity recovery on the configured synthetic world. |
| `fedference.experiments.report_bundle` | `disjoint_fov_report` | function | Disjoint-FOV necessity contrast plus EFE-navigation multi-seed statistics. |
| `fedference.experiments.report_bundle` | `hierarchical_world_report` | function | Point estimate at ``seed`` plus multi-seed location-accuracy statistics. |
| `fedference.experiments.report_bundle` | `moving_world_report` | function | Moving-world report with multi-seed accuracy and EFE-vs-isolated statistics. |
| `fedference.experiments.report_bundle` | `nlevel3_world_report` | function | Point estimate at ``seed`` plus multi-seed 3-level location-accuracy statistics. |
| `fedference.experiments.review_grid` | `run_review_grid` | function | Run the expanded finite review grid with selection-free payloads. |
| `fedference.experiments.robustness` | `run_robustness_sweep` | function | Sweep contamination rate x divergence; earn the robust-vs-naive verdict. |
| `fedference.experiments.sensitivity` | `run_belief_sharing_sensitivity` | function | 2-D location-accuracy sweep over sensor acuity x colony size. |
| `fedference.experiments.sensitivity` | `run_hierarchical_sensitivity` | function | 2-D location-accuracy sweep for the hierarchical POMDP. |
| `fedference.experiments.worlds` | `run_3level_world` | function | Study 7 — 3-level hierarchical federation (L3=meta-context → L2=context → L1=location). |
| `fedference.experiments.worlds` | `run_hierarchical_bmr` | function | Run a configured hierarchical surprise-threshold control. |
| `fedference.experiments.worlds` | `run_hierarchical_world` | function | Study 6 — hierarchical federation at L1 (location) and L2 (context). |
| `fedference.experiments.worlds` | `run_moving_world` | function | Moving-world federation: isolated vs communicating vs EFE-guided (V4). |
| `fedference.experiments.worlds` | `run_nlevel_world` | function | Study 7 variant — generic N-level hierarchical federation. |
| `fedference.external_data` | `ExternalDataset` | class | Parsed external dataset plus byte-level provenance. |
| `fedference.external_data` | `fetch_external_dataset` | function | Download-if-needed, verify, and parse a registered external dataset. |
| `fedference.external_data` | `load_dataset_archive` | function | Verify and parse one archive according to its declared registry spec. |
| `fedference.federation.process` | `MultiprocessRoundResult` | class | Server diagnostics and ordered worker results from one process round. |
| `fedference.federation.process` | `run_multiprocess_round` | function | Run one process round and return the legacy consensus array. |
| `fedference.federation.process` | `run_multiprocess_round_result` | function | Run one spawned-process round and return complete server diagnostics. |
| `fedference.federation.server` | `FederationServer` | class | Collects beliefs from n_workers, aggregates, broadcasts consensus. |
| `fedference.federation.socket_transport` | `PersistentReplayGuard` | class | SQLite-backed round-id guard that survives process restarts. |
| `fedference.federation.socket_transport` | `ReplayFinding` | class | One stable, machine-readable socket replay finding. |
| `fedference.federation.socket_transport` | `ReplayGuard` | class | In-memory guard against round-id reuse within one running process. |
| `fedference.federation.socket_transport` | `ReplayValidationResult` | class | Integrity and solver-health verdict for a digest-only socket replay. |
| `fedference.federation.socket_transport` | `SocketRoundResult` | class | Complete local and transport diagnostics for one loopback round. |
| `fedference.federation.socket_transport` | `aggregation_config_from_replay` | function | Recover and strictly validate the configuration recorded by a replay. |
| `fedference.federation.socket_transport` | `inspect_socket_replay` | function | Inspect replay integrity and report solver health separately. |
| `fedference.federation.socket_transport` | `load_socket_replay` | function | Load a persisted digest-only socket replay log. |
| `fedference.federation.socket_transport` | `run_socket_round` | function | Run one loopback round and return the protocol-v1 compatibility mapping. |
| `fedference.federation.socket_transport` | `run_socket_round_result` | function | Run one federation round over real loopback TCP sockets. |
| `fedference.federation.socket_transport` | `save_socket_replay` | function | Persist a digest-only socket replay log as deterministic JSON. |
| `fedference.federation.socket_transport` | `validate_socket_replay` | function | Validate replay integrity, returning ``False`` for malformed input. |
| `fedference.federation.transport` | `ProtocolEnvelope` | class | Versioned metadata binding for a serialized federation payload. |
| `fedference.federation.transport` | `deserialize_belief` | function | Deserialize and validate one exact float64 categorical belief. |
| `fedference.federation.transport` | `deserialize_envelope` | function | Validate and unpack bytes produced by :func:`serialize_envelope`. |
| `fedference.federation.transport` | `deserialize_result` | function | Deserialize and validate a result serialized by :func:`serialize_result`. |
| `fedference.federation.transport` | `serialize_belief` | function | Lossless numpy float64 serialization of a 1-D pmf belief array. |
| `fedference.federation.transport` | `serialize_envelope` | function | Bind payload bytes to deterministic, versioned protocol metadata. |
| `fedference.federation.transport` | `serialize_result` | function | Serialize consensus and normalized influence losslessly. |
| `fedference.federation.worker` | `FederationWorker` | class | Sends a belief to the server and receives the consensus. |
| `fedference.generalized_bayes` | `cavity` | function | Return the cavity ``q_{-n}`` with a site factor ``t_n`` removed. |
| `fedference.generalized_bayes` | `generalized_posterior` | function | Closed-form generalized posterior over hidden states. |
| `fedference.generalized_bayes` | `softmax` | function | Numerically stable softmax returning a categorical pmf. |
| `fedference.generalized_bayes` | `update_factor` | function | Return the refreshed local factor ``t_i`` after a client update. |
| `fedference.gnn.admission` | `admit` | function | Admit canonical IR with explicit family semantics; never execute a model. |
| `fedference.gnn.admission` | `content_digest` | function | SHA-256 binds full admitted content and declared provenance, not its truth. |
| `fedference.gnn.admission` | `dumps` | function | Serialize the immutable IR deterministically; re-admit to reject forged values. |
| `fedference.gnn.admission` | `loads` | function | Lossless duplicate-aware JSON admission, not raw GNN duplicate detection. |
| `fedference.gnn.admission_values` | `GNNAdmissionError` | class | Stable machine-readable refusal and exact IR location. |
| `fedference.gnn.backend` | `run_pymdp` | function | Execute admitted categorical data with a locked, isolated upstream process. |
| `fedference.gnn.backend_protocol` | `BackendConfig` | class |  |
| `fedference.gnn.backend_protocol` | `BackendResult` | class |  |
| `fedference.gnn.backend_registry` | `BackendProfile` | class | One admitted runtime identity, separate from its serialization. |
| `fedference.gnn.backend_registry` | `BackendRegistry` | class | Immutable admitted views and an isolated JSON projection. |
| `fedference.gnn.backend_registry` | `load_backend_registry` | function | Parse registry semantics once and retain their admitted field types. |
| `fedference.gnn.backend_registry` | `read_backend_document` | function | Read one strict backend JSON boundary with its existing finding code. |
| `fedference.gnn.backend_replay` | `verify_backend_output` | function | Read actual runtime files and reject refusal, truncation or replay mismatch. |
| `fedference.gnn.gaussian` | `GaussianPosterior` | class | Multivariate conditioning result in the model coordinate units. |
| `fedference.gnn.gaussian` | `gaussian_condition` | function | Condition a full Gaussian on a same-coordinate noisy observation. |
| `fedference.gnn.hierarchy` | `HierarchyParameters` | class | Explicit source-preserving hierarchy overrides; no PMF normalization. |
| `fedference.gnn.hierarchy` | `HierarchyWorld` | class |  |
| `fedference.gnn.hierarchy` | `hierarchy_depth` | function | Select a source-defined suffix; its new root keeps its declared default prior. |
| `fedference.gnn.hierarchy` | `hierarchy_leaf` | function | Expose the source leaf channel through the shared categorical adapter. |
| `fedference.gnn.hierarchy` | `hierarchy_world` | function | Map source levels/conditional edges to the existing native inference contract. |
| `fedference.gnn.hierarchy` | `infer_hierarchy` | function | Execute native message passing with the admitted source likelihood and gates. |
| `fedference.gnn.hierarchy` | `parameterize_hierarchy` | function | Bind all declared overrides into the admitted IR and its digest. |
| `fedference.gnn.loader` | `load_gnn` | function | Run the pinned real extractor against an immutable caller-owned snapshot. |
| `fedference.gnn.loader` | `load_sentinel` | function | Load the compiled, source-bound sentinel offline; never invoke upstream. |
| `fedference.gnn.loader` | `verify_sentinel_cache` | function | Build-time real-parser conformance gate; compare without overwriting. |
| `fedference.gnn.moving` | `MovingParameters` | class | Explicit topology parameters; numeric sensor profiles remain source-owned. |
| `fedference.gnn.moving` | `MovingWorld` | class |  |
| `fedference.gnn.moving` | `moving_world` | function | Consume distinct threat and position tensors without flattening them. |
| `fedference.gnn.moving` | `parameterize_moving` | function | Resize only the declared line template, retaining source sensor/prior values. |
| `fedference.gnn.native` | `NativeWorld` | class |  |
| `fedference.gnn.native` | `SentinelParameters` | class | Explicit overrides; None retains the numeric source value. |
| `fedference.gnn.native` | `native_posterior` | function | Execute the existing native inference operation on GNN-derived values. |
| `fedference.gnn.native` | `native_world` | function | Create writable native arrays from admitted immutable model data. |
| `fedference.gnn.native` | `parameterize_sentinel` | function | Adjust the declared sensor and sole preferred outcome, retaining topology. |
| `fedference.gnn.scientific_admission` | `ScientificProgram` | class | Admitted family plus immutable source-bound native settings. |
| `fedference.gnn.scientific_admission` | `load_scientific` | function | Admit the payload preserved by the actual pinned Markdown parser. |
| `fedference.gnn.site_checkpoint` | `checkpoint` | function | Serialize an explicit native checkpoint bound to the full GNN source. |
| `fedference.gnn.site_checkpoint` | `restore_checkpoint` | function | Reject stale model binding before returning a native server state. |
| `fedference.gnn.sites` | `SiteRun` | class | Real cavity/replacement states and bounded protocol parity. |
| `fedference.gnn.sites` | `run_sites` | function | Run signed diagonal prior × sites, proper cavity, and factor replacement. |
| `fedference.gnn.sites` | `site_configuration` | function | Admit native site parameters and all cavities without advancing a round. |
| `fedference.gnn.source` | `ParsedExtensions` | class | Immutable preserved payload and parser/source binding, not admission. |
| `fedference.gnn.source` | `parse_extensions` | function | Execute the pinned normal parser import from a verified-only snapshot. |
| `fedference.gnn.structured_admission` | `StructuredProgram` | class | Immutable admitted model and source-bound native mapping. |
| `fedference.gnn.structured_admission` | `load_structured` | function | Run the real pinned parser before strict project extension admission. |
| `fedference.gnn.structured_admission` | `require_structured_backend` | function | Refuse unsupported compositions before any backend output is created. |
| `fedference.gnn.structured_admission` | `structured_tasks` | function | Load the two explicit grid task definitions; no ambient task defaults. |
| `fedference.gnn.structured_cache` | `cached_structured` | function | Load a generated IR only when bound source/parser/full payload hashes agree. |
| `fedference.gnn.tracking` | `run_tracking` | function | Run the real native tracking consumer; seed is the explicit caller input. |
| `fedference.gnn.tracking` | `tracking_config` | function | Bind target/noise/cue inputs; refuse unsupported dynamical semantics. |
| `fedference.gnn.types` | `Categorical` | class |  |
| `fedference.gnn.types` | `CategoricalModel` | class |  |
| `fedference.gnn.types` | `HierarchicalModel` | class |  |
| `fedference.gnn.types` | `HybridGaussianModel` | class | Mean uses coordinate units; covariance entry (i,j) uses units[i]*units[j]. |
| `fedference.gnn.types` | `Layer` | class | Topologically ordered parent; conditioned prior replaces D when conditioned. |
| `fedference.gnn.types` | `Metadata` | class |  |
| `fedference.gnn.types` | `MovingObserverModel` | class |  |
| `fedference.gnn.types` | `Provenance` | class |  |
| `fedference.gnn.types` | `SiteFactorModel` | class | Signed Gaussian increments (Mildner et al., 2025), not PMFs/cavities. |
| `fedference.gnn.types` | `Tensor` | class |  |
| `fedference.hierarchy_tasks` | `HierarchyTask` | class | Grid task with an optional key-gated door. |
| `fedference.hierarchy_tasks` | `run_hierarchy_task_pilot` | function | Run both task units and all matched hierarchy controls. |
| `fedference.hierarchy_tasks` | `simulate_hierarchy_task` | function | Simulate one seeded episode under one declared hierarchy control. |
| `fedference.hybrid` | `HybridAggregationResult` | class | Consensus and reweighting diagnostics for a hybrid aggregation round. |
| `fedference.hybrid` | `HybridBelief` | class | A categorical mixture with a Gaussian conditional per component. |
| `fedference.hybrid` | `hybrid_aggregate` | function | Aggregate hybrid beliefs with exact zero-robustness recovery. |
| `fedference.hybrid` | `hybrid_log_linear_pool` | function | Combine hybrid beliefs by a categorical log pool and Gaussian precision pool. |
| `fedference.hybrid_tracking` | `HybridTrackingConfig` | class | Deterministic task and observation settings. |
| `fedference.hybrid_tracking` | `run_hybrid_tracking` | function | Run one seeded closed-loop hybrid tracking episode. |
| `fedference.hybrid_tracking` | `run_hybrid_tracking_comparison` | function | Run the matched hybrid-control family for one seeded tracking world. |
| `fedference.losses` | `beta_loss` | function | Density-power (beta) loss for a categorical likelihood. |
| `fedference.losses` | `loss_vector` | function | Return the per-state loss vector ``L(p(o\|s), o)`` over hidden states ``s``. |
| `fedference.losses` | `nll` | function | Standard negative log-likelihood loss ``-log p(o \| s)``. |
| `fedference.losses` | `rcce` | function | Robust categorical cross-entropy (generalized cross-entropy, GCE). |
| `fedference.pomdp` | `LayerSpec` | class | Specification for one level of an N-level hierarchical POMDP. |
| `fedference.pomdp` | `build_3level_world` | function | Construct a 3-level hierarchical POMDP (L3=meta-context → L2=context → L1=location). |
| `fedference.pomdp` | `build_hierarchical_world` | function | Construct a 2-level hierarchical POMDP (V2). |
| `fedference.pomdp` | `build_moving_world` | function | Construct a moving sentinel POMDP with disjoint fields-of-view (V4). |
| `fedference.pomdp` | `build_nlevel_world` | function | Construct a generic N-level hierarchical POMDP. |
| `fedference.pomdp` | `build_sentinel_world` | function | Construct the categorical sentinel POMDP specialization (Friston et al. 2024, Figs. 1/4). |
| `fedference.pomdp` | `efe_policy_select` | function | Select one information-seeking action per agent by expected free energy. |
| `fedference.pomdp` | `hierarchical_infer` | function | Alternating minimization for the 2-level hierarchical POMDP (V2). |
| `fedference.pomdp` | `nlevel_infer` | function | Alternating minimization for a generic N-level hierarchical POMDP. |
| `fedference.pomdp` | `normalise_columns` | function | Return a copy of ``matrix`` with every column renormalized to sum to 1. |
| `fedference.protocol_parity` | `ParityRow` | class | One source parameter, project value, and explicit disposition. |
| `fedference.protocol_parity` | `ProtocolParityMatrix` | class | Versioned comparison for one named source protocol. |
| `fedference.protocol_parity` | `fedgvi_bnn_parity_matrix` | function | Current parity disposition for the portable FedGVI BNN lane. |
| `fedference.protocol_parity` | `friston_protocol_parity_matrices` | function | Current explicit unknowns for Eq. 2 and source Figures 5, 7, and 9. |
| `fedference.protocol_parity` | `run_friston_protocol_audit` | function | Emit the paper-constrained reconstruction audit and its negative control. |
| `fedference.provenance` | `RuntimeProvenance` | class | Installed distribution, interpreter, and declared dependency versions. |
| `fedference.provenance` | `SourceProvenance` | class | Caller-selected Git source or installed-archive provenance. |
| `fedference.provenance` | `active_fedference_checkout_version` | function | Return the declared version for a positively identified source checkout. |
| `fedference.provenance` | `collect_source_provenance` | function | Collect explicit Git provenance, then archive provenance, else unavailable. |
| `fedference.provenance` | `runtime_provenance` | function | Collect installed runtime versions without retaining local source URLs. |
| `fedference.research_registry` | `get_dataset_spec` | function | Return one declared dataset or raise a stable lookup error. |
| `fedference.research_registry` | `get_experiment_spec` | function | Return one declared experiment or raise a stable lookup error. |
| `fedference.research_registry` | `registry_fingerprint` | function | Return the canonical SHA-256 of :func:`registry_manifest`. |
| `fedference.research_registry` | `registry_manifest` | function | Return the canonical machine-readable research registry. |
| `fedference.scoring` | `brier_score` | function | Return per-observation multiclass Brier scores (smaller is better). |
| `fedference.scoring` | `categorical_log_score` | function | Return per-observation categorical log scores in nats. |
| `fedference.scoring` | `deterministic_score_controls` | function | Return oracle, uniform, and confidently-wrong control beliefs. |
| `fedference.scoring` | `expected_calibration_error` | function | Return equal-width expected calibration error. |
| `fedference.scoring` | `reliability_curve` | function | Return equal-width confidence/reliability bins for multiclass beliefs. |
| `fedference.scoring` | `summarize_scores` | function | Return mean primary/secondary scores and their declared sample count. |
| `fedference.scoring` | `validate_score_summary` | function | Fail closed if a serialized score summary loses its core fields. |
| `fedference.server_theory` | `NormalizedWeightNoGoWitness` | class | Companion witness for a normalized-weight reparameterization. |
| `fedference.server_theory` | `ObjectiveOrientationWitness` | class | Forward-objective and reverse-heuristic weight blocks at one consensus. |
| `fedference.server_theory` | `RawLogPoolNoGoWitness` | class | Exact witness for the declared raw-log-pool ``q``-block no-go. |
| `fedference.server_theory` | `construct_normalized_weight_no_go_witness` | function | Construct the normalized-weight companion to the raw-block no-go. |
| `fedference.server_theory` | `construct_orientation_witness` | function | Construct the finite-simplex witness used by theory tests and reports. |
| `fedference.server_theory` | `construct_raw_log_pool_no_go_witness` | function | Construct the exact witness for the scoped separable-class no-go. |
| `fedference.server_theory` | `heuristic_weight_block` | function | Reverse-KL weight update used by ``robust_aggregate``. |
| `fedference.server_theory` | `objective_weight_block` | function | Exact ``a`` update for the declared forward-KL block objective. |
| `fedference.single_machine` | `run_calibration_pilot` | function | Run leakage-free calibration and a disjoint locked evaluation. |
| `fedference.single_machine` | `run_fedgvi_bnn_pilot` | function | Run a portable CPU/MPS FedGVI-vs-PVI proper-score pilot. |
| `fedference.statistics` | `bh_fdr` | function | Benjamini-Hochberg (1995) step-up FDR control over a family of p-values. |
| `fedference.statistics` | `bootstrap_ci` | function | Percentile bootstrap confidence interval for the mean of ``samples``. |
| `fedference.statistics` | `d_equivalent_from_rank_biserial` | function | Return the monotone ``d``-equivalent display transform of rank-biserial ``r``. |
| `fedference.statistics` | `interpret_effect_size` | function | Label a secondary ``d``-equivalent display value by magnitude. |
| `fedference.statistics` | `minimum_detectable_effect` | function | Approximate a two-sided normal-mean minimum detectable effect. |
| `fedference.statistics` | `multiseed_summary` | function | Summary statistics for a vector of per-seed scalar values. |
| `fedference.statistics` | `paired_test` | function | Wilcoxon signed-rank test on the matched pairs ``(a_i, b_i)``. |
| `fedference.statistics` | `per_group_test` | function | Run :func:`paired_test` independently on each ``(a, b)`` group. |
| `fedference.statistics` | `power_analysis` | function | Statistical power of the paired Wilcoxon signed-rank test. |
| `fedference.statistics` | `rank_stability` | function | Mean Spearman rank correlation of agent rankings across folds. |
| `fedference.statistics` | `sample_size_for_power` | function | Smallest ``n`` whose paired-Wilcoxon power reaches ``target_power``. |
| `fedference.statistics` | `summary_statistics` | function | Summarize independent simulation replicates with MCSE and MDE. |
| `fedference.torch_bnn` | `TorchDeviceReceipt` | class | Resolved device and any explicit portability fallback. |
| `fedference.torch_bnn` | `bnn_protocol_profile` | function | Return a defensive copy of one declared BNN execution profile. |
| `fedference.torch_bnn` | `configure_torch_determinism` | function | Seed Torch and request deterministic algorithms where implemented. |
| `fedference.torch_bnn` | `resolve_torch_device` | function | Resolve ``cpu``, ``mps``, or ``auto`` without a silent fallback. |
| `fedference.trials` | `FlatVsNlevelMetrics` | class | Per-trial flat vs hierarchical location accuracy and free energy. |
| `fedference.trials` | `compare_flat_vs_nlevel` | function | Compare flat log-linear pooling against an N-level infer + pool path. |
| `figures.aggregation_descent` | `generate_aggregation_descent` | function | Render the variational free energy ``F`` against descent iteration. |
| `figures.application_integrity_flow` | `generate_application_integrity_flow` | function | Render the source-owned labeled-application and receipt boundary map. |
| `figures.belief_heatmap` | `generate_belief_heatmap` | function | Render a colony's per-agent beliefs plus consensus as a heatmap. |
| `figures.belief_quality` | `generate_belief_quality` | function | Render control log scores and reliability curves from the score report. |
| `figures.bnn_robustness` | `generate_bnn_robustness` | function | Render held-out accuracy curves vs contamination for client configurations. |
| `figures.bounded_influence` | `generate_bounded_influence` | function | Render outlier influence vs divergence: variational curve vs naive line. |
| `figures.complexity_scaling` | `generate_complexity_scaling` | function | Generate the four-panel complexity/scaling diagnostic figure. |
| `figures.conditional_world` | `generate_conditional_world` | function | Render per-cell seed contrasts and finite-grid attack summaries. |
| `figures.contamination_gallery` | `generate_contamination_gallery` | function | Render naive vs pooled display robust accuracy per contamination mechanism. |
| `figures.cross_study_summary` | `generate_cross_study_summary` | function | Render native-unit facets for the nine-study summary. |
| `figures.descent_comparison` | `generate_descent_comparison` | function | Render the single-start vs multi-start free-energy descent on one axis. |
| `figures.disjoint_fov_world` | `generate_disjoint_fov_figure` | function | Generate the disjoint-FOV two-panel figure for the V4 manuscript. |
| `figures.efe_decomposition` | `generate_efe_decomposition` | function | Render the EFE identity as an additive stack and signed waterfall. |
| `figures.emergence_bmr` | `generate_emergence_bmr` | function | Render the redundant-vs-supported model-reduction free-energy contrast. |
| `figures.evidence_replication_map` | `generate_evidence_replication_map` | function | Render an aligned evidence ledger plus nesting and no-transfer strips. |
| `figures.free_energy_comparison` | `generate_free_energy_comparison` | function | Render paired free energies and their signed seed-level differences. |
| `figures.frontmatter_execution` | `build_figure` | function | Branch admitted model data into native and conditional upstream routes. |
| `figures.frontmatter_execution` | `generate_frontmatter_execution` | function | Generate the execution/evidence pair and complete reading panels. |
| `figures.frontmatter_model` | `build_figure` | function | Draw a model graph above an explicit perception/action/sharing cycle. |
| `figures.frontmatter_model` | `generate_frontmatter_model` | function | Generate the conceptual pair plus source-owned reading panels. |
| `figures.frontmatter_robustness` | `build_figure` | function | Place the conditional client owner above two distinct server branches. |
| `figures.frontmatter_robustness` | `generate_frontmatter_robustness` | function | Generate the three-axis conceptual pair and complete reading panels. |
| `figures.generative_model_schema` | `generate_generative_model_schema` | function | Generate the formal categorical generative-model schematic. |
| `figures.graphical_abstract` | `generate_graphical_abstract` | function | Generate the refreshed graphical abstract and manuscript cover. |
| `figures.graphical_abstract` | `main` | function | Generate the graphical abstract and print its output paths. |
| `figures.heuristic_breakdown` | `generate_heuristic_breakdown` | function | Render the influence + breakdown characterization of ``robust_aggregate``. |
| `figures.hierarchical_bmr` | `generate_hierarchical_bmr` | function | Render the per-level Bayesian-surprise comparison for two worlds. |
| `figures.hierarchical_pomdp` | `generate_hierarchical_pomdp` | function | 2x3 six-panel figure for the V2 hierarchical POMDP study (2-level + 3-level). |
| `figures.language_kl_decay` | `generate_language_kl_decay` | function | Render the language-acquisition KL learning curve. |
| `figures.message_passing` | `generate_message_passing` | function | Generate the vertically ordered, claim-bounded message-path figure. |
| `figures.moving_world` | `generate_moving_world` | function | Three-panel bar chart for the moving sentinel world. |
| `figures.parameter_recovery` | `generate_parameter_recovery` | function | Generate a two-panel parameter-recovery figure for sensor acuity. |
| `figures.pomdp_loop` | `generate_pomdp_loop` | function | Generate the sentinel-world and active-inference loop schematic. |
| `figures.robust_influence_weights` | `generate_robust_influence_weights` | function | Render per-agent robust influence weights with saboteurs highlighted. |
| `figures.robustness_onset` | `generate_robustness_onset` | function | Render naive vs robust accuracy-vs-rate panels with onset markers. |
| `figures.robustness_review_grid` | `generate_robustness_review_grid` | function | Render conditional cells and every predeclared directional method curve. |
| `figures.robustness_sweep` | `generate_robustness_sweep` | function | Render consensus-accuracy curves over the contamination-rate sweep. |
| `figures.sensitivity_heatmap` | `generate_sensitivity_heatmap` | function | Render two signed accuracy-contrast heatmaps over acuity and colony size. |
| `figures.source_render_provenance` | `generate_source_render_provenance` | function | Render the source-owned publication pipeline without reading its manifest. |
| `figures.system_overview` | `SystemOverviewData` | class | Numerical arrays drawn by the system-overview and cover figures. |
| `figures.system_overview` | `SystemOverviewMetadata` | class | Scalar provenance exported to manuscript tokens and the cover. |
| `figures.system_overview` | `adversarial_belief` | function | Peaked categorical at wrong state. |
| `figures.system_overview` | `build_data` | function | Return the derived schematic colony (posteriors, consensuses, weights). |
| `figures.system_overview` | `generate_system_overview` | function | Generate the three-panel system-overview figure (beliefs, weights, recovery). |
| `figures.system_overview` | `honest_belief` | function | Peaked categorical near true_state with mild uncertainty. |
| `figures.system_overview` | `naive_pool` | function | Log-linear pool: softmax of weighted sum of log-posteriors. |
| `figures.system_overview` | `robust_pool` | function | Return the heuristic robust consensus and normalized influence weights. |
| `invariants` | `InvariantResult` | class | Witness record for one numerical invariant. |
| `invariants` | `all_invariants` | function | Every fedference invariant the analysis report should display. |
| `invariants` | `check_efe_identity` | function | EFE decomposition identity: ``(risk+ambiguity)+(pragmatic+epistemic)==0``. |
| `invariants` | `check_kl_monotonicity` | function | KL(true A \|\| learned A) declines monotonically as Dirichlet counts accrue. |
| `invariants` | `check_pmf_normalization` | function | Every fused consensus is a valid categorical pmf (non-negative, sums to 1). |
| `invariants` | `check_robust_recovers_naive` | function | ``robust_aggregate(robustness=0)`` is bit-identical to ``log_linear_pool``. |
| `invariants` | `write_invariants_report` | function | Run :func:`all_invariants` and serialise the witnesses to JSON. |
| `manuscript_vars.generate` | `generate_variables` | function | Resolve every manuscript token placeholder to a string value. |
| `manuscript_vars.render` | `render_manuscript_tree` | function | Hydrate manuscript tokens into a guarded ``output/manuscript`` tree. |
| `manuscript_vars.render` | `save_variables` | function | Atomically persist *variables* as JSON for rendering and debugging. |
| `project_paths` | `project_output_dirs` | function | Return common output directories for Active Fedference. |
| `project_paths` | `resolve_env_project_root` | function | Return the effective project root, honoring ``ACTIVE_FEDFERENCE_PROJECT_ROOT``. |
| `project_paths` | `resolve_project_root` | function | Resolve the project root directory from a loaded package or default to parent. |
| `project_paths` | `resolve_script_project_root` | function | Resolve a script's effective checkout root. |
| `publication.clean_checkout` | `CleanCheckoutReport` | class | Results of the clean-checkout tracking and import probe. |
| `publication.clean_checkout` | `historical_release_pdf_findings` | function | Validate the checked-in ledger and bytes of every immutable release PDF. |
| `publication.clean_checkout` | `inspect_clean_checkout` | function | Inspect Git cleanliness, required tracking, and package imports. |
| `publication.clean_checkout` | `release_asset_manifest_findings` | function | Check that the release-asset manifest names exactly the sealed PDF digests. |
| `publication.identifiers` | `doi_url` | function | Return the canonical resolver URL for a DOI value. |
| `publication.identifiers` | `manuscript_pdf_filename` | function | Return the canonical informative top-level manuscript PDF filename. |
| `publication.identifiers` | `normalize_doi` | function | Return a bare DOI or ``None`` for an explicit unreleased placeholder. |
| `publication.identifiers` | `publication_identity_sentence` | function | Return lifecycle-aware manuscript prose for an assigned or future DOI. |
| `publication.metadata` | `PublicationLifecycle` | class | Validated identity shared by packaging and publication surfaces. |
| `publication.metadata` | `build_metadata` | function | Return ``{relative_path: exact_file_content}`` for every surface. |
| `publication.metadata` | `check_metadata` | function | Read-only drift check: return the surfaces whose on-disk content differs. |
| `publication.metadata` | `package_version` | function | Software version from pyproject.toml (the packaging source of truth). |
| `publication.metadata` | `validate_publication_identity` | function | Validate and return the release date and DOI for one lifecycle state. |
| `publication.metadata` | `validate_publication_lifecycle` | function | Validate one complete development or final publication identity. |
| `publication.metadata` | `write_metadata` | function | Write every generated surface; return the paths written (explicit only). |
| `publication.pipeline_freshness` | `PipelineStageSpec` | class | Declared content boundary for one pipeline stage. |
| `publication.pipeline_freshness` | `capture_analysis_input_snapshot` | function | Capture the exact analysis-input boundary immediately before a run. |
| `publication.pipeline_freshness` | `pipeline_stage_record` | function | Return a recorded stage mapping or fail closed when it is absent. |
| `publication.pipeline_freshness` | `record_pipeline_stage` | function | Record a generic stage receipt for internal fixtures or external rendering. |
| `publication.pipeline_freshness` | `record_publication_analysis_stage` | function | Record the analysis stage only after a publication-profile producer run. |
| `publication.pipeline_freshness` | `require_fresh_pipeline_stages` | function | Raise when any requested content-bound pipeline stage is stale. |
| `publication.pipeline_freshness` | `require_fresh_publication_analysis` | function | Require a fresh analysis receipt bound to a publication-profile run. |
| `publication.pipeline_freshness` | `validate_pipeline_freshness` | function | Return fail-closed freshness findings for the requested stage closure. |
| `publication.pipeline_freshness` | `validate_publication_pipeline_freshness` | function | Validate stage hashes plus the publication-profile analysis boundary. |
| `publication.release_assets` | `GitHubReleaseAsset` | class | The integrity fields exposed by one GitHub release-asset API record. |
| `publication.release_assets` | `GitHubReleaseVerification` | class | Verified downloaded bytes for one exact GitHub release asset set. |
| `publication.release_assets` | `ReleaseAssetError` | class | Raised when release staging or downloaded verification fails closed. |
| `publication.release_assets` | `ReleaseAssetInput` | class | One explicitly named, project-root-relative release input. |
| `publication.release_assets` | `ReleaseAssetRecord` | class | Byte identity of one staged or downloaded release asset. |
| `publication.release_assets` | `StagedReleaseAssets` | class | Canonical external asset set written to one new directory. |
| `publication.release_assets` | `expected_release_asset_names` | function | Return the exact four filenames accepted by the staging boundary. |
| `publication.release_assets` | `load_github_release_assets` | function | Load release assets from a saved GitHub API response without network I/O. |
| `publication.release_assets` | `stage_release_assets` | function | Stage the exact external release set into a new destination. |
| `publication.release_assets` | `verify_github_release_downloads` | function | Verify GitHub API digests and downloaded bytes against the staged set. |
| `publication.release_manifest` | `build_release` | function | Write ``output/release/`` and return the manifest mapping. |
| `publication.release_manifest` | `compute_fingerprint` | function | SHA-256 over the sorted ``(path, content-sha256)`` set of the inputs. |
| `publication.release_manifest` | `timestamp_from_source_date_epoch` | function | Convert ``SOURCE_DATE_EPOCH`` seconds to the canonical UTC timestamp. |
| `publication.release_manifest` | `validate_utc_timestamp` | function | Validate an optional canonical UTC timestamp. |
| `publication.release_manifest` | `verify_release` | function | Verify the exact artifact set and every digest in ``manifest.json``. |
| `publication.surface_validation` | `SurfaceValidation` | class | Aggregate result for generated reviewer-facing surfaces. |
| `publication.surface_validation` | `validate_rendered_surfaces` | function | Validate manuscript, slides, optional local logs, and the HTML package. |
| `publication.template_renderer` | `TemplateRendererIdentity` | class | Canonical, path-free identity for one clean Template checkout. |
| `publication.template_renderer` | `inspect_template_renderer_checkout` | function | Inspect an explicit Template checkout and return a path-free identity. |
| `publication.template_renderer` | `load_template_renderer_lock` | function | Load and strictly validate ``rendering.template_renderer``. |
| `publication.template_renderer` | `renderer_receipt_findings` | function | Return stable findings for a persisted renderer identity payload. |
| `publication.template_renderer` | `require_locked_template_renderer` | function | Require the runtime checkout to equal the source-owned renderer lock. |
| `publication.validation_receipt` | `ValidationReceiptError` | class | Raised when a validation receipt is absent, malformed, or stale. |
| `publication.validation_receipt` | `capture_validation_snapshot` | function | Capture a coherent source and analysis boundary immediately around a test run. |
| `publication.validation_receipt` | `require_fresh_validation_receipt` | function | Return the receipt only when its test, source, and analysis evidence is fresh. |
| `publication.validation_receipt` | `validation_environment` | function | Return the execution-environment fields surfaced in the manuscript. |
| `publication.validation_receipt` | `validation_input_hashes` | function | Hash every declared test/producer/dependency-lock input, fail closed. |
| `publication.validation_receipt` | `validation_receipt_findings` | function | Return fail-closed findings for the standalone validation receipt. |
| `publication.validation_receipt` | `validation_receipt_tokens` | function | Load final manuscript provenance tokens from a fresh successful receipt. |
| `publication.validation_receipt` | `write_validation_receipt` | function | Atomically write a receipt for a successful, fresh full validation gate. |
| `publication.web.assets` | `mirror_web_figures` | function | Mirror every generated figure into the web package, removing stale files. |
| `publication.web.assets` | `sanitize_machine_paths` | function | Replace local home, temporary, and volume prefixes in text artifacts. |
| `publication.web.models` | `WebPackageValidation` | class | Asset, reference, markup, and accessibility result for generated HTML. |
| `publication.web.normalization` | `normalize_web_xrefs` | function | Atomically replace visible references with self-contained HTML links. |
| `publication.web_package` | `validate_web_package` | function | Check generated HTML assets, links, markup, and accessibility structure. |
| `publication.zenodo` | `ZenodoClient` | class | Small standard-library Zenodo REST client for release boundaries. |
| `publication.zenodo_auth` | `token_from_env_file` | function | Read the first configured Zenodo token from a dotenv-style file. |
| `publication.zenodo_auth` | `token_from_environment` | function | Read the first configured Zenodo token from process environment. |
| `publication.zenodo_errors` | `ZenodoError` | class | Raised when Zenodo rejects or cannot complete a request. |
| `publication.zenodo_models` | `ZenodoDeposition` | class | Stable subset of a Zenodo deposition response. |
| `publication.zenodo_models` | `ZenodoFile` | class | The server-side identity and checksum of one deposition file. |
| `publication.zenodo_models` | `ZenodoMetadataSnapshot` | class | Immutable, canonical copy of one deposition's server metadata. |
| `publication.zenodo_transport` | `ZenodoTransport` | class | HTTP/auth safety shared by the explicit deposition phases. |
