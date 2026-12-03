
import argparse
import time

from app.evaluation.evaluate import load_dataset
from app.services.root_cause_analyzer import analyze_root_cause
from app.services.ai_classifier import classify_with_ai
from app.services.ai_root_cause import analyze_with_ai


def run_classifier(method, title, description):
    if method == "Rule-Based":
        result = analyze_root_cause(title, description)
        return result["category"], False

    if method == "AI-Only":
        category = classify_with_ai(title, description)
        return category, False

    if method == "Hybrid":
        result = analyze_with_ai(title, description)
        used_fallback = (
            result.get("confidence") != "ai_generated_unverified"
        )
        return result["category"], used_fallback

    raise ValueError(f"Unknown method: {method}")


def benchmark(dataset_name):
    cases = load_dataset(dataset_name)

    methods = ["Rule-Based", "AI-Only", "Hybrid"]
    summary = {}

    print(f"\nBenchmark dataset: {dataset_name}")
    print(f"Total incidents: {len(cases)}")

    for method in methods:
        correct = 0
        failures = 0
        fallbacks = 0
        total_seconds = 0.0

        print(f"\n{'=' * 55}")
        print(f"Method: {method}")
        print("=" * 55)

        for case in cases:
            case_id = case["id"]
            expected = case["expected_category"]

            start = time.perf_counter()

            try:
                predicted, used_fallback = run_classifier(
                    method,
                    case["title"],
                    case["description"],
                )

                duration = time.perf_counter() - start
                total_seconds += duration

                if predicted == expected:
                    correct += 1

                if used_fallback:
                    fallbacks += 1

                status = "PASS" if predicted == expected else "FAIL"

                print(
                    f"{case_id}: {status} | "
                    f"Expected: {expected} | "
                    f"Predicted: {predicted} | "
                    f"Time: {duration:.2f}s"
                )

            except Exception as exc:
                duration = time.perf_counter() - start
                total_seconds += duration
                failures += 1

                print(f"{case_id}: ERROR | {exc}")

        total = len(cases)

        accuracy = (correct / total * 100) if total else 0.0
        average_seconds = (
            total_seconds / total if total else 0.0
        )

        summary[method] = {
            "correct": correct,
            "total": total,
            "accuracy": accuracy,
            "failures": failures,
            "fallbacks": fallbacks,
            "average_seconds": average_seconds,
        }

    print("\n" + "=" * 65)
    print("BENCHMARK SUMMARY")
    print("=" * 65)

    for method, result in summary.items():
        print(
            f"{method:12} | "
            f"Accuracy: {result['accuracy']:6.2f}% | "
            f"Correct: {result['correct']}/{result['total']} | "
            f"Errors: {result['failures']} | "
            f"Fallbacks: {result['fallbacks']} | "
            f"Avg: {result['average_seconds']:.2f}s"
        )

    print(
        "\nNote: Accuracy uses all dataset cases as the "
        "denominator, including inference failures."
    )
    print(
        "Hybrid fallback counts indicate when the existing "
        "service returned a non-AI result."
    )

    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Benchmark incident classification methods"
    )

    parser.add_argument(
        "--dataset",
        choices=["development", "challenge"],
        default="challenge",
    )

    args = parser.parse_args()
    benchmark(args.dataset)
