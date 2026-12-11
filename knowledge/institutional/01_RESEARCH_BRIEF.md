# Research Brief: Institutional Hearing and Committee Writing in Indonesia

**Version:** 0.1 | **Research snapshot:** 11 December 2026 | **Language:** Bahasa Indonesia

## Executive summary

A useful Indonesian institutional-writing RAG should not learn one generic “government style”. It should learn several document families and preserve the authority boundaries between them:

1. **Legislative hearing / RDP / RDPU:** meeting record and collective conclusions within the legislature's rules and oversight remit. Official DPR examples use numbered conclusions and operational verbs such as *memberikan apresiasi*, *meminta*, *menindaklanjuti*, *mempercepat*, and *meningkatkan koordinasi*.
2. **Administrative investigation / Ombudsman LHP:** evidence-led process that distinguishes complaint, parties' statements, documents, examination, legal analysis, opinion, findings, conclusion, and corrective action. This is not the same as a legislative hearing or a court judgment.
3. **Audit / internal oversight:** requires audit-specific standards, criteria, evidence sufficiency, findings, conclusions, and recommendations. Do not import audit language into an ordinary hearing unless the mandate and evidence support it.
4. **General official correspondence and reports:** governed by institution-specific tata naskah dinas and general archival/administrative standards.

The best initial corpus combines binding regulations, official procedures, authentic meeting minutes, public reports, and an editorial style guide. Label each source by authority and document type so the generator cannot treat an example as law.

## Method and source hierarchy

This starter research used targeted searches of official Indonesian government/legislative websites and JDIH records. Priority was given to primary sources. The source registry records official landing pages and direct PDF URLs where identified. Some raw PDFs could not be downloaded in this runtime, so the ZIP contains curated research notes plus a downloader script; download the official source files before treating the index as a complete corpus.

Use this hierarchy in retrieval and answer construction:

| Level | Source class | How the RAG may use it |
|---|---|---|
| A | Statutes and binding regulations in scope | Legal basis, procedure, authority, formal requirements |
| B | Official institutional standards/procedures | Document structure and workflow within that institution |
| C | Official minutes, LHPs, reports, conclusions, recommendations | Real-world language patterns and document structure; not automatically binding |
| D | Official explanatory pages and training material | Context and discovery; verify material claims against primary text |
| E | Secondary academic/practitioner literature | Context only; never override primary legal sources |

## Findings from representative sources

### A. DPR RI: risalah and hearing conclusions

The DPR JDIH lists Peraturan DPR RI No. 1/2020 on Tata Tertib as in force and records that it was amended by Peraturan DPR RI No. 1/2025. Therefore, a current DPR rules corpus must include both the base regulation and the amendment, preferably a consolidated text if the DPR publishes one.

An official DPR Committee V risalah dated 12 April 2022 provides a concrete pattern: it begins with meeting metadata (meeting type, nature, date, time, venue, chair, agenda, secretary, attendance and invitees), then records the proceedings, then captures the conclusions read by the chair. Four numbered conclusions include appreciation for an audit opinion, a request to follow up BPK recommendations and prevent recurrence, acceleration of post-disaster rehabilitation/reconstruction and cross-sector coordination, and sharpening program locations. The meeting's approval of the points is recorded.

**Writing lesson:** conclusions should name the institutional actor, target institution, requested action, and object. Use verbs that accurately reflect the forum's authority. “Komisi meminta” is not interchangeable with “Komisi memerintahkan” or “Pemerintah menetapkan”. Do not add deadlines or sanctions unless the record establishes them.

### B. Ombudsman: LHP and examination

Peraturan Ombudsman No. 58/2023 is the current procedural reference identified in this research for examination and resolution of reports; the JDIH BPK entry says it came into force on 29 December 2023 and replaced the 2017 procedure and its 2020 amendment.

A public Ombudsman internal document from 2019 (Peraturan Ombudsman No. 37/2019 on internal official-document procedures) includes a historical LHP structure: Pendahuluan; Uraian Laporan; Pemeriksaan; Pendapat; Kesimpulan. It describes the examination section as including document review and requests for information from the complainant, reported party, related parties, witnesses and experts, plus field examination/conciliation where relevant. The opinion section contains legal analysis, examination analysis and synthesis. The conclusion section includes findings, the form of maladministration and corrective action. The same document describes a Telaahan Staf structure: Persoalan; Praanggapan; Fakta yang Memengaruhi; Analisis; Kesimpulan; Saran.

**Important limitation:** the 2019 internal rule's current legal status was not verified. Use it as a historical format example only. For current Ombudsman procedure, retrieve and ingest Peraturan Ombudsman No. 58/2023 and check the current Ombudsman JDIH for any later amendments.

### C. General administrative and language standards

- Peraturan ANRI No. 5/2021 is the general guide for official-document types, structure, production, security, signatory authority and control.
- Permendagri No. 1/2023 is specific to local-government official documents; it should not be generalized to DPR or independent agencies.
- UU No. 30/2014 is a general administrative-government reference for authority and AUPB, subject to amendments and relevant court decisions.
- UU No. 37/2008 creates a special Ombudsman recommendation regime; it should not be treated as a universal rule for all committee recommendations.
- EYD V is the official language orthography reference.

## Functional distinctions: use with institutional context

| Term | Practical function | Drafting test |
|---|---|---|
| Pokok pembahasan | Organizes the issues discussed | Does it summarize the agenda and material themes without implying agreement? |
| Temuan | A fact or condition established through a stated method and evidence | What source, document, observation, or corroboration supports it? |
| Kesimpulan | A reasoned synthesis of the record/analysis | Does each conclusion follow from identified facts and analysis? |
| Keputusan | A formal resolution by an authorized body under its rules | Is the body competent, and is adoption/approval documented? |
| Rekomendasi | Proposed or required action, depending on the institution's legal regime | Who is addressed, what action, under what authority, and with what follow-up? |
| Saran | Advice or proposed option | Is it clearly advisory rather than an order? |
| Instruksi/perintah | Direction issued by an actor with authority | Is the issuer empowered to direct the recipient? |
| Tindak lanjut | Implementation or response after a finding/conclusion/recommendation | Who does what by when, and how is completion evidenced? |

These are operational distinctions for the RAG, not universal statutory definitions. Always retrieve the governing instrument for the institution and forum.

## Drafting architecture

For most evidence-led institutional outputs, use this chain:

**Issue → source/evidence → attributed statement → analysis against mandate/criteria → conclusion → recommendation/action → responsible actor → deadline/reporting mechanism.**

If a link is missing, mark it as missing rather than inventing it.

## Known gaps and next research tranche

1. Add 20–50 authentic documents from at least 3–5 institution families: DPR, selected DPRDs, Ombudsman, APIP/Inspektorat, BPK, ministries/agencies, and commissions/committees.
2. Add both open and closed/secret meeting examples only if disclosure is lawful; do not ingest confidential material into a shared system.
3. Obtain current consolidated Tata Tertib DPR text after the 2025 amendment.
4. Verify whether Peraturan Ombudsman 37/2019 remains in force or has been superseded.
5. Obtain current internal tata naskah dinas rules for the actual target institution; these often matter more than a generic style guide.
6. Include the complete legal text and page/article metadata for every legal proposition.

## Primary-source index

See `../sources/source_registry.csv` for machine-readable source metadata. Human-readable annotations and links are in `02_SOURCE_ANNOTATIONS.md`.
