"""Structure and credential validation tests for jungroup-platform-ops POC."""

import os, re, glob, json
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_FILES = [
    "README.md", ".gitignore",
    ".github/workflows/ci-pipeline.yml",
    ".github/workflows/dr-failover.yml",
    "argocd/apps/platform-services.yaml",
    "observability/otel-collector.yaml",
]

CREDENTIAL_PATTERNS = [
    r'(?i)(password|passwd|secret|api_key)\s*=\s*["\'][^"\']{6,}["\']',
    r'AKIA[0-9A-Z]{16}',
    r'ghp_[0-9a-zA-Z]{36}',
]

@pytest.mark.parametrize("rel_path", REQUIRED_FILES)
def test_required_file_exists(rel_path):
    assert os.path.isfile(os.path.join(ROOT, rel_path)), f"Missing: {rel_path}"

def _all_source_files():
    files = []
    for ext in [".yml", ".yaml", ".py", ".go"]:
        files.extend(glob.glob(os.path.join(ROOT, "**", f"*{ext}"), recursive=True))
    return files

@pytest.mark.parametrize("filepath", _all_source_files())
def test_no_credentials_in_source(filepath):
    with open(filepath, encoding="utf-8", errors="ignore") as f:
        content = f.read()
    for pat in CREDENTIAL_PATTERNS:
        assert not re.findall(pat, content), f"Credential pattern in {os.path.relpath(filepath, ROOT)}"

def test_otel_collector_has_otlp_receiver():
    path = os.path.join(ROOT, "observability", "otel-collector.yaml")
    with open(path) as f:
        content = f.read()
    assert "otlp" in content
    assert "4317" in content

def test_argocd_applicationset_has_matrix_generator():
    path = os.path.join(ROOT, "argocd", "apps", "platform-services.yaml")
    with open(path) as f:
        content = f.read()
    assert "matrix" in content
    assert "ApplicationSet" in content

def test_dr_workflow_has_route53_step():
    path = os.path.join(ROOT, ".github", "workflows", "dr-failover.yml")
    with open(path) as f:
        content = f.read()
    assert "route53" in content.lower()
    assert "rds" in content.lower()

def test_ci_pipeline_has_trivy_scan():
    path = os.path.join(ROOT, ".github", "workflows", "ci-pipeline.yml")
    with open(path) as f:
        content = f.read()
    assert "trivy" in content.lower()
