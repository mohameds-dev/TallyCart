import argparse
import asyncio
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dotenv import load_dotenv

load_dotenv()

from logic.agent_runner.factory import get_agent_runner
from logic.receipt_parsing.pipeline import analyze_receipt


async def _run_batch(args) -> None:
    input_dir = Path(args.input_dir)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    runner = get_agent_runner(provider=args.provider, max_concurrency=args.concurrency)
    image_paths = sorted(p for p in input_dir.iterdir() if p.is_file())
    if args.limit:
        image_paths = image_paths[: args.limit]

    async def process_one(image_path: Path) -> None:
        out_path = output_dir / f"{image_path.stem}.json"
        if args.skip_existing and out_path.exists():
            print(f"{image_path.name}: skipping existing")
            return

        t0 = time.monotonic()
        try:
            result = await analyze_receipt(image_path, runner=runner, enhance=args.enhance)
            payload = {
                "run_metadata": {
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "image_file": image_path.name,
                    "provider": args.provider or os.getenv("AGENT_PROVIDER", "claude"),
                    "elapsed_seconds": round(time.monotonic() - t0, 2),
                },
                "receipt_data": result.receipt_data.model_dump(),
            }
        except Exception as exc:
            payload = {
                "run_metadata": {
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                    "image_file": image_path.name,
                    "error": str(exc),
                },
            }
        out_path.write_text(json.dumps(payload, indent=2))
        print(f"{image_path.name}: wrote {out_path}")

    await asyncio.gather(*(process_one(path) for path in image_paths))


def main() -> None:
    parser = argparse.ArgumentParser(description="Batch-analyze receipt photos via CLI agent runner")
    parser.add_argument("--input-dir", default="scripts/fixtures/receipt_photos")
    parser.add_argument("--output-dir", default="scripts/fixtures/agent_pipeline_runs")
    parser.add_argument("--provider", choices=["claude", "agy"], default=None)
    parser.add_argument("--concurrency", type=int, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--enhance", action="store_true")
    parser.add_argument("--skip-existing", action="store_true")
    args = parser.parse_args()
    asyncio.run(_run_batch(args))


if __name__ == "__main__":
    main()
