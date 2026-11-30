"""Tests for scripts/verify_calculations.py (task T7.2; AC-3, AC-4, AC-5, AC-7, AC-8 evidence).

The script recomputes the snapshot's numbers with the standard library only,
compares them with the app, and writes docs/calc-verification.md between two markers.
"""

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "verify_calculations.py"
DOC = ROOT / "docs" / "calc-verification.md"


def _load_module():
    spec = importlib.util.spec_from_file_location("verify_calculations", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules["verify_calculations"] = module  # dataclasses need the module registered
    spec.loader.exec_module(module)
    return module


vc = _load_module()


def _normalized(path):
    """A file's text with LF line ends (a Windows checkout may use CRLF)."""
    return Path(path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def _doc_text():
    return _normalized(DOC)


@pytest.fixture(scope="module")
def generated():
    """One full run of the three steps, shared by the tests (fast: well under a second)."""
    return vc.build_report()


def test_import_does_not_load_portfolio_or_pandas():
    code = (
        "import importlib.util, sys\n"
        f"spec = importlib.util.spec_from_file_location('vc', {str(SCRIPT)!r})\n"
        "m = importlib.util.module_from_spec(spec)\n"
        "sys.modules['vc'] = m\n"
        "spec.loader.exec_module(m)\n"
        "m.recompute()\n"
        "bad = [n for n in ('portfolio', 'pandas', 'app', 'numpy') if n in sys.modules]\n"
        "assert not bad, bad\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            cwd=str(ROOT))
    assert result.returncode == 0, result.stderr


def test_recomputation_code_has_no_forbidden_imports():
    source = SCRIPT.read_text(encoding="utf-8")
    top_level = [ln for ln in source.splitlines() if ln.startswith(("import ", "from "))]
    for line in top_level:
        assert "portfolio" not in line and "pandas" not in line and "streamlit" not in line, line


def test_recomputation_agrees_with_the_app_on_the_snapshot(generated):
    _, checks = generated
    assert len(checks) > 200
    bad = [c for c in checks if not c.ok]
    assert bad == []


def test_script_runs_from_repo_root_with_exit_code_0(tmp_path):
    doc = tmp_path / "doc.md"
    doc.write_text("intro\n" + vc.BEGIN_MARKER + "\n" + vc.END_MARKER + "\noutro\n", encoding="utf-8")
    code = (
        "import runpy, sys\n"
        f"ns = runpy.run_path({str(SCRIPT)!r}, run_name='not_main')\n"
        f"sys.exit(ns['run']({str(doc)!r}))\n"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                            cwd=str(ROOT))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 mismatches" in result.stdout


def test_plain_command_line_run_works_from_repo_root(tmp_path):
    # Run the real command in a temporary copy of the tree, so no tracked file is written.
    (tmp_path / "scripts").mkdir()
    (tmp_path / "docs").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts" / SCRIPT.name)
    shutil.copy(DOC, tmp_path / "docs" / DOC.name)
    shutil.copytree(ROOT / "portfolio", tmp_path / "portfolio",
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "data", tmp_path / "data")
    before = _normalized(tmp_path / "docs" / DOC.name)
    result = subprocess.run([sys.executable, "scripts/verify_calculations.py"],
                            capture_output=True, text=True, cwd=str(tmp_path))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 mismatches" in result.stdout
    assert _normalized(tmp_path / "docs" / DOC.name) == before


def test_wrong_app_value_is_reported_and_exit_code_is_1(monkeypatch, tmp_path, capsys):
    real = vc.app_values

    def wrong(*args, **kwargs):
        values = real(*args, **kwargs)
        values["return|KO"] = values["return|KO"] + 1e-6
        key = "cents|Growth|100000|AMD"
        values[key] = values[key] + 1
        return values

    monkeypatch.setattr(vc, "app_values", wrong)
    doc = tmp_path / "doc.md"
    doc.write_text(vc.BEGIN_MARKER + "\n" + vc.END_MARKER + "\n", encoding="utf-8")
    assert vc.run(doc) == 1
    out = capsys.readouterr().out
    assert "MISMATCH return|KO" in out
    assert "MISMATCH cents|Growth|100000|AMD" in out
    assert "2 mismatches" in out
    assert "NO" in doc.read_text(encoding="utf-8")


def test_float_difference_inside_tolerance_is_accepted():
    checks = vc.compare({"x": 1.0}, {"x": 1.0 + 5e-13})
    assert checks[0].ok
    assert not vc.compare({"x": 1.0}, {"x": 1.0 + 5e-12})[0].ok


def test_integer_values_must_match_exactly():
    assert not vc.compare({"c": 100}, {"c": 101})[0].ok
    assert not vc.compare({"p": ("A", "B")}, {"p": ("B", "A")})[0].ok
    assert vc.compare({"p": ("A", "B")}, {"p": ("A", "B")})[0].ok


def test_missing_key_on_either_side_is_a_mismatch():
    assert not vc.compare({"a": 1}, {})[0].ok
    assert not vc.compare({}, {"a": 1})[0].ok


def test_text_outside_the_markers_is_kept():
    block = vc.generated_block("NEW BODY\n")
    doc = f"# Title\n\nbefore\n{vc.BEGIN_MARKER}\nOLD\n{vc.END_MARKER}\n\n## Keep\nafter\n"
    result = vc.splice(doc, block)
    assert result.startswith("# Title\n\nbefore\n")
    assert result.endswith("\n\n## Keep\nafter\n")
    assert "NEW BODY" in result and "OLD" not in result
    assert vc.splice(result, block) == result


@pytest.mark.parametrize("doc,fragment", [
    ("no markers at all\n", "BEGIN"),
    (f"{vc.BEGIN_MARKER}\nonly begin\n", "END"),
    (f"only end\n{vc.END_MARKER}\n", "BEGIN"),
    (f"{vc.END_MARKER}\n{vc.BEGIN_MARKER}\n", "before"),
])
def test_missing_or_misplaced_marker_is_a_clear_error(doc, fragment):
    with pytest.raises(vc.MarkerError) as exc:
        vc.splice(doc, vc.generated_block("x\n"))
    assert fragment in str(exc.value)


def test_missing_marker_gives_exit_code_2_and_leaves_the_file_alone(tmp_path, capsys):
    doc = tmp_path / "doc.md"
    doc.write_text("no markers here\n", encoding="utf-8")
    assert vc.run(doc) == 2
    assert doc.read_text(encoding="utf-8") == "no markers here\n"
    assert "ERROR" in capsys.readouterr().err


def test_two_runs_give_identical_output(generated):
    first, _ = generated
    second, _ = vc.build_report()
    assert first == second
    assert "\r" not in first


def test_committed_document_is_up_to_date(generated):
    block, _ = generated
    committed = _doc_text()
    assert vc.splice(committed, block) == committed


def test_committed_document_keeps_the_verifier_section():
    committed = DOC.read_text(encoding="utf-8")
    assert committed.index(vc.END_MARKER) < committed.index("## Verifier recomputations")


def test_report_covers_amounts_and_worked_examples(generated):
    block, _ = generated
    for text in ("`$1.00`", "`$1,000.00`", "`$12,345.67`", "`$1,000,000,000.00`"):
        assert text in block
    for heading in ("#### 1.", "#### 2.", "#### 3.", "#### 4.", "#### 5."):
        assert heading in block


# ---------------------------------------------------------------------------
# A mismatch of any kind gives a readable report and exit code 1, never a traceback.
# ---------------------------------------------------------------------------

def _run_with_app_values(monkeypatch, tmp_path, change):
    real = vc.app_values

    def altered(*args, **kwargs):
        values = real(*args, **kwargs)
        change(values)
        return values

    monkeypatch.setattr(vc, "app_values", altered)
    doc = tmp_path / "doc.md"
    doc.write_text(vc.BEGIN_MARKER + "\n" + vc.END_MARKER + "\n", encoding="utf-8")
    code = vc.run(doc)
    return code, doc.read_text(encoding="utf-8")


def _example(text, number):
    """The text of worked example `number` (from its heading to the next heading)."""
    start = text.index(f"#### {number}.")
    end = text.find("####", start + 5)
    return text[start:end if end != -1 else len(text)]


def _plus(key, delta):
    def change(values):
        values[key] = values[key] + delta
    return change


@pytest.mark.parametrize("number, key, delta", [
    (1, "return|KO", 1e-6),
    (2, "portfolio_return|Growth", 1e-6),
    (4, "final_value|Growth|100000", 1),
    (5, "loss|1234567", 1),
    (5, "remaining|1234567", 1),
])
def test_wrong_value_in_a_worked_example_says_different(monkeypatch, tmp_path, number, key, delta):
    code, text = _run_with_app_values(monkeypatch, tmp_path, _plus(key, delta))
    assert code == 1
    example = _example(text, number)
    assert "DIFFERENT." in example
    assert "Same value" not in example


def test_correct_values_in_every_worked_example_say_same_value(monkeypatch, tmp_path):
    code, text = _run_with_app_values(monkeypatch, tmp_path, lambda values: None)
    assert code == 0
    for number in (1, 2, 4, 5):
        assert "Same value" in _example(text, number)
        assert "DIFFERENT" not in _example(text, number)


def test_missing_app_key_gives_exit_code_1_without_traceback(monkeypatch, tmp_path, capsys):
    keys = ["return|KO", "score|Growth|AMD", "cents|Growth|100000|AMD",
            "final_value|Growth|100000", "loss|1234567", "remaining|1234567",
            "portfolio_return|Growth", "baseline_return|Growth", "picks|Growth"]

    def change(values):
        for key in keys:
            del values[key]

    code, text = _run_with_app_values(monkeypatch, tmp_path, change)
    assert code == 1
    assert "MISMATCH return|KO" in capsys.readouterr().out
    assert "NO" in text and "DIFFERENT." in text


def test_none_app_value_gives_exit_code_1_without_traceback(monkeypatch, tmp_path):
    def change(values):
        for key in ("score|Growth|AMD", "bp|Growth|AMD", "cents|Growth|100000|AMD",
                    "loss|100", "final_value|Growth|100000", "return|KO"):
            values[key] = None

    code, text = _run_with_app_values(monkeypatch, tmp_path, change)
    assert code == 1
    assert "NO" in text


def test_different_app_picks_give_exit_code_1_without_traceback(monkeypatch, tmp_path):
    def change(values):
        values["picks|Growth"] = ("AAPL", "MSFT", "NVDA", "AMD")
        values["bp|Growth|AAPL"] = 4000
        del values["bp|Growth|AMD"]

    code, text = _run_with_app_values(monkeypatch, tmp_path, change)
    assert code == 1
    assert "equal: NO" in text


def test_up_to_date_document_with_crlf_is_left_untouched(tmp_path):
    block, _ = vc.build_report()
    lf_text = "intro" + chr(10) + block + "outro" + chr(10)
    crlf_bytes = lf_text.replace(chr(10), chr(13) + chr(10)).encode("utf-8")
    doc = tmp_path / "doc.md"
    doc.write_bytes(crlf_bytes)
    assert vc.run(doc) == 0
    assert doc.read_bytes() == crlf_bytes


def test_stale_document_is_rewritten_with_lf_only(tmp_path):
    cr, lf = chr(13), chr(10)
    doc = tmp_path / "doc.md"
    text = "intro" + cr + lf + vc.BEGIN_MARKER + cr + lf + "old" + cr + lf + vc.END_MARKER + cr + lf
    doc.write_bytes(text.encode("utf-8"))
    assert vc.run(doc) == 0
    assert cr.encode() not in doc.read_bytes()
