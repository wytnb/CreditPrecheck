from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List

from .config import RAG_DIR
from .domain import ContractClauseCheck, EvidenceRef


@dataclass
class KnowledgeDocument:
    doc_id: str
    path: str
    title: str
    tags: List[str]
    summary: str


class KnowledgeBase:
    def __init__(self, documents: List[KnowledgeDocument]) -> None:
        self.documents = documents

    @classmethod
    def load(cls, manifest_path: Path | None = None) -> "KnowledgeBase":
        path = manifest_path or (RAG_DIR / "knowledge_manifest.json")
        if not path.exists():
            return cls([])
        data = json.loads(path.read_text(encoding="utf-8"))
        docs = [
            KnowledgeDocument(
                doc_id=item["doc_id"],
                path=item["path"],
                title=item["title"],
                tags=list(item.get("tags", [])),
                summary=item.get("summary", ""),
            )
            for item in data
        ]
        return cls(docs)

    def citations_for(
        self,
        reason_codes: Iterable[str],
        contract_check: ContractClauseCheck | None = None,
    ) -> List[EvidenceRef]:
        wanted: set[str] = set()
        for reason_code in reason_codes:
            normalized = reason_code.lower()
            if "contract" in normalized:
                wanted.add("contract-clauses")
            if "blacklist" in normalized or "fraud" in normalized:
                wanted.add("fraud-cases")
            if "approval" in normalized or "review" in normalized or "policy" in normalized:
                wanted.add("credit-policy")
            if "receivable" in normalized or "order" in normalized:
                wanted.add("approval-rules")

        if contract_check and not contract_check.assignment_allowed:
            wanted.add("contract-clauses")

        citations: List[EvidenceRef] = []
        for document in self.documents:
            if wanted.intersection(document.tags):
                citations.append(
                    EvidenceRef(
                        source_type="rag_document",
                        source_id=document.doc_id,
                        summary=document.title,
                        excerpt=document.summary,
                    )
                )
        return citations

    def list_documents(self) -> List[Dict[str, object]]:
        return [
            {
                "doc_id": document.doc_id,
                "path": document.path,
                "title": document.title,
                "tags": document.tags,
                "summary": document.summary,
            }
            for document in self.documents
        ]
