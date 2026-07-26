import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('engine', choices=['easyocr'], nargs='?', default='easyocr')
    parser.add_argument('input_dir', nargs='?', default='scripts/fixtures/receipt_photos')
    args = parser.parse_args()

    os.environ['OCR_ENGINE'] = args.engine
    from logic.ocr.factory import get_ocr_engine

    price_pattern = re.compile(r'\d+\.\d{2}')
    engine = get_ocr_engine()

    results = []
    for filename in sorted(os.listdir(args.input_dir)):
        image_path = os.path.join(args.input_dir, filename)
        t0 = time.time()
        try:
            text = engine.extract_text(image_path)
        except Exception as e:
            print(f'{filename}: ERROR {e}')
            results.append((filename, -1, 0))
            continue
        elapsed = time.time() - t0
        price_count = len(price_pattern.findall(text))
        line_count = len([l for l in text.split('\n') if l.strip()])
        print(f'{filename}: {price_count} price-like tokens, {line_count} lines, {elapsed:.1f}s')
        results.append((filename, price_count, line_count))

    print()
    price_counts = [r[1] for r in results if r[1] >= 0]
    print(f'engine: {args.engine}')
    print(f'{len(results)} photos processed')
    print(f'price-like tokens: min={min(price_counts)} max={max(price_counts)} avg={sum(price_counts)/len(price_counts):.1f}')
    zero_or_low = [r[0] for r in results if 0 <= r[1] <= 3]
    print(f'{len(zero_or_low)} photos with <=3 price-like tokens (likely poor OCR):')
    for name in zero_or_low:
        print(f'  {name}')


if __name__ == '__main__':
    main()
