import asyncio
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from logic.agent_runner.factory import get_agent_runner
from logic.agent_runner.runner import AsyncAgentRunner
from logic.agent_runner.types import AgentRequest, AgentRunnerError
from logic.image_tools.preprocessing import enhance_receipt_file
from logic.receipt_parsing.context import (
    ReceiptContext,
    ShopHint,
    build_receipt_prompt,
    inspect_image_metadata,
)
from logic.receipt_parsing.json_extraction import parse_json_dict_from_text
from logic.receipt_parsing.schema import ReceiptDataSchema


@dataclass(frozen=True)
class ReceiptAnalysisResult:
    """Validated receipt extraction output plus optional enhanced image artifact path."""

    receipt_data: ReceiptDataSchema
    raw_output: str
    enhanced_image_path: Path | None = None


def _prepare_request(
    image_path: str | Path,
    known_shops: Sequence[ShopHint] = (),
    enhance: bool = False,
    enhanced_output_path: str | Path | None = None,
    timeout_seconds: float = 120.0,
) -> tuple[AgentRequest, Path | None]:
    metadata = inspect_image_metadata(image_path)
    enhanced_path = (
        enhance_receipt_file(metadata.path, enhanced_output_path)
        if enhance
        else None
    )
    context = ReceiptContext(
        image=metadata,
        enhanced_image_path=enhanced_path,
        known_shops=list(known_shops),
    )
    request = AgentRequest(
        prompt=build_receipt_prompt(context),
        json_schema=ReceiptDataSchema.model_json_schema(),
        timeout_seconds=timeout_seconds,
    )
    return request, enhanced_path


def _validate_receipt_response(parsed_json: dict | None, raw_output: str) -> ReceiptDataSchema:
    payload = parsed_json
    if payload is None:
        try:
            payload = parse_json_dict_from_text(raw_output)
        except Exception as exc:
            raise AgentRunnerError(f"Agent output did not contain valid receipt JSON: {exc}") from exc
    return ReceiptDataSchema.model_validate(payload)


async def analyze_receipt(
    image_path: str | Path,
    runner: AsyncAgentRunner | None = None,
    known_shops: Sequence[ShopHint] = (),
    enhance: bool = False,
    enhanced_output_path: str | Path | None = None,
    timeout_seconds: float = 120.0,
) -> ReceiptAnalysisResult:
    """Analyze a single receipt image with a CLI agent and validate structured output."""
    active_runner = runner or get_agent_runner()
    request, enhanced_path = _prepare_request(
        image_path,
        known_shops=known_shops,
        enhance=enhance,
        enhanced_output_path=enhanced_output_path,
        timeout_seconds=timeout_seconds,
    )
    response = await active_runner.run(request)
    receipt_data = _validate_receipt_response(response.parsed_json, response.raw_output)
    return ReceiptAnalysisResult(
        receipt_data=receipt_data,
        raw_output=response.raw_output,
        enhanced_image_path=enhanced_path,
    )


async def analyze_receipt_batch(
    image_paths: Sequence[str | Path],
    runner: AsyncAgentRunner | None = None,
    known_shops: Sequence[ShopHint] = (),
    enhance: bool = False,
    timeout_seconds: float = 120.0,
) -> list[ReceiptAnalysisResult]:
    """Analyze a batch of receipt images concurrently using bounded runner semaphore."""
    active_runner = runner or get_agent_runner()
    prepared = [
        _prepare_request(
            path,
            known_shops=known_shops,
            enhance=enhance,
            timeout_seconds=timeout_seconds,
        )
        for path in image_paths
    ]
    responses = await active_runner.run_many([req for req, _ in prepared])
    return [
        ReceiptAnalysisResult(
            receipt_data=_validate_receipt_response(resp.parsed_json, resp.raw_output),
            raw_output=resp.raw_output,
            enhanced_image_path=enhanced_path,
        )
        for resp, (_, enhanced_path) in zip(responses, prepared)
    ]


def analyze_receipt_sync(
    image_path: str | Path,
    runner: AsyncAgentRunner | None = None,
    known_shops: Sequence[ShopHint] = (),
    enhance: bool = False,
    enhanced_output_path: str | Path | None = None,
    timeout_seconds: float = 120.0,
) -> ReceiptAnalysisResult:
    """Synchronous wrapper around analyze_receipt for non-async callers."""
    return asyncio.run(
        analyze_receipt(
            image_path,
            runner=runner,
            known_shops=known_shops,
            enhance=enhance,
            enhanced_output_path=enhanced_output_path,
            timeout_seconds=timeout_seconds,
        )
    )
