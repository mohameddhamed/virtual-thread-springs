# Student-Result Statement / Hallgatói Eredménykimutatás

**Governing Call & Regulations:**
- 38th National Scientific Students' Associations Conference (OTDK) Information and Communication Technology Section
- ELTE IK TDK Conference (IT Science Section 2026)
- ELTE IK MSc Thesis Evaluation Standards & Dean's Directive 1/2026

---

### Student and Document Metadata

* **Author / Candidate:** Hamed Mohamed
* **Neptun Code:** `DG1EWF`
* **Academic Programme:** Computer Science MSc — Software Architecture Specialization
* **Document Title:** *Migrating Spring Boot MVC Systems to Java 21 Virtual Threads: Architecture, Risks, and Engineering Guidelines*
* **Registration Identifier:** `IK-ZVMSC_EN2_155` (2026.10.27)
* **Supervisory Team:**
  * **Internal Faculty Supervisor:** Dr. habil. Tamás Kozsik (Associate Professor, Head of Department of Programming Languages and Compilers, ELTE)
  * **External Thesis Advisor:** Gregory Reynolds Morse (`morse@inf.elte.hu`, Lecturer and MSc in Computer Science, ELTE)
* **Final Examination Subjects:** *Project Management*, *Advanced Java programming*, *Scalable enterprise applications*
* **Submission Date / Term:** Autumn Semester 2026/2027

---

## 1. Magyar Nyelvű Hallgatói Eredménykimutatás (Official Hungarian Statement)

> **Karakterszám-ellenőrzés:** 2 919 karakter (szóközökkel együtt; 2 530 karakter szóközök nélkül; megfelel a 2 000–4 000 karakteres terjedelemnek).

A dolgozat szerzője, Hamed Mohamed (DG1EWF), az ELTE Informatikai Kar okleveles informatikus (MSc) szakos hallgatója kijelenti, hogy a kísérleti tervezés, a Spring Boot 3.5.12 MVC mérőkörnyezet és natív C könyvtár megvalósítása, a mérések végrehajtása, valamint a tudományos következtetések és műszaki értelmezések saját önálló munkájának eredményei, Dr. habil. Kozsik Tamás belső témavezető és Gregory Reynolds Morse külső konzulens szakmai irányítása mellett.

A hallgató önálló műszaki és empirikus eredményei:

1. Mérőkörnyezet és tesztrendszer megvalósítása: A hallgató megtervezte és implementálta a Spring Boot 3.5.12 MVC alkalmazást (Tomcat 10.1.52, HikariCP 6.3.3, ThreadLocal tisztítás és libnativeblocking.dylib natív C könyvtár), 13/13 JUnit 5 konkurencia- és hibakezelési integrációs teszttel.

2. 125 fizikai mérés végrehajtása és nyolcrétegű katalogizálás: A hallgató 125 zárt hurkú k6 mérést hajtott végre nyolc elkülönített rétegben, 543 helyi nyers állományt (~1,05 GB: k6 JSON, JFR, OS/pool telemetria) SHA-256 ellenőrzéssel archiválva.

3. Kétablakos tartási protokoll és a sorosítási korlát vizsgálata: A hallgató kétablakos (teljes megfigyelt tartam vs. 30 s állandó terhelésű tartási ablak) elemzést vezetett be. Java 21.0.8 alatt a synchronized ReentrantLock-ra cserélése 108-ról 0-ra csökkentette a küszöbérték feletti (>= 20 ms) JFR rögzítéseket, miközben az átvitel hasonló maradt (1.956 vs. 1.967 req/s; 176 vs. 177 kérés; soros korlát mu = 2.0 req/s), a három medián mintaszórása s = 16.34 vs. 0.82 ms volt.

4. OpenJDK jdk-21.0.8-ga forráskód-vizsgálat: A hallgató elemezte a HotSpot continuationFreezeThaw.cpp, VirtualThread.java és AbstractQueuedSynchronizer.java forrásfájljait, valamint az OpenJDK 24.0.2 (JEP 491) monitor-változását.

5. JNI hordozó-foglalás és JFR-korlátok feltárása: Mérésekkel igazolta, hogy a POSIX nanosleep() hívások 1.97 req/s átvitelt és 1.06% folyamat-CPU-t eredményeznek Java 21.0.8 alatt, miközben az aktív JFR 0 küszöbérték feletti eseményt rögzít mind a 27 JNI-mérésben.

6. Kampányon belüli HikariCP-skálázás (Stratum 8): A hallgató megtervezte a kapcsolattartásos OrderService kezelést; a Stratum 8 mérésekben 0 küszöbérték feletti JFR esemény mellett a K=1->10 bővítés 3.27-ről 32.60 req/s-ra nőtt (p50: 14 898.6 -> 1 431.2 ms) a Little-féle korláton (X <= K / E[T_lease]) belül.

