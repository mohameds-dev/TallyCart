import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dotenv import load_dotenv

load_dotenv()

from logic.llm.factory import get_llm_client
from logic.ocr.factory import get_ocr_engine
from logic.receipt_parsing.pipeline import process_receipt


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input-dir', default='scripts/fixtures/receipt_photos')
    parser.add_argument('--output-dir', default='scripts/fixtures/llm_pipeline_runs')
    parser.add_argument('--limit', type=int, default=None)
    parser.add_argument('--skip-existing', action='store_true')
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    ocr_engine = get_ocr_engine()
    llm_client = get_llm_client()
    llm_provider = os.getenv('LLM_PROVIDER', 'gemini')
    llm_model = getattr(llm_client, '_model', None)

    filenames = sorted(os.listdir(args.input_dir))
    if args.limit:
        filenames = filenames[:args.limit]

    for index, filename in enumerate(filenames, start=1):
        image_path = os.path.join(args.input_dir, filename)
        stem = os.path.splitext(filename)[0]
        output_path = os.path.join(args.output_dir, f'{stem}.json')

        if args.skip_existing and os.path.exists(output_path):
            with open(output_path) as f:
                existing = json.load(f)
            if 'error' not in existing.get('run_metadata', {}):
                print(f'[{index}/{len(filenames)}] {filename}: already done, skipping')
                continue

        print(f'[{index}/{len(filenames)}] {filename}')

        t0 = time.time()
        try:
            result = process_receipt(image_path, ocr_engine, llm_client)
        except Exception as e:
            print(f'  ERROR: {e}')
            output = {
                'run_metadata': {
                    'generated_at': datetime.now(timezone.utc).isoformat(),
                    'image_file': filename,
                    'ocr_engine': type(ocr_engine).__name__,
                    'llm_provider': llm_provider,
                    'llm_model': llm_model,
                    'error': str(e),
                },
            }
            with open(output_path, 'w') as f:
                json.dump(output, f, indent=2)
            continue
        elapsed = time.time() - t0

        output = {
            'run_metadata': {
                'generated_at': datetime.now(timezone.utc).isoformat(),
                'image_file': filename,
                'ocr_engine': type(ocr_engine).__name__,
                'llm_provider': llm_provider,
                'llm_model': llm_model,
                'elapsed_seconds': round(elapsed, 1),
            },
            'ocr_text': result.ocr_text,
            'receipt_data': result.receipt_data,
            'ground_truth': None,
            'accuracy': None,
        }

        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
        print(f'  done in {elapsed:.1f}s')


if __name__ == '__main__':
    main()
