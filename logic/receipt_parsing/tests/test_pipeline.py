import asyncio
import json
import sys

import cv2
import numpy as np
import pytest

from logic.agent_runner.adapter import ClaudeAgentAdapter
from logic.agent_runner.runner import AsyncAgentRunner
from logic.agent_runner.types import AgentRequest
from logic.receipt_parsing.context import ShopHint
from logic.receipt_parsing.pipeline import (
    analyze_receipt,
    analyze_receipt_batch,
    analyze_receipt_sync,
)


class ScriptedReceiptAdapter(ClaudeAgentAdapter):
    def __init__(self, payload: dict):
        super().__init__(binary=sys.executable)
        self._payload = payload

    def validate_env(self) -> None:
        return None

    def build_command(self, request: AgentRequest) -> list[str]:
        script = f"import json; print(json.dumps({{'structured_output': {self._payload!r}}}))"
        return [sys.executable, "-c", script]


def _write_test_receipt(path):
    img = np.full((60, 60, 3), 255, dtype=np.uint8)
    img[20:30, 20:30] = 0
    cv2.imwrite(str(path), img)


def test_analyze_receipt_runs_runner_and_validates_pydantic_schema(tmp_path):
    img_path = tmp_path / "receipt.png"
    _write_test_receipt(img_path)

    payload = {
        "store_name": "Aldi",
        "store_address": "100 Main St",
        "receipt_datetime": "2025-02-01 12:30",
        "items": [
            {
                "item": "Whole Milk",
                "quantity": 1.0,
                "unit": "ea",
                "unit_price": 3.49,
                "price": 3.49,
            }
        ],
        "errors": "",
    }
    runner = AsyncAgentRunner(adapter=ScriptedReceiptAdapter(payload), max_concurrency=2)

    result = asyncio.run(
        analyze_receipt(
            img_path,
            runner=runner,
            known_shops=[ShopHint(name="Aldi", address="100 Main St")],
            enhance=True,
            enhanced_output_path=tmp_path / "enhanced.png",
        )
    )

    assert result.receipt_data.store_name == "Aldi"
    assert len(result.receipt_data.items) == 1
    assert result.receipt_data.items[0].item == "Whole Milk"
    assert result.enhanced_image_path == tmp_path / "enhanced.png"
    assert result.enhanced_image_path.exists()


def test_analyze_receipt_sync_returns_validated_result(tmp_path):
    img_path = tmp_path / "receipt.png"
    _write_test_receipt(img_path)
    payload = {"store_name": "Target", "items": [], "errors": ""}
    runner = AsyncAgentRunner(adapter=ScriptedReceiptAdapter(payload), max_concurrency=1)

    result = analyze_receipt_sync(img_path, runner=runner)

    assert result.receipt_data.store_name == "Target"


def test_analyze_receipt_batch_processes_multiple_images(tmp_path):
    img1 = tmp_path / "r1.png"
    img2 = tmp_path / "r2.png"
    _write_test_receipt(img1)
    _write_test_receipt(img2)

    payload = {"store_name": "Costco", "items": [], "errors": ""}
    runner = AsyncAgentRunner(adapter=ScriptedReceiptAdapter(payload), max_concurrency=2)

    results = asyncio.run(analyze_receipt_batch([img1, img2], runner=runner))

    assert len(results) == 2
    assert all(r.receipt_data.store_name == "Costco" for r in results)


def test_analyze_receipt_raises_when_image_does_not_exist(tmp_path):
    runner = AsyncAgentRunner(adapter=ScriptedReceiptAdapter({}), max_concurrency=1)
    with pytest.raises(FileNotFoundError):
        asyncio.run(analyze_receipt(tmp_path / "missing.png", runner=runner))