7. Háromszintű Taxonómia és feltételes migrációs keretrendszer: A hallgató öt verzió- és terhelésfüggő szabályt, négy refaktorálási mintát és egy döntési mátrixot dolgozott ki az esettanulmány korlátai között.

A Dékáni Utasítás 1/2026 előírásai szerint a hallgató az Annex 3 nyilatkozatban tételesen feltüntette az MI-eszközök szerepét (szövegszerkesztés, Python/JUnit vázak és ellenőrző szkriptek, ábragenerálás, metrika-összevetés és szerkesztői auditok); minden nyers mérési adat, programkód-architektúra és végső értelmezés a hallgató önálló munkája és ellenőrzése.

---

## 2. English Student-Result Statement

> **Character Count Verification:** 3,100 characters (including spaces; 2,676 without spaces; compliant with the 2,000–4,000 character requirement).

The author, Hamed Mohamed (Neptun: DG1EWF), candidate for the MSc in Computer Science (Software Architecture Specialization) at Eötvös Loránd University, declares that the experimental design, Spring Boot 3.5.12 MVC testbed and C native library implementation, physical benchmark execution, and engineering interpretations presented in this thesis and TDK paper represent his own independent work under the supervision of Dr. habil. Tamás Kozsik (Internal) and Gregory Reynolds Morse (External).

The student's bounded scientific and engineering contributions comprise seven areas:

1. Empirical Testbed and Concurrency Verification Suite: Designed and implemented the Spring Boot 3.5.12 MVC application (Tomcat 10.1.52, HikariCP 6.3.3, ThreadLocal cleanup, and libnativeblocking.dylib C library) backed by 13/13 JUnit 5 concurrency, failure-path, and JNI tests.

2. Execution and Checksum Inventory of 125 Trials across 8 Strata: Executed 125 closed-loop k6 benchmark runs across eight non-overlapping strata, cataloging 543 local raw files (~1.05 GB of k6 JSONL, JFR, and OS/pool telemetry) verified against SHA-256 checksums.

3. Dual-Window Hold Protocol and Serialization Bound: Formalized the dual-window analysis (observed whole-run span vs. 30 s constant-VU hold window) under a unified nearest-rank HTTP metric contract. Showed under Java 21.0.8 single-carrier runs that refactoring synchronized to ReentrantLock reduced qualifying JFR pins (>= 20 ms) from 108 to 0 while yielding similar hold throughput (1.956 vs. 1.967 req/s; 176 vs. 177 completions; bound mu = 2.0 req/s) and trial-median sample SD s = 16.34 vs. 0.82 ms.

4. OpenJDK Source Inspection: Audited HotSpot continuationFreezeThaw.cpp, VirtualThread.java, and AbstractQueuedSynchronizer.java (tag jdk-21.0.8-ga), contrasted with OpenJDK 24.0.2 (JEP 491) monitor unpinning.

5. JNI Carrier-Occupation Observability Gap: Showed across 27 multi-JDK runs that POSIX nanosleep() downcalls throttle Java 21.0.8 hold throughput to 1.97 req/s at 1.06% process CPU while active JFR records 0 qualifying pinning events (>= 20 ms).

6. Within-Campaign Persistence Scaling (Stratum 8): Implemented connection-held OrderService delaying and evaluated pool scaling within Stratum 8 (Java 21.0.12.1, 50 VUs): active JFR recorded 0 qualifying pins while K=1 to K=10 scaled hold throughput from 3.27 to 32.60 req/s (nearest-rank hold p50: 14,898.6 to 1,431.2 ms) within Little's bound (X <= K / E[T_lease]).

7. Three-Tier Concurrency Taxonomy and Conditional Migration Framework: Synthesized the Three-Tier Taxonomy, five version- and workload-conditional rules, four refactoring patterns, and a workload-scoped triage matrix within single-host, closed-loop, and N=3 descriptive bounds.

In compliance with Dean's Directive 1/2026 and Annex 3, generative AI tools were used transparently for prose drafting/polish, Python/JUnit scaffolding, PGFPlots data generation, metric reconciliation, and editorial audits; all physical measurements, code decisions, and scientific interpretations were executed and verified independently by the student.

---

### Authorship and Integrity Declaration

I hereby confirm that the above statement reflects the verifiable reality of my research and aligns consistently with Annex 3 of Dean's Directive 1/2026. All reused concepts, libraries, and prior publications are attributed in the bibliography, and point-of-use disclosures are embedded across the dissertation.

Budapest, 2026.12.01  
Student Signature: `Signed physically/electronically by Hamed Mohamed (DG1EWF) on 2026.12.01 in Student_Result_Statement_DG1EWF_signed.pdf`
