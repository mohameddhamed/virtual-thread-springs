# ELTE TDK / 38th OTDK Abstract Verification Report

**Document:** Formal Quality & Compliance Audit for Conference Submission  
**Author / Candidate:** Hamed Mohamed (Neptun: `DG1EWF`)  
**Programme:** Computer Science MSc (Software Architecture Specialisation)  
**Institution:** Faculty of Informatics, Eötvös Loránd University (ELTE), Budapest, Hungary  
**Department:** Department of Programming Languages and Compilers  
**Supervisory Team:**  
- Internal Faculty Supervisor: Dr. habil. Tamás Kozsik (Associate Professor, Head of Department)  
- External Thesis Advisor / Research Supervisor: Gregory Reynolds Morse (`morse@inf.elte.hu`, Lecturer, ELTE)  
**Approved Topic / Supervision Reference:** Registered under `IK-ZVMSC_EN2_155` (Final Examination Record, 2026.10.27; approved Registrar topic form reconciliation noted as open admin gate)  
**Target Conferences:**  
1. **ELTE Faculty of Informatics Autumn TDK Conference 2026** (Registration Deadline: 16 November 2026; General Call Paper Deadline: 3 December 2026; Dual MSc/TDK deadline 1 December 2026 per programme route; Conference: 17 December 2026)  
2. **38th National Scientific Students' Associations Conference (OTDK)** Information and Communication Technology Section (Spring 2027)  
**Evaluation Date:** 29 November 2026 (Post-Audit Calibration)

---

## 1. Character Count and Structural Verification

The canonical text in [`abstract.txt`](abstract.txt) was verified using the official automated checking tool [`elte-tdk-abstract/scripts/check_abstract.py`](elte-tdk-abstract/scripts/check_abstract.py) against both the `count-only` profile and the dated `otdk38` national qualification profile.

### 1.1 Canonical English Abstract (`abstract.txt`)

* **Counting Convention:** Unicode code points; internal whitespace included; LF newlines; outer whitespace excluded.
* **Total Characters:** **1,986** (Compliant: satisfies national 38th OTDK 800–2,500 limit with a 514-character safety margin below the ceiling).
* **Unicode Normalization:** NFC valid (`unicode_nfc: true`)
* **Logical Paragraphs:** **4** (Four mandatory scientific components)
* **Per-Component Paragraph Lengths:**
  1. *Research Justification (Motivation):* **494 characters** (Required: $\ge 200$) — Pass
  2. *Methods:* **486 characters** (Required: $\ge 200$) — Pass
  3. *Student's Own Results:* **590 characters** (Required: $\ge 200$) — Pass
  4. *Main Conclusions:* **410 characters** (Required: $\ge 200$) — Pass
* **Validation Outcome:** **Passed (`passed: true`, 0 errors, 0 warnings)**

---

### 1.2 Companion Hungarian Abstract (`kivonat.txt`)

* **Total Characters:** **1,810** (Compliant: satisfies 800–2,500 range)
* **Unicode Normalization:** NFC valid (`unicode_nfc: true`)
* **Logical Paragraphs:** **4**
* **Per-Component Paragraph Lengths:**
  1. *Kutatási indoklás:* **444 characters** ($\ge 200$) — Pass
  2. *Módszertan:* **450 characters** ($\ge 200$) — Pass
  3. *A hallgató saját eredményei:* **551 characters** ($\ge 200$) — Pass
  4. *Főbb következtések:* **359 characters** ($\ge 200$) — Pass
* **Validation Outcome:** **Passed (`passed: true`, 0 errors)**

---

## 2. Title and Keywords Audit

The five keywords were audited for non-overlap with the title to comply with national submission regulations:

### 2.1 English Check
* **Title:** *Migrating Spring Boot MVC Systems to Java 21 Virtual Threads: Architecture, Risks, and Engineering Guidelines*
* **Keywords File:** [`keywords.txt`](keywords.txt)
  1. `Project Loom`
  2. `Thread Pinning`
  3. `Carrier Starvation`
  4. `Java Flight Recorder`
  5. `Connection Pooling`
* **Audit Result:** Exactly 5 distinct, highly relevant keywords. Zero token/phrase collisions with the paper title (`title_overlap_entry_numbers: []`).

