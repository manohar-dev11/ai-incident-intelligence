
# AI Classification Benchmark

## Overview

This benchmark compares three incident classification approaches:

- **Rule-Based:** Regular expression classification.
- **AI-Only:** Qwen2.5 1.5B via Ollama, without fallback.
- **Hybrid:** AI-powered root cause analysis with rule-based safeguards.

## Environment

- AI runtime: Ollama
- Model: Qwen2.5 1.5B
- Dataset: 12 synthetic challenge incidents
- Categories: Database, Memory, Network, Authentication, Application, Unknown

## Results

| Method | Correct | Accuracy | Average Time |
|---|---:|---:|---:|
| Rule-Based | 2/12 | 16.67% | <0.01s |
| AI-Only | 11/12 | 91.67% | 0.43s |
| Hybrid | 8/12 | 66.67% | 0.81s |

All three methods completed without inference errors in this run. The hybrid method reported zero fallbacks.

## Hybrid Classification Bug

The original hybrid logic rejected AI predictions whenever they disagreed with the rule-based category, even when the rule engine returned `Unknown`.

This caused useful AI predictions to be replaced with `Unknown`.

The conflict condition was updated so that `Unknown` does not override a valid AI category.

### Hybrid Accuracy Before and After

| Version | Correct | Accuracy |
|---|---:|---:|
| Before fix | 2/12 | 16.67% |
| After fix | 8/12 | 66.67% |

## Findings

1. AI-only classification correctly identified 11 of 12 challenge incidents.
2. Rule-based classification struggled with unfamiliar technical terminology.
3. The hybrid system improved after correcting the category-conflict logic.
4. AI-only and hybrid use different prompts and output formats, so their results are not directly equivalent.
5. Hybrid analysis generates probable causes and recommendations, not just categories.

## Limitations

- Only 12 synthetic challenge incidents were evaluated.
- The datasets are too small to establish production accuracy.
- AI predictions may vary between runs.
- The model was not trained or fine-tuned for this project.
- Timing results depend on the local hardware and model state.
- The hybrid and AI-only methods use different prompts and inference workloads.
- The benchmark does not measure root cause correctness or recommendation quality.
- The challenge dataset was inspected during development, so future evaluation requires fresh unseen examples.

## Run the Benchmark

From the `backend` directory:

```powershell
python -m app.evaluation.benchmark --dataset challenge
```

## Run Automated Tests

```powershell
python -m unittest discover -s app/tests -p "test_*.py" -v
```

Latest result: **9 tests passed**.

## Future Improvements

- Evaluate on a larger, independent dataset.
- Compare classifiers using equivalent classification prompts.
- Record per-category precision and recall.
- Measure inference latency across repeated runs.
- Evaluate root cause and recommendation quality.
- Add automated regression benchmarks.
