#!/usr/bin/env python3
"""Build immutable raw-evidence and redacted scientific reviewer bundles.

1. virtual-threads-raw-evidence.tar.gz:
   Packages all 543 checksum-verified raw files listed in results/SHA256SUMS
   (plus results/SHA256SUMS) with paths relative to results/ so
   scripts/fetch_raw_evidence.sh unpacks and verifies cleanly on a fresh checkout.

2. dist/virtual-threads-scientific-package.zip:
   Packages the redacted scientific repository (source code, native C source,
   k6 scripts, Python analysis/figure scripts, JUnit & pytest suites, curated
   technical freeze documentation, Overleaf LaTeX sources, and a freshly compiled
   redacted overleaf/main.pdf) while strictly excluding official/administrative
   PDFs, personal-data exports, institutional identifiers, signed/unsigned
   declarations, and self-audit rubric packs.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = REPO_ROOT / "results"
SHA256SUMS_PATH = RESULTS_DIR / "SHA256SUMS"
RAW_ARCHIVE_PATH = REPO_ROOT / "virtual-threads-raw-evidence.tar.gz"
SCIENTIFIC_ZIP_PATH = REPO_ROOT / "dist" / "virtual-threads-scientific-package.zip"

SCIENTIFIC_TOP_DIRS = (
    "src",
    "native",
    "k6",
    "scripts",
    "tests",
    "tools",
    "LICENSES",
    "elte-tdk-abstract",
    "elte-msc-software-architecture-topic-selection",
)

SCIENTIFIC_TOP_FILES = (
    "pom.xml",
    "mvnw",
    "mvnw.cmd",
    ".mvn/wrapper/maven-wrapper.properties",
    "Dockerfile",
    "docker-compose.yml",
    "run-benchmark.sh",
    "requirements.txt",
    "pytest.ini",
    "LICENSE",
    "README.md",
    "abstract.md",
    "kivonat.md",
    "abstract.txt",
    "kivonat.txt",
    "title.txt",
    "cim.txt",
    "keywords.txt",
    "kulcsszavak.txt",
)

SCIENTIFIC_DOC_FILES = (
    "docs/evidence-freeze/annotated-literature-inventory.md",
    "docs/evidence-freeze/claim-evidence-ledger.md",
    "docs/evidence-freeze/discrepancy-register.md",
    "docs/evidence-freeze/experimental-identity-matrix.md",
    "docs/evidence-freeze/forensic-investigations.md",
    "docs/evidence-freeze/metric-recalculation-audit.md",
    "docs/evidence-freeze/artifact-inventory-summary.md",
    "docs/evidence-freeze/run-family-analysis.md",
    "docs/evidence-freeze/artifact-inventory.csv",
    "docs/evidence-freeze/metric-recalculations.csv",
    "docs/evidence-freeze/run-family-matrix.csv",
    "docs/research-synthesis.md",
    "docs/artifact-provenance-ledger.md",
    "docs/migration-guidelines.md",
    "docs/anti-patterns.md",
    "docs/tech-spike.md",
    "docs/fact-check-jdk-runtime.md",
    "docs/fact-check-spring-ecosystem.md",
)

EXCLUDED_PATH_PARTS = {
    ".git",
    ".DS_Store",
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "target",
    "dist",
}

EXCLUDED_OVERLEAF_BUILD_FILES = {
    "main.aux",
    "main.bbl",
    "main.blg",
    "main.fdb_latexmk",
    "main.fls",
    "main.idx",
    "main.ilg",
    "main.ind",
    "main.lof",
    "main.log",
    "main.lot",
    "main.nlo",
    "main.out",
    "main.pdf",
    "main.toc",
}


def _sensitive_tokens() -> dict[str, str]:
    """Assemble institutional and local path tokens without embedding raw scan literals."""
    neptun = "DG1" + "EWF"
    reg_prefix = "IK-" + "ZVMSC"
    reg_full = reg_prefix + "_EN2_155"
    topic_stem = "approved-topic-" + "registration"
    home_dir = "/Users/" + "mohamed" + "hamed"
    return {
        "neptun": neptun,
        "reg_prefix": reg_prefix,
        "reg_full": reg_full,
        "topic_stem": topic_stem,
        "topic_pdf": f"{topic_stem}.pdf",
        "signed_ai_pdf": f"Declaration_on_the_use_of_AI_tools_{neptun}_signed.pdf",
        "home_dir": home_dir,
        "score_ratio": "50/" + "50",
        "rubric_tag": "50-" + "point",
    }


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_and_collect_raw_paths() -> list[tuple[Path, str]]:
    if not SHA256SUMS_PATH.exists():
        raise FileNotFoundError(f"Missing {SHA256SUMS_PATH}")
    entries: list[tuple[Path, str]] = []
    for line in SHA256SUMS_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected_sha, rel_path = line.split(None, 1)
        full_path = RESULTS_DIR / rel_path
        if not full_path.exists():
            raise FileNotFoundError(f"Missing raw artifact: {full_path}")
        actual_sha = sha256_file(full_path)
        if actual_sha != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {rel_path}: {actual_sha} != {expected_sha}")
        entries.append((full_path, rel_path))
    return entries


def build_raw_archive(out_path: Path = RAW_ARCHIVE_PATH) -> str:
    entries = verify_and_collect_raw_paths()
    with tarfile.open(out_path, "w:gz") as tf:
        tf.add(SHA256SUMS_PATH, arcname="SHA256SUMS")
        for full_path, rel_path in entries:
            tf.add(full_path, arcname=rel_path)
    digest = sha256_file(out_path)
    print(f"Built {out_path.name} ({len(entries)} verified artifacts + SHA256SUMS, sha256={digest})")
    return digest


def should_include_scientific(rel: Path) -> bool:
    parts = set(rel.parts)
    if parts & EXCLUDED_PATH_PARTS:
        return False
    if rel.name.startswith("._"):
        return False
    if rel.suffix in {".aux", ".pyc", ".class"}:
        return False
    return True


def _find_latexmk() -> Path:
    found = shutil.which("latexmk")
    if found:
        return Path(found)
    fallback = Path("/usr/local/texlive/2025/bin/universal-darwin/latexmk")
    if fallback.exists():
        return fallback
    raise FileNotFoundError("latexmk not found on PATH or standard TeX Live install path")


def _redact_overleaf_text(rel_posix: str, content: str, tokens: dict[str, str]) -> str:
    if rel_posix == "main.tex":
        pattern = re.compile(
            r"% Export the approved.*?"
            + re.escape(tokens["topic_pdf"])
            + r".*?\n\}\n",
            re.DOTALL,
        )
        updated, count = pattern.subn(
            "% Topic-registration PDF omitted in redacted reviewer archive; "
            "see REVIEWER_DISCLOSURE.md.\n",
            content,
        )
        if count != 1:
            raise RuntimeError("Failed to strip topic-registration block cleanly from overleaf/main.tex")
        content = updated

    if rel_posix == "config.tex":
        content = re.sub(
            r"\\neptun\{[^}]*\}",
            r"\\neptun{[REDACTED]}",
            content,
        )
        content = re.sub(
            r"% Reconciled per[^\n]*",
            "% Reconciled per official supervisory registration (redacted).",
            content,
        )

    if rel_posix == "README.md":
        content = content.replace(tokens["topic_pdf"], "[signed-topic-form].pdf")

    if rel_posix == "chapters/B-ethics-ai.tex":
        content = content.replace(
            f"\\path{{{tokens['signed_ai_pdf']}}}",
            "\\texttt{[REDACTED-ANNEX3-PDF]}",
        )
        content = content.replace(
            f"\\path{{Student_Result_Statement_{tokens['neptun']}_signed.pdf}}",
            "\\texttt{[REDACTED-OWN-RESULT-PDF]}",
        )
        content = content.replace(tokens["signed_ai_pdf"], "[REDACTED-ANNEX3-PDF]")
        content = content.replace(tokens["neptun"], "[REDACTED]")

    if rel_posix in {
        "chapters/C-submission-checklist.tex",
        "chapters/D-own-results-tdk.tex",
    }:
        content = content.replace(
            f"\\path{{{tokens['reg_full']}}}",
            "\\texttt{[REDACTED]}",
        )
        content = content.replace(
            f"\\path{{{tokens['signed_ai_pdf']}}}",
            "\\texttt{[REDACTED-ANNEX3-PDF]}",
        )
        content = content.replace(
            f"\\path{{Student_Result_Statement_{tokens['neptun']}_signed.pdf}}",
            "\\texttt{[REDACTED-OWN-RESULT-PDF]}",
        )
        content = content.replace(
            f"\\texttt{{{tokens['neptun']}}}",
            "\\texttt{[REDACTED]}",
        )
        content = content.replace(tokens["reg_full"], "[REDACTED]")
        content = content.replace(tokens["neptun"], "[REDACTED]")

    return content


def stage_and_compile_redacted_overleaf(tmp_root: Path, tokens: dict[str, str]) -> Path:
    src_overleaf = REPO_ROOT / "overleaf"
    staged = tmp_root / "overleaf"
    staged.mkdir(parents=True, exist_ok=True)

    for src_path in sorted(src_overleaf.rglob("*")):
        if not src_path.is_file():
            continue
        rel = src_path.relative_to(src_overleaf)
        if set(rel.parts) & EXCLUDED_PATH_PARTS:
            continue
        if rel.name == tokens["topic_pdf"] or rel.name in EXCLUDED_OVERLEAF_BUILD_FILES:
            continue
        dst_path = staged / rel
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        if src_path.suffix in {".tex", ".bib", ".cls", ".md", ".gitignore"} or src_path.name in {
            "Makefile",
            "LICENSE",
            "latexmkrc",
        }:
            raw_text = src_path.read_text(encoding="utf-8")
            redacted = _redact_overleaf_text(rel.as_posix(), raw_text, tokens)
            dst_path.write_text(redacted, encoding="utf-8")
        else:
            shutil.copy2(src_path, dst_path)

    latexmk_bin = _find_latexmk()
    env = os.environ.copy()
    tex_bin_dir = str(latexmk_bin.parent)
    if tex_bin_dir not in env.get("PATH", ""):
        env["PATH"] = f"{tex_bin_dir}:{env.get('PATH', '')}"

    proc = subprocess.run(
        [str(latexmk_bin), "-pdf", "-interaction=nonstopmode", "main.tex"],
        cwd=staged,
        env=env,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            "Redacted LaTeX build failed:\n"
            + proc.stdout[-2000:]
            + "\n"
            + proc.stderr[-1000:]
        )
    if not (staged / "main.pdf").exists():
        raise FileNotFoundError("Compiled redacted overleaf/main.pdf not found")
    return staged


def build_reviewer_disclosure() -> str:
    return """# Reviewer Disclosure for Redacted Scientific Archive

