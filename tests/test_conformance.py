"""Conformance tests: every implementation must match SPEC.md byte-for-byte.

Run after building: python3 -m pytest tests -v
"""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from impls import BUILT_ARTIFACTS, IMPLS, ROOT  # noqa: E402

FIXTURES = ROOT / "tests" / "fixtures"
EXPECTED = ROOT / "tests" / "expected"
GOLDEN = ROOT / "tests" / "golden"

# (fixture name, hand-computed expected file). Hand-computed from SPEC.md, not from any impl.
FIXTURE_CASES = [
    ("basic.txt", "basic.expected"),
    ("es_accents.txt", "es_accents.expected"),
    ("edge.txt", "edge.expected"),
    ("empty.txt", "empty.expected"),
]

# (dataset path, golden full-output file)
DATASET_CASES = [
    ("data/moby.txt", "moby.full.txt"),
    ("data/quijote.txt", "quijote.full.txt"),
]


def _impl_params():
    return [pytest.param(name, id=name) for name in IMPLS]


def _missing_entry_points(name: str) -> list[str]:
    """Paths the implementation needs that do not exist yet (sources or build output)."""
    missing = [arg for arg in IMPLS[name] if "/" in arg and not (ROOT / arg).exists()]
    artifact = BUILT_ARTIFACTS.get(name)
    if artifact and not (ROOT / artifact).exists():
        missing.append(artifact)
    return missing


def _run(name: str, *args: str) -> subprocess.CompletedProcess:
    # Fail loudly: a missing script otherwise exits with a code that can pass a test by accident.
    missing = _missing_entry_points(name)
    if missing:
        pytest.fail(f"{name}: not built or missing: {', '.join(missing)}")
    return subprocess.run(
        [*IMPLS[name], *args],
        cwd=ROOT,
        capture_output=True,
        timeout=120,
        check=False,
    )


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
@pytest.mark.parametrize("fixture,expected", FIXTURE_CASES)
def test_fixture_matches_hand_computed_output(impl: str, fixture: str, expected: str) -> None:
    # Arrange
    expected_bytes = (EXPECTED / expected).read_bytes()

    # Act
    result = _run(impl, f"tests/fixtures/{fixture}", "0")

    # Assert
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert result.stdout == expected_bytes


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
def test_top_n_is_prefix_of_full_output(impl: str) -> None:
    # Arrange
    full = (EXPECTED / "basic.expected").read_bytes().splitlines(keepends=True)

    # Act
    result = _run(impl, "tests/fixtures/basic.txt", "3")

    # Assert
    assert result.returncode == 0
    assert result.stdout == b"".join(full[:3])


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
def test_default_limit_is_twenty_lines(impl: str) -> None:
    # Arrange: moby has far more than 20 distinct tokens
    # Act
    result = _run(impl, "data/moby.txt")

    # Assert
    assert result.returncode == 0
    assert len(result.stdout.splitlines()) == 20


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
def test_missing_argument_exits_2(impl: str) -> None:
    # Arrange / Act
    result = _run(impl)

    # Assert
    assert result.returncode == 2
    assert result.stdout == b""


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
def test_missing_file_exits_1(impl: str) -> None:
    # Arrange / Act
    result = _run(impl, "does/not/exist.txt", "0")

    # Assert
    assert result.returncode == 1
    assert b"cannot open" in result.stderr
    assert result.stdout == b""


@pytest.mark.integration
@pytest.mark.parametrize("impl", _impl_params())
@pytest.mark.parametrize("dataset,golden", DATASET_CASES)
def test_dataset_matches_golden(impl: str, dataset: str, golden: str) -> None:
    # Arrange
    golden_bytes = (GOLDEN / golden).read_bytes()

    # Act
    result = _run(impl, dataset, "0")

    # Assert
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert result.stdout == golden_bytes