### 2.2 Hungarian Check
* **Cím:** *Spring Boot MVC Rendszerek Migrációja Java 21 Virtuális Szálakra: Architektúra, Kockázatok és Mérnöki Irányelvek*
* **Kulcsszavak:** [`kulcsszavak.txt`](kulcsszavak.txt)
  1. `Project Loom`
  2. `Szálrögzítés`
  3. `Hordozó-kiéheztetés`
  4. `Java Flight Recorder`
  5. `Kapcsolatkészlet-méretezés`
* **Audit Result:** 5 distinct keywords, zero collisions with the Hungarian title.

---

## 3. Empirical Grounding & Ownership Verification

All claims in Paragraph 3 (*Student's Own Results*) are grounded in cryptographically verified physical benchmark executions (`docs/evidence-freeze/`):
- **Carrier Unpinning vs. Single-Server Serialization:** Replacing `synchronized` with `ReentrantLock` eliminated all qualifying JFR pinning events ($\ge 20\text{ ms}$, 108 to 0) while yielding similar hold-window throughput ($1.956$ vs. $1.967\text{ req/s}$; $176$ vs. $177$ completions) and wider trial-median sample dispersion ($s = 16.34$ vs. $0.82\text{ ms}$), demonstrating that unpinning does not bypass the single-server critical-section ceiling ($\mu = 2.0\text{ req/s}$).
- **POSIX JNI Carrier Occupation & JFR Blind Spot:** Blocking `nanosleep()` occupied the carrier thread in kernel wait with low process CPU ($1.06\%$ under Java 21.0.8) and 0 qualifying `jdk.VirtualThreadPinned` events across all 27 JNI runs.
- **Within-Campaign Persistence Scaling (Stratum 8):** Virtual threads unmount cleanly across database operations (0 qualifying pins), with throughput bounded by HikariCP pool capacity ($X \le K / E[T_{\text{lease}}]$; $K=1 \to 10$ scaled $3.27 \to 32.60\text{ req/s}$), shifting queues downstream.

---

## 4. Governance, Standards & Editorial Defaults

1. **Faculty vs. National Rules:** The current ELTE Autumn Faculty Call establishes a submission date of 16 November 2026, paper deadline of 3 December 2026, and presentation on 17 December 2026. Because the faculty call does not publish rigid font or character-counter constraints, the 38th OTDK ICT Section four-paragraph structure (800–2,500 characters, $\ge 200$ characters per section) is used as an editorial compatibility target.
2. **Language Policy:** The author is enrolled in the English-language Computer Science MSc programme (`IK-ZVMSC_EN2_155`). English is the official language of instruction, thesis authoring, and presentation eligibility under OTDK ICT Section rules. Both English and Hungarian submission packages are provided.
3. **AI Assistance Disclosure:** In compliance with Dean's Directive No. 1/2026 (Annex 3), AI tools were used strictly for prose drafting/polish, verification/figure scripts, test scaffolding, and editorial audits; zero empirical data, benchmark measurements, or theoretical deductions were generated by AI (see [`docs/declaration-ai-tools.md`](docs/declaration-ai-tools.md)).

---

## 5. Artifact Ledger

| Deliverable | Purpose | Path |
| :--- | :--- | :--- |
| **Submission Text** | Clean plain-text body for portal pasting | [`abstract.txt`](abstract.txt) |
| **Display Markdown** | Full public record with author/supervisor block | [`abstract.md`](abstract.md) |
| **Editable Document** | Word DOCX for form upload / archiving | [`abstract.docx`](abstract.docx) |
| **Printable PDF** | 1-page publication-quality A4 document | [`abstract.pdf`](abstract.pdf) |
| **Keywords List** | 5 distinct keywords absent from title | [`keywords.txt`](keywords.txt) |
| **Title Record** | Canonical paper title | [`title.txt`](title.txt) |
| **Hungarian Submission**| Clean Hungarian plain-text body | [`kivonat.txt`](kivonat.txt) |
| **Hungarian Display** | Full Hungarian public markdown | [`kivonat.md`](kivonat.md) |
| **Hungarian DOCX** | Word DOCX Hungarian kivonat | [`kivonat.docx`](kivonat.docx) |
| **Hungarian PDF** | 1-page publication-quality Hungarian PDF | [`kivonat.pdf`](kivonat.pdf) |
| **Compliance Audit** | Verification report & script metrics | [`abstract-checks.md`](abstract-checks.md) |
