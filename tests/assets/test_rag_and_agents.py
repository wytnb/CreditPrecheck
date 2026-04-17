from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = ROOT / "rag" / "knowledge"
AGENTS_DIR = ROOT / "dify" / "agents"
MANIFEST_PATH = KNOWLEDGE_DIR / "knowledge_manifest.json"

EXPECTED_DOCS = {
    "CPOL-001": {
        "path": "rag/knowledge/credit-policies.md",
        "title": "授信政策总则",
        "tags": ["credit-policy", "approval", "risk-control"],
    },
    "RULE-001": {
        "path": "rag/knowledge/approval-rules.md",
        "title": "审批规则库",
        "tags": ["approval-rules", "reason-codes", "decision-engine"],
    },
    "FRAUD-001": {
        "path": "rag/knowledge/fraud-cases.md",
        "title": "欺诈案例库",
        "tags": ["fraud-cases", "duplicate-financing", "signature-fraud"],
    },
    "CLAUSE-001": {
        "path": "rag/knowledge/contract-clauses.md",
        "title": "合同条款库",
        "tags": ["contract-clauses", "assignment", "payment-terms"],
    },
}

EXPECTED_AGENT_FILES = [
    "01_document_parser_agent.yml",
    "02_authenticity_verification_agent.yml",
    "03_risk_rule_agent.yml",
    "04_credit_recommendation_agent.yml",
    "05_compliance_audit_agent.yml",
]

EXPECTED_SHARED_INPUT = ["application", "external_snapshots", "knowledge_context"]
EXPECTED_SHARED_OUTPUT = ["summary", "risk_flags", "evidence_refs", "handoff_payload"]


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_front_matter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} must start with YAML front matter"
    _, front_matter, _ = text.split("---\n", 2)
    return yaml.safe_load(front_matter)


def test_knowledge_manifest_matches_documents():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    assert isinstance(manifest, list)
    assert {item["doc_id"] for item in manifest} == set(EXPECTED_DOCS)

    for item in manifest:
        expected = EXPECTED_DOCS[item["doc_id"]]
        assert item["path"] == expected["path"]
        assert item["title"] == expected["title"]
        assert item["tags"] == expected["tags"]
        assert isinstance(item["summary"], str) and item["summary"].strip()
        assert (ROOT / item["path"]).exists()


def test_knowledge_documents_have_required_front_matter():
    for doc_id, expected in EXPECTED_DOCS.items():
        doc_path = ROOT / expected["path"]
        meta = load_front_matter(doc_path)
        assert meta["doc_id"] == doc_id
        assert meta["title"] == expected["title"]
        assert meta["tags"] == expected["tags"]
        assert meta["collection"]


def test_chunk_lists_reference_valid_documents():
    chunk_files = sorted(KNOWLEDGE_DIR.glob("*.chunks.yml"))
    assert len(chunk_files) == 4

    for chunk_file in chunk_files:
        manifest = load_yaml(chunk_file)
        source_doc_id = manifest["source_doc_id"]
        assert source_doc_id in EXPECTED_DOCS
        assert manifest["source_path"] == EXPECTED_DOCS[source_doc_id]["path"]
        chunks = manifest["chunks"]
        assert isinstance(chunks, list) and chunks

        for chunk in chunks:
            assert chunk["chunk_id"].startswith(source_doc_id)
            assert isinstance(chunk["heading"], str) and chunk["heading"].strip()
            assert isinstance(chunk["summary"], str) and chunk["summary"].strip()
            assert isinstance(chunk["tags"], list) and chunk["tags"]
            assert isinstance(chunk["evidence_focus"], str) and chunk["evidence_focus"].strip()


def test_agent_yaml_inventory_is_stable():
    agent_files = sorted(path.name for path in AGENTS_DIR.glob("*.yml"))
    assert agent_files == EXPECTED_AGENT_FILES


def test_agent_yaml_structure_and_shared_contract():
    allowed_roles = {
        "document_parser",
        "authenticity_verification",
        "risk_rule",
        "credit_recommendation",
        "compliance_audit",
    }

    for agent_file in EXPECTED_AGENT_FILES:
        manifest = load_yaml(AGENTS_DIR / agent_file)
        assert manifest["schema_version"] == 1
        assert manifest["role"] in allowed_roles
        assert isinstance(manifest["agent_id"], str) and manifest["agent_id"].strip()
        assert isinstance(manifest["display_name"], str) and manifest["display_name"].strip()
        assert manifest["shared_contract"]["input"] == EXPECTED_SHARED_INPUT
        assert manifest["shared_contract"]["output"] == EXPECTED_SHARED_OUTPUT
        assert manifest["knowledge_manifest"] == "../../rag/knowledge/knowledge_manifest.json"
        assert isinstance(manifest["knowledge_refs"], list) and manifest["knowledge_refs"]

        output_schema = manifest["output_schema"]
        assert output_schema["type"] == "object"
        assert output_schema["required"] == EXPECTED_SHARED_OUTPUT

        for ref in manifest["knowledge_refs"]:
            assert ref["doc_id"] in EXPECTED_DOCS
            assert ref["path"] == EXPECTED_DOCS[ref["doc_id"]]["path"]

        handoff = manifest["handoff"]
        if manifest["agent_id"] == "compliance_audit_agent":
            assert handoff["next_agent"] is None
        else:
            assert isinstance(handoff["next_agent"], str) and handoff["next_agent"].endswith("_agent")
        assert isinstance(handoff["payload_fields"], list) and handoff["payload_fields"]