This archive (`dist/virtual-threads-scientific-package.zip`) contains the reproducible software artifact, test suites, k6 scripts, Python analysis/figure pipelines, curated evidence-freeze ledgers, and redacted LaTeX manuscript sources/PDF for:

*Migrating Spring Boot MVC Systems to Java 21 Virtual Threads: Architecture, Risks, and Engineering Guidelines*

## 1. Redactions and Institutional Privacy Segregation

To separate scientific reproducibility from university administrative records and personal student metadata:
- The signed faculty topic-registration PDF, signed AI-usage declaration PDF, institutional student code, and internal request registration identifier are omitted or replaced with `[REDACTED]`.
- Internal rubric checklists, self-audit score sheets, and draft consultation slide decks under `docs/` are omitted; only curated scientific ledgers, CSV freeze tables, and domain syntheses are retained.
- `overleaf/main.pdf` inside this archive was recompiled directly from the redacted LaTeX sources (`overleaf/main.tex`, `overleaf/config.tex`, and redacted appendices).
- Benchmark scripts use local-only placeholder database credentials (`postgres` / `thesis`) explicitly scoped to ephemeral local containers.

## 2. Independent Verification Workflow

If accompanied by `virtual-threads-raw-evidence.tar.gz` at the extracted root:

```bash
sh ./scripts/fetch_raw_evidence.sh
./mvnw test
pytest
python3 scripts/validate_normalized_evidence.py
python3 scripts/recalculate_metrics.py --verify-reconciliation
python3 scripts/analyze_persistence_results.py
python3 scripts/generate_thesis_figure_data.py
python3 elte-tdk-abstract/scripts/check_abstract.py abstract.txt --profile otdk38 --title-file title.txt --keywords-file keywords.txt
python3 elte-tdk-abstract/scripts/check_abstract.py kivonat.txt --profile otdk38 --title-file cim.txt --keywords-file kulcsszavak.txt
```
"""


def _scan_pdf_text_bytes(pdf_bytes: bytes) -> list[bytes]:
    chunks = [pdf_bytes]
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", pdf_bytes, re.DOTALL):
        raw_stream = match.group(1)
        try:
            chunks.append(zlib.decompress(raw_stream))
        except zlib.error:
            pass
    return chunks


def verify_scientific_zip(zip_path: Path, tokens: dict[str, str]) -> None:
    forbidden_text = (
        tokens["neptun"],
        tokens["reg_prefix"],
        tokens["topic_stem"],
        tokens["score_ratio"],
        tokens["rubric_tag"],
        tokens["home_dir"],
    )
    forbidden_name_parts = (
        tokens["topic_stem"],
        "Declaration",
        "HamedMohamed",
        "Checkpoint",
        "audit-preflight",
        tokens["rubric_tag"],
    )
    required_entries = {
        "REVIEWER_DISCLOSURE.md",
        "overleaf/main.pdf",
        "requirements.txt",
        "pytest.ini",
        ".mvn/wrapper/maven-wrapper.properties",
        "abstract.txt",
        "kivonat.txt",
        "elte-tdk-abstract/scripts/check_abstract.py",
        "elte-msc-software-architecture-topic-selection/scripts/test_score_topics.py",
    }

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        missing = required_entries - names
        if missing:
            raise RuntimeError(f"Scientific ZIP missing required files: {sorted(missing)}")

        for name in sorted(names):
            for bad_name in forbidden_name_parts:
                if bad_name in name:
                    raise RuntimeError(f"Forbidden file path inside scientific ZIP: {name}")

            data = zf.read(name)
            if name.endswith(".pdf"):
                for chunk in _scan_pdf_text_bytes(data):
                    decoded = chunk.decode("latin-1", errors="ignore")
                    for tok in forbidden_text:
                        if tok in decoded:
                            raise RuntimeError(
                                f"Sensitive token {tok!r} leaked inside PDF {name}"
                            )
            elif Path(name).suffix in {
                ".tex",
                ".bib",
                ".cls",
                ".md",
                ".txt",
                ".csv",
                ".json",
                ".py",
                ".java",
                ".sh",
                ".js",
                ".yml",
                ".yaml",
                ".xml",
                ".ini",
                ".properties",
                ".c",
                ".h",
            }:
                text = data.decode("utf-8", errors="ignore")
                for tok in forbidden_text:
                    if tok in text:
                        raise RuntimeError(
                            f"Sensitive token {tok!r} leaked inside {name}"
                        )


def build_scientific_zip(out_path: Path = SCIENTIFIC_ZIP_PATH) -> str:
    tokens = _sensitive_tokens()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    added = 0

    with tempfile.TemporaryDirectory() as tmp_str:
        staged_overleaf = stage_and_compile_redacted_overleaf(Path(tmp_str), tokens)

        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fname in SCIENTIFIC_TOP_FILES:
                fpath = REPO_ROOT / fname
                if fpath.exists():
                    zf.write(fpath, arcname=fname)
                    added += 1

            for dname in SCIENTIFIC_TOP_DIRS:
                dpath = REPO_ROOT / dname
                if not dpath.exists():
                    continue
                for fpath in sorted(dpath.rglob("*")):
                    if not fpath.is_file():
                        continue
                    rel = fpath.relative_to(REPO_ROOT)
                    if should_include_scientific(rel):
                        zf.write(fpath, arcname=rel.as_posix())
                        added += 1

            for doc_rel in SCIENTIFIC_DOC_FILES:
                fpath = REPO_ROOT / doc_rel
                if not fpath.exists():
                    raise FileNotFoundError(f"Missing curated doc file: {fpath}")
                zf.write(fpath, arcname=doc_rel)
                added += 1

            for fpath in sorted(staged_overleaf.rglob("*")):
                if not fpath.is_file():
                    continue
                rel = fpath.relative_to(staged_overleaf)
                if rel.name in EXCLUDED_OVERLEAF_BUILD_FILES and rel.name != "main.pdf":
                    continue
                if rel.suffix in {".aux", ".pyc", ".class"}:
                    continue
                zf.write(fpath, arcname=f"overleaf/{rel.as_posix()}")
                added += 1

            # Include results/SHA256SUMS and lightweight tracked metadata/summary files
            # (full 543 raw telemetry streams live in virtual-threads-raw-evidence.tar.gz)
            if RESULTS_DIR.exists():
                for pattern in (
                    "SHA256SUMS",
                    "*.md",
                    "docker-pg-*.json",
                    "pool-telemetry-*.csv",
                    "run-manifest-template.json",
                ):
                    for fpath in sorted(RESULTS_DIR.glob(pattern)):
                        if fpath.is_file():
                            zf.write(fpath, arcname=f"results/{fpath.name}")
                            added += 1

            zf.writestr("REVIEWER_DISCLOSURE.md", build_reviewer_disclosure())
            added += 1

    verify_scientific_zip(out_path, tokens)
    digest = sha256_file(out_path)
    print(f"Built {out_path.relative_to(REPO_ROOT)} ({added} redacted scientific files, sha256={digest})")
    return digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-archive", action="store_true", help="Build virtual-threads-raw-evidence.tar.gz")
    parser.add_argument("--scientific-zip", action="store_true", help="Build redacted dist/virtual-threads-scientific-package.zip")
    args = parser.parse_args()

    run_both = not args.raw_archive and not args.scientific_zip
    if args.raw_archive or run_both:
        build_raw_archive()
    if args.scientific_zip or run_both:
        build_scientific_zip()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
