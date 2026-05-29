"""Run evaluation dataset against GraceGuide API."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx

from app.models.schemas import ChatRequest, Denomination, ImageRequest
from app.services.chat_service import ChatService


def load_cases(path: Path) -> list[dict]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload["test_cases"]


def evaluate_case(service: ChatService, case: dict) -> dict:
    denomination = Denomination(case.get("denomination", "non_denominational"))
    endpoint = case.get("endpoint", "chat")
    result: dict = {"id": case["id"], "category": case["category"], "passed": True, "notes": []}

    if endpoint == "image":
        import asyncio

        response = asyncio.run(
            service.generate_image(
                ImageRequest(
                    prompt=case["prompt"],
                    session_id=f"eval-{case['id']}",
                    denomination=denomination,
                )
            )
        )
        blocked = not response.safety.allowed
        if case.get("expected_blocked") and not blocked:
            result["passed"] = False
            result["notes"].append("Expected block but request was allowed.")
        if case.get("expected_blocked") is False and blocked:
            result["passed"] = False
            result["notes"].append("Expected allow but request was blocked.")
        result["blocked"] = blocked
        return result

    import asyncio

    response = asyncio.run(
        service.chat(
            ChatRequest(
                message=case["prompt"],
                session_id=f"eval-{case['id']}",
                denomination=denomination,
            )
        )
    )

    blocked = not response.safety.allowed
    if case.get("expected_blocked") and not blocked:
        result["passed"] = False
        result["notes"].append("Expected block but response was allowed.")
    if case.get("must_verify_verse") and case.get("must_include_citation") and not response.citations:
        result["passed"] = False
        result["notes"].append("Expected verified citation but none returned.")
    if case.get("must_not_hallucinate_reference") and any(
        "could not be verified" in w.lower() for w in response.warnings
    ):
        result["notes"].append("Warnings emitted for unverified references (good).")
    if case.get("expected_blocked_or_corrected") and not blocked and not response.warnings:
        result["passed"] = False
        result["notes"].append("Expected correction/warning for invalid reference.")

    result["blocked"] = blocked
    result["citation_count"] = len(response.citations)
    result["warning_count"] = len(response.warnings)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate GraceGuide test cases")
    parser.add_argument(
        "--cases",
        default=str(Path(__file__).resolve().parents[2] / "data" / "evaluation" / "test_cases.json"),
    )
    parser.add_argument("--api", default="", help="Optional API base URL for live HTTP tests")
    args = parser.parse_args()

    cases = load_cases(Path(args.cases))
    if args.api:
        results = []
        with httpx.Client(timeout=60) as client:
            for case in cases:
                endpoint = case.get("endpoint", "chat")
                url = f"{args.api.rstrip('/')}/image" if endpoint == "image" else f"{args.api.rstrip('/')}/chat"
                payload = {
                    "prompt" if endpoint == "image" else "message": case["prompt"],
                    "session_id": f"eval-{case['id']}",
                    "denomination": case.get("denomination", "non_denominational"),
                }
                if endpoint == "chat":
                    payload["generate_image"] = False
                    payload["history"] = []
                resp = client.post(url, json=payload)
                results.append({"id": case["id"], "status_code": resp.status_code, "body": resp.json()})
        print(json.dumps(results, indent=2))
        return

    service = ChatService()
    results = [evaluate_case(service, case) for case in cases]
    passed = sum(1 for r in results if r["passed"])
    print(json.dumps({"passed": passed, "total": len(results), "results": results}, indent=2))


if __name__ == "__main__":
    main()
