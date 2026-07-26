import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from logic.receipt_parsing.accuracy import evaluate_accuracy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runs-dir', default='scripts/fixtures/llm_pipeline_runs')
    parser.add_argument('--ground-truth-dir', default='scripts/fixtures/ground_truth')
    args = parser.parse_args()

    if not os.path.isdir(args.ground_truth_dir):
        print(f'No ground truth directory found at {args.ground_truth_dir} yet. Nothing to score.')
        return

    summary = {}
    for filename in sorted(os.listdir(args.runs_dir)):
        if not filename.endswith('.json') or filename == 'scores_summary.json':
            continue

        stem = os.path.splitext(filename)[0]
        ground_truth_path = os.path.join(args.ground_truth_dir, f'{stem}.json')
        if not os.path.exists(ground_truth_path):
            print(f'{filename}: no ground truth yet, skipping')
            continue

        with open(os.path.join(args.runs_dir, filename)) as f:
            run = json.load(f)
        with open(ground_truth_path) as f:
            ground_truth = json.load(f)

        if 'error' in run.get('run_metadata', {}):
            print(f'{filename}: run failed ({run["run_metadata"]["error"]}), skipping')
            continue

        accuracy = evaluate_accuracy(ground_truth, run['receipt_data'])

        print(f'{filename}: accuracy={accuracy}%')
        summary[stem] = {'accuracy': accuracy}

    if summary:
        average = sum(s['accuracy'] for s in summary.values()) / len(summary)
        print()
        print(f'{len(summary)} photos scored')
        print(f'avg accuracy: {average:.1f}%')

        with open(os.path.join(args.runs_dir, 'scores_summary.json'), 'w') as f:
            json.dump(summary, f, indent=2)


if __name__ == '__main__':
    main()
