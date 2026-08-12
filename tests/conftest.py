import os
import time
from dataclasses import dataclass
from typing import Any

import pytest
import requests
from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class ApiResponse:
    response: requests.Response
    elapsed_ms: float

    def json(self) -> dict[str, Any]:
        return self.response.json()


class StripeClient:
    def __init__(self, api_key: str, base_url: str, timeout_seconds: float, performance_threshold_ms: float):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self.performance_threshold_ms = performance_threshold_ms

    def request(self, method: str, path: str, **kwargs: Any) -> ApiResponse:
        headers = kwargs.pop("headers", {})
        headers.setdefault("Authorization", f"Bearer {self.api_key}")
        start = time.perf_counter()
        response = requests.request(
            method=method,
            url=f"{self.base_url}{path}",
            headers=headers,
            timeout=self.timeout_seconds,
            **kwargs,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"{method.upper()} {path} -> {response.status_code} in {elapsed_ms:.2f} ms")
        assert elapsed_ms < self.performance_threshold_ms, (
            f"API response took {elapsed_ms:.2f} ms; threshold is {self.performance_threshold_ms:.2f} ms"
        )
        return ApiResponse(response=response, elapsed_ms=elapsed_ms)


@pytest.fixture(scope="session")
def stripe_base_url() -> str:
    return os.getenv("STRIPE_BASE_URL", "https://api.stripe.com")


@pytest.fixture(scope="session")
def api_timeout_seconds() -> float:
    return float(os.getenv("API_TIMEOUT_SECONDS", "10"))


@pytest.fixture(scope="session")
def performance_threshold_ms() -> float:
    return float(os.getenv("PERFORMANCE_THRESHOLD_MS", "1000"))


@pytest.fixture(scope="session")
def stripe_api_key() -> str | None:
    key = os.getenv("STRIPE_API_KEY")
    if not key or key == "sk_test_your_real_test_mode_key_here":
        return None
    return key


@pytest.fixture(scope="session")
def stripe_client(stripe_api_key: str | None, stripe_base_url: str, api_timeout_seconds: float, performance_threshold_ms: float) -> StripeClient:
    if not stripe_api_key:
        pytest.skip("STRIPE_API_KEY is not configured. Copy .env.example to .env and set a real Stripe test-mode key.")
    return StripeClient(
        api_key=stripe_api_key,
        base_url=stripe_base_url,
        timeout_seconds=api_timeout_seconds,
        performance_threshold_ms=performance_threshold_ms,
    )


@pytest.fixture(scope="session")
def invalid_stripe_client(stripe_base_url: str, api_timeout_seconds: float, performance_threshold_ms: float) -> StripeClient:
    return StripeClient(
        api_key="sk_test_invalid_key_for_negative_testing",
        base_url=stripe_base_url,
        timeout_seconds=api_timeout_seconds,
        performance_threshold_ms=performance_threshold_ms,
    )
