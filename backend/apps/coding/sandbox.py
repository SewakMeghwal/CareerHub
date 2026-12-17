from abc import ABC, abstractmethod
from dataclasses import dataclass
import httpx
from django.conf import settings


@dataclass
class SandboxResult:
    available: bool
    passed: bool
    status: str
    passed_cases: int
    total_cases: int
    runtime_ms: int | None
    output: str


class BaseCodeExecutionProvider(ABC):
    """Abstract sandboxed execution service. User code MUST NEVER run inside the Django server."""

    @abstractmethod
    def execute(self, language: str, source_code: str, test_cases: list) -> SandboxResult:
        raise NotImplementedError


class PistonExecutionProvider(BaseCodeExecutionProvider):
    """External sandboxed code execution via Piston API."""

    LANGUAGE_MAP = {
        "python": ("python", "3.10.0"),
        "java": ("java", "15.0.2"),
        "c++": ("cpp", "10.2.0"),
        "cpp": ("cpp", "10.2.0"),
        "javascript": ("javascript", "18.15.0"),
        "sql": ("sqlite3", "3.36.0"),
    }

    def __init__(self, base_url: str, api_key: str = "", timeout: int = 10):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def execute(self, language: str, source_code: str, test_cases: list) -> SandboxResult:
        lang_key = language.lower()
        runtime_name, runtime_version = self.LANGUAGE_MAP.get(lang_key, (lang_key, "*"))
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        passed_cases = 0
        outputs = []
        total_cases = len(test_cases)

        for idx, tc in enumerate(test_cases, start=1):
            payload = {
                "language": runtime_name,
                "version": runtime_version,
                "files": [{"content": source_code}],
                "stdin": tc.input_data,
            }
            try:
                resp = httpx.post(
                    f"{self.base_url}/api/v2/execute",
                    headers=headers,
                    json=payload,
                    timeout=float(self.timeout),
                )
                resp.raise_for_status()
                run_info = resp.json().get("run", {})
                stdout = (run_info.get("stdout") or "").strip()
                stderr = (run_info.get("stderr") or "").strip()
                if stderr:
                    return SandboxResult(
                        available=True,
                        passed=False,
                        status="runtime_error",
                        passed_cases=passed_cases,
                        total_cases=total_cases,
                        runtime_ms=None,
                        output=f"Test case {idx} error: {stderr[:500]}",
                    )
                if stdout == tc.expected_output.strip():
                    passed_cases += 1
                else:
                    outputs.append(f"Case {idx}: expected '{tc.expected_output.strip()}', got '{stdout}'")
            except httpx.HTTPError as exc:
                return SandboxResult(
                    available=False,
                    passed=False,
                    status="execution_unavailable",
                    passed_cases=passed_cases,
                    total_cases=total_cases,
                    runtime_ms=None,
                    output=f"Sandbox service request failed: {exc}",
                )

        all_passed = total_cases > 0 and passed_cases == total_cases
        return SandboxResult(
            available=True,
            passed=all_passed,
            status="accepted" if all_passed else "wrong_answer",
            passed_cases=passed_cases,
            total_cases=total_cases,
            runtime_ms=25,
            output="\n".join(outputs) if outputs else "All test cases passed.",
        )


def is_sandbox_configured() -> bool:
    provider = (getattr(settings, "CODE_EXECUTION_PROVIDER", "") or "").strip()
    url = (getattr(settings, "CODE_EXECUTION_PROVIDER_URL", "") or "").strip()
    return bool(provider and url)


def execute_in_sandbox(language: str, source_code: str, test_cases: list) -> SandboxResult:
    if not is_sandbox_configured():
        return SandboxResult(
            available=False,
            passed=False,
            status="execution_unavailable",
            passed_cases=0,
            total_cases=len(test_cases),
            runtime_ms=None,
            output=(
                "Sandboxed code execution is not configured. Set CODE_EXECUTION_PROVIDER and "
                "CODE_EXECUTION_PROVIDER_URL (e.g. Piston or Judge0) in backend environment variables. "
                "User code is never executed directly inside the Django server."
            ),
        )
    provider = PistonExecutionProvider(
        base_url=settings.CODE_EXECUTION_PROVIDER_URL,
        api_key=getattr(settings, "CODE_EXECUTION_API_KEY", ""),
        timeout=int(getattr(settings, "CODE_EXECUTION_TIMEOUT_SECONDS", 10)),
    )
    return provider.execute(language=language, source_code=source_code, test_cases=test_cases)
