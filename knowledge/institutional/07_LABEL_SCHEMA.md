# Annotation schema for training and evaluation

Use JSONL or a relational table. Each labeled segment should preserve its source and exact location.

```json
{
  "segment_id": "unique-id",
  "source_id": "DPR-RISALAH-2022",
  "institution": "DPR RI",
  "forum_type": "rapat_kerja",
  "document_type": "risalah",
  "document_status": "signed_or_published",
  "section_type": "kesimpulan",
  "speech_act": "request",
  "text": "Komisi ... meminta ...",
  "speaker_or_actor": "Komisi V DPR RI",
  "target_actor": "Kementerian PUPR",
  "action_verb": "meminta",
  "action_object": "menindaklanjuti rekomendasi BPK",
  "evidence_type": ["official_audit_report", "meeting_record"],
  "evidence_strength": "documented_in_source",
  "certainty": "high_for_what_the_minutes_record",
  "authority_level": "legislative_oversight_conclusion",
  "legal_basis": ["PerDPR 1/2020 as amended"],
  "deadline": null,
  "follow_up_required": true,
  "confidentiality": "public",
  "page": 63,
  "source_url": "https://...",
  "synthetic": false
}
```

## Controlled labels

- `section_type`: identity, agenda, pokok_pembahasan, party_statement, verified_fact, evidence, analysis, finding, opinion, conclusion, decision, recommendation, suggestion, instruction, follow_up, executive_summary, closing.
- `speech_act`: records, alleges, explains, asks, requests, encourages, recommends, agrees, decides, orders, requires, reports, analyzes.
- `certainty`: verified, corroborated, attributed_statement, disputed, preliminary, unknown, contradicted.
- `authority_level`: binding_norm, formal_decision, institutional_conclusion, advisory_recommendation, nonbinding_suggestion, party_statement, analyst_opinion, synthetic_example.
- `evidence_strength`: primary_document, multiple_sources, single_source, uncorroborated_statement, no_evidence.
- `document_status`: draft, discussed, agreed_in_meeting, approved, signed, published, superseded, unknown.

## Quality labels

Score each generated answer 0–2 for: factual grounding, attribution accuracy, legal-source accuracy, authority discipline, conclusion logic, recommendation actionability, uncertainty handling, citation precision, EYD/style, and confidentiality.
