"""Tests for the clean-checkout and clone-correctness probe."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml

from publication.clean_checkout import (
    HISTORICAL_RELEASE_PDF_LEDGER_PATH,
    IMMUTABLE_RELEASE_PDFS,
    RELEASE_ASSET_BASE_URL,
    RELEASE_ASSET_FETCH_SCRIPT,
    RELEASE_ASSET_MANIFEST_PATH,
    REQUIRED_TRACKED_PATHS,
    TODO_TRACKED_PATHS,
    historical_release_pdf_findings,
    inspect_clean_checkout,
    release_asset_manifest_findings,
)
from publication.identifiers import manuscript_pdf_filename
from publication.metadata import write_metadata

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
_HERMETIC_GIT = ("git", "-c", "core.fsmonitor=false", "-c", "core.untrackedcache=false")
GENERATED_METADATA_PATHS = ("CITATION.cff", ".zenodo.json", "codemeta.json")


def test_validation_receipt_chain_is_required_for_clean_checkout() -> None:
    """Keep final-hydration evidence present in every clone-correct candidate."""
    assert {
        "LICENSE",
        "src/publication/validation_receipt.py",
        "scripts/validate_test_coverage.py",
        "tests/test_validation_receipt.py",
        "output/data/analysis_execution.json",
        "output/data/test_coverage_receipt.json",
        "src/fedference_cli/README.md",
        "src/fedference_cli/_commands.py",
        "src/fedference_cli/_parser.py",
        "src/fedference_cli/_support.py",
    } <= set(REQUIRED_TRACKED_PATHS)


def test_visual_contract_chain_is_required_for_clean_checkout() -> None:
    required = {
        "src/analysis/artifacts.py",
        "src/analysis/figure_exact_values.py",
        "src/analysis/visual_contracts.py",
        "src/figures/application_integrity_flow.py",
        "src/figures/evidence_replication_map.py",
        "src/figures/source_render_provenance.py",
        "output/figures/application_integrity_flow.png",
        "output/figures/application_integrity_flow.pdf",
        "output/figures/evidence_replication_map.png",
        "output/figures/evidence_replication_map.pdf",
        "output/figures/source_render_provenance.png",
        "output/figures/source_render_provenance.pdf",
        "output/figures/figure_exact_values.json",
        "output/figures/figure_exact_values.md",
        "output/reports/application_integrity_flow.json",
        "output/reports/evidence_replication_map.json",
        "output/reports/sensitivity.json",
        "output/reports/source_render_provenance.json",
    }
    assert required <= set(REQUIRED_TRACKED_PATHS)


def test_every_source_owned_todo_page_is_required_for_clean_checkout() -> None:
    todo_pages = {
        path.relative_to(_PROJECT_ROOT).as_posix()
        for path in (_PROJECT_ROOT / "docs" / "todo").glob("*.md")
    }
    assert todo_pages == set(TODO_TRACKED_PATHS)
    assert todo_pages <= set(REQUIRED_TRACKED_PATHS)


def test_immutable_release_pdfs_are_release_assets_not_tracked_files() -> None:
    assert IMMUTABLE_RELEASE_PDFS == (
        "Active_Fedference_Research_Manuscript_v0.1.0_Zenodo_10.5281-zenodo.21864004.pdf",
        "Active_Fedference_Research_Manuscript_v1.0.1_Zenodo_10.5281-zenodo.21919307.pdf",
        "Active_Fedference_Research_Manuscript_v1.0.2_Zenodo_10.5281-zenodo.21934992.pdf",
        "Active_Fedference_Research_Manuscript_v1.0.3_Zenodo_10.5281-zenodo.21969756.pdf",
        "Active_Fedference_Research_Manuscript_v1.0.4_Zenodo_10.5281-zenodo.21972644.pdf",
        "Active_Fedference_Research_Manuscript_v1.1.0_Zenodo_10.5281-zenodo.22149133.pdf",
    )
    assert not set(IMMUTABLE_RELEASE_PDFS) & set(REQUIRED_TRACKED_PATHS)
    assert HISTORICAL_RELEASE_PDF_LEDGER_PATH in REQUIRED_TRACKED_PATHS
    assert RELEASE_ASSET_MANIFEST_PATH in REQUIRED_TRACKED_PATHS
    assert RELEASE_ASSET_FETCH_SCRIPT in REQUIRED_TRACKED_PATHS


def test_real_release_asset_manifest_matches_the_sealed_ledger() -> None:
    assert release_asset_manifest_findings(_PROJECT_ROOT) == ()


def test_fetch_script_downloads_from_the_manifest_release_tag() -> None:
    script = (_PROJECT_ROOT / RELEASE_ASSET_FETCH_SCRIPT).read_text(encoding="utf-8")
    assert f"base={RELEASE_ASSET_BASE_URL}" in script
    assert RELEASE_ASSET_MANIFEST_PATH in script
    assert "sha256sum -c" in script


def test_immutable_release_pdfs_are_gitignored_and_untracked() -> None:
    tracked = subprocess.run(
        ["git", "-C", str(_PROJECT_ROOT), "ls-files", "--", *IMMUTABLE_RELEASE_PDFS],
        check=True, capture_output=True, text=True,
    ).stdout
    assert tracked == ""
    ignored = subprocess.run(
        ["git", "-C", str(_PROJECT_ROOT), "check-ignore", "--no-index", *IMMUTABLE_RELEASE_PDFS],
        check=True, capture_output=True, text=True,
    ).stdout.splitlines()
    assert ignored == list(IMMUTABLE_RELEASE_PDFS)


def test_release_asset_manifest_rejects_a_digest_that_disagrees_with_the_ledger(
    tmp_path: Path,
) -> None:
    _write_historical_pdf_fixtures(tmp_path)
    ledger = json.loads((tmp_path / HISTORICAL_RELEASE_PDF_LEDGER_PATH).read_text())["sha256"]
    rows = ["asset\tbytes\tsha256\tpath"]
    rows += [f"{name}\t1\t{digest}\t{name}" for name, digest in ledger.items()]
    manifest = tmp_path / RELEASE_ASSET_MANIFEST_PATH
    manifest.write_text("\n".join(rows) + "\n", encoding="utf-8")
    assert release_asset_manifest_findings(tmp_path) == ()
    rows[1] = rows[1].replace(ledger[IMMUTABLE_RELEASE_PDFS[0]], "0" * 64)
    manifest.write_text("\n".join(rows) + "\n", encoding="utf-8")
    findings = release_asset_manifest_findings(tmp_path)
    assert any("disagrees with the ledger" in item for item in findings)


def test_real_historical_release_pdf_ledger_matches_all_shipped_bytes() -> None:
    assert historical_release_pdf_findings(_PROJECT_ROOT) == ()


def _write_historical_pdf_fixtures(root: Path) -> None:
    digests: dict[str, str] = {}
    for filename in IMMUTABLE_RELEASE_PDFS:
        payload = f"historical release PDF fixture: {filename}\n".encode()
        (root / filename).write_bytes(payload)
        digests[filename] = hashlib.sha256(payload).hexdigest()
    ledger_path = root / HISTORICAL_RELEASE_PDF_LEDGER_PATH
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(
        json.dumps({"schema_version": "1.0", "sha256": digests}, indent=2, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )


def _init_clean_repo(root: Path) -> None:
    subprocess.run([*_HERMETIC_GIT, "init", "-q", str(root)], check=True, capture_output=True, text=True)
    for relative in REQUIRED_TRACKED_PATHS:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("tracked\n", encoding="utf-8")
    _write_historical_pdf_fixtures(root)
    (root / "docs" / "manuscript" / "config.yaml").write_text(
        yaml.safe_dump(
            {
                "paper": {"title": "Fixture paper", "version": "0.0.0.dev0"},
                "authors": [
                    {
                        "name": "Ada Lovelace",
                        "orcid": "0000-0000-0000-0001",
                        "affiliation": "Analytical Engine Society",
                    }
                ],
                "publication": {
                    "doi": "",
                    "doi_status": "(forthcoming)",
                    "date_released": None,
                    "software_name": "Clean-checkout fixture",
                    "github_repository": "https://example.invalid/repository",
                    "date_created": "2026-08-01",
                    "abstract": "Fixture abstract.",
                    "description": "Fixture description.",
                },
                "metadata": {"license": "MIT"},
            }
        ),
        encoding="utf-8",
    )
    (root / "pyproject.toml").write_text(
        '[project]\nname = "active-fedference"\nversion = "0.0.0.dev0"\n'
        "[project.urls]\n",
        encoding="utf-8",
    )
    (root / "uv.lock").write_text(
        "version = 1\n"
        "[[package]]\n"
        'name = "active-fedference"\n'
        'version = "0.0.0.dev0"\n'
        'source = { editable = "." }\n',
        encoding="utf-8",
    )
    write_metadata(root)
    subprocess.run([*_HERMETIC_GIT, "-C", str(root), "add", "."], check=True, capture_output=True, text=True)
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(root),
            "commit",
            "-qm",
            "initial",
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def _commit_publication_identity(
    root: Path,
    *,
    version: str,
    doi: str,
    date_released: str | None,
    doi_status: str | None = None,
) -> None:
    """Install and commit the minimum lifecycle sources for the checkout probe."""
    config_path = root / "docs" / "manuscript" / "config.yaml"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["paper"]["version"] = version
    config["paper"]["date"] = date_released or ""
    publication = config["publication"]
    publication["doi"] = doi
    publication["date_released"] = date_released
    publication.pop("doi_status", None)
    if doi_status is not None:
        publication["doi_status"] = doi_status
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    final_doi_url = (
        f'DOI = "https://doi.org/{doi}"\n'
        if ".dev" not in version and doi
        else ""
    )
    (root / "pyproject.toml").write_text(
        f'[project]\nname = "active-fedference"\nversion = "{version}"\n'
        "[project.urls]\n"
        f"{final_doi_url}",
        encoding="utf-8",
    )
    (root / "uv.lock").write_text(
        "version = 1\n"
        "[[package]]\n"
        'name = "active-fedference"\n'
        f'version = "{version}"\n'
        'source = { editable = "." }\n',
        encoding="utf-8",
    )
    try:
        write_metadata(root)
    except ValueError:
        # Invalid lifecycle cases deliberately retain the prior generated
        # bytes so the real checkout validator can report the source error.
        pass
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-C",
            str(root),
            "add",
            "docs/manuscript/config.yaml",
            "pyproject.toml",
            "uv.lock",
            *GENERATED_METADATA_PATHS,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(root),
            "commit",
            "-qm",
            "add publication identity",
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def test_clean_tracking_probe_passes_in_a_real_temporary_git_repo(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    report = inspect_clean_checkout(tmp_path, check_imports=False)
    assert report.ok
    assert report.tracked_files >= len(REQUIRED_TRACKED_PATHS)


def test_unreleased_checkout_does_not_require_a_version_pdf(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0.dev0",
        doi="",
        date_released=None,
        doi_status="(forthcoming)",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert report.ok


def test_development_checkout_rejects_placeholder_in_doi_field(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0.dev0",
        doi="(forthcoming)",
        date_released=None,
        doi_status="(forthcoming)",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("publication.doi to be the empty string" in item for item in report.findings)


def test_development_checkout_rejects_missing_doi_status(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0.dev0",
        doi="",
        date_released=None,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("doi_status to be exactly" in item for item in report.findings)


def test_development_checkout_rejects_a_deleted_immutable_release_pdf(
    tmp_path: Path,
) -> None:
    _init_clean_repo(tmp_path)
    removed = IMMUTABLE_RELEASE_PDFS[2]
    (tmp_path / removed).unlink()
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", "-u"],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "delete immutable release PDF",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any(removed in item for item in report.findings)


def test_development_checkout_rejects_mutated_immutable_release_pdf(
    tmp_path: Path,
) -> None:
    _init_clean_repo(tmp_path)
    mutated = IMMUTABLE_RELEASE_PDFS[-1]
    (tmp_path / mutated).write_bytes(b"substituted historical PDF bytes\n")
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", mutated],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "substitute immutable release PDF",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any(
        "historical release PDF SHA-256 mismatch" in item and mutated in item
        for item in report.findings
    )


def test_development_checkout_rejects_tampered_historical_pdf_ledger(
    tmp_path: Path,
) -> None:
    _init_clean_repo(tmp_path)
    ledger_path = tmp_path / HISTORICAL_RELEASE_PDF_LEDGER_PATH
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    target = IMMUTABLE_RELEASE_PDFS[1]
    ledger["sha256"][target] = "0" * 64
    ledger_path.write_text(json.dumps(ledger, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", HISTORICAL_RELEASE_PDF_LEDGER_PATH],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "tamper with historical PDF ledger",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any(
        "historical release PDF SHA-256 mismatch" in item and target in item
        for item in report.findings
    )


def test_checkout_requires_the_authoritative_identity_sources(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    config_path = tmp_path / "docs" / "manuscript" / "config.yaml"
    config_path.unlink()
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", "-u"],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "remove publication identity",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("docs/manuscript/config.yaml" in item for item in report.findings)


def test_released_checkout_requires_its_version_doi_pdf(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0",
        doi="10.5281/zenodo.12345",
        date_released="2026-08-25",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("Active_Fedference_Research_Manuscript_v1.1.0" in item for item in report.findings)


def test_released_checkout_accepts_its_sealed_untracked_historical_pdf(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    version = "1.1.0"
    doi = "10.5281/zenodo.22149133"
    historical_pdf = manuscript_pdf_filename(version, doi)
    exclude_path = tmp_path / ".git" / "info" / "exclude"
    exclude_path.parent.mkdir(parents=True, exist_ok=True)
    exclude_path.write_text(f"/{historical_pdf}\n", encoding="utf-8")
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "rm", "--cached", "--quiet", "--", historical_pdf],
        check=True,
        capture_output=True,
        text=True,
    )
    _commit_publication_identity(
        tmp_path,
        version=version,
        doi=doi,
        date_released="2026-09-20",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)
    assert report.ok, report.findings

    (tmp_path / historical_pdf).write_bytes(b"substituted historical PDF bytes\n")
    findings = inspect_clean_checkout(tmp_path, check_imports=False).findings
    assert len(findings) == 1
    assert findings[0].startswith(f"historical release PDF SHA-256 mismatch: {historical_pdf} ")


def test_released_checkout_accepts_new_exact_pdf_without_replacing_history(
    tmp_path: Path,
) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0",
        doi="10.5281/zenodo.12345",
        date_released="2026-08-25",
    )
    new_pdf = (
        "Active_Fedference_Research_Manuscript_v1.1.0_"
        "Zenodo_10.5281-zenodo.12345.pdf"
    )
    (tmp_path / new_pdf).write_bytes(b"new final release PDF fixture\n")
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", new_pdf],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "add exact final release PDF",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert report.ok
    assert all((tmp_path / name).is_file() for name in IMMUTABLE_RELEASE_PDFS)


def test_final_checkout_rejects_stale_development_doi_status(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0",
        doi="10.5281/zenodo.12345",
        date_released="2026-08-25",
        doi_status="(forthcoming)",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("must remove publication.doi_status" in item for item in report.findings)


def test_final_checkout_rejects_a_missing_doi_and_release_date(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0",
        doi="",
        date_released=None,
        doi_status="(forthcoming)",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("final release metadata requires" in item for item in report.findings)


def test_development_checkout_rejects_release_identity(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0.dev0",
        doi="10.5281/zenodo.12345",
        date_released="2026-08-25",
        doi_status="(forthcoming)",
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("development metadata" in item for item in report.findings)


def test_checkout_rejects_package_manuscript_version_drift(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    _commit_publication_identity(
        tmp_path,
        version="1.1.0.dev0",
        doi="",
        date_released=None,
        doi_status="(forthcoming)",
    )
    config_path = tmp_path / "docs" / "manuscript" / "config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["paper"]["version"] = "1.1.1.dev0"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", "docs/manuscript/config.yaml"],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "introduce identity drift",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = inspect_clean_checkout(tmp_path, check_imports=False)

    assert not report.ok
    assert any("paper.version must exactly match" in item for item in report.findings)


def test_dirty_checkout_is_reported(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    (tmp_path / "README.md").write_text("changed\n", encoding="utf-8")
    report = inspect_clean_checkout(tmp_path, check_imports=False)
    assert not report.ok
    assert any("worktree is dirty" in finding for finding in report.findings)


def test_missing_required_tracking_is_reported(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    (tmp_path / "src" / "publication" / "pipeline_freshness.py").unlink()
    subprocess.run(
        [*_HERMETIC_GIT, "-C", str(tmp_path), "add", "-u"],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [
            *_HERMETIC_GIT,
            "-c",
            "user.name=clean-checkout-test",
            "-c",
            "user.email=clean-checkout-test@example.invalid",
            "-C",
            str(tmp_path),
            "commit",
            "-qm",
            "remove",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    report = inspect_clean_checkout(tmp_path, check_imports=False)
    assert not report.ok
    assert any("pipeline_freshness.py" in finding for finding in report.findings)


def test_import_probe_failure_is_reported(tmp_path: Path) -> None:
    _init_clean_repo(tmp_path)
    report = inspect_clean_checkout(tmp_path, check_imports=True)
    assert not report.ok
    assert any("import probe failed" in finding for finding in report.findings)


def test_import_probe_does_not_accept_packages_from_inherited_pythonpath(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An incomplete candidate cannot borrow imports from a neighbouring checkout."""
    _init_clean_repo(tmp_path)
    external = tmp_path.parent / "external_packages"
    for package in ("analysis", "fedference", "figures", "publication"):
        path = external / package
        path.mkdir(parents=True, exist_ok=True)
        (path / "__init__.py").write_text("SOURCE = 'external'\n", encoding="utf-8")
    monkeypatch.setenv("PYTHONPATH", str(external))

    report = inspect_clean_checkout(tmp_path, check_imports=True)

    assert not report.ok
    assert any("package import probe failed" in finding for finding in report.findings)
