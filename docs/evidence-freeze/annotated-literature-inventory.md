# Annotated Literature Inventory (Supplementary Research Artifact)

**Preserved Provenance Artifact for MSc Thesis:** *Migrating Spring Boot MVC Systems to Java 21 Virtual Threads: Architecture, Risks, and Engineering Guidelines*  
**Companion BibTeX Source:** [`overleaf/references.bib`](../../overleaf/references.bib)  
**Thesis Integration:** Synthesized directly into Chapters 2 and 3 of the dissertation (`02-related-work.tex` and `03-background.tex`); relocated out of Appendix A of the PDF to keep the reproducibility appendix focused on independent verification artifacts while preserving the complete 36-row domain inventory.

---

| Domain | Source | Primary Scientific Value | Evidentiary Boundary |
|---|---|---|---|
| Queueing & Scheduling | Amdahl (1967) (`Amdahl1967`) | Formulates speedup ceiling governed by strictly serial fraction $(1 - P)$. | Theoretical scaling model; predates user-space thread unmounting. |
| Queueing & Scheduling | Kleinrock (1975) (`Kleinrock1975`) | Mathematical foundations of $M/M/1$ and $M/G/1$ queueing systems. | Theoretical queueing theory; does not evaluate JVM carrier pools. |
| Queueing & Scheduling | Little (1961, 2011) (`Little1961`, `Little2011`) | Operational queueing law ($L = \lambda W$) relating population, throughput, and latency. | Steady-state invariant; does not model internal lock contention. |
| Queueing & Scheduling | Anderson et al. (1991) (`Anderson1991`) | Establishes $M:N$ two-level scheduling, user unmounting, and scheduler activations. | OS kernel implementation; predates managed runtimes and JDBC pools. |
| Queueing & Scheduling | Dijkstra (1965) (`Dijkstra1965`) | Foundational formulation of mutual exclusion and serialized execution regions. | Algorithmic primitive; does not address carrier thread starvation. |
| Queueing & Scheduling | Hoare (1974) (`Hoare1974`) | Conceptual origin of structured monitors and condition wait queues. | Language design concept; does not foresee carrier pinning hazards. |
| Queueing & Scheduling | Ousterhout (1996) (`Ousterhout1996`) | Argued against thread synchronization and memory overhead in favor of events. | Systems debate; predates modern lightweight user-mode thread multiplexers. |
| Queueing & Scheduling | Welsh et al. (2001) (`Welsh2001`) | Staged Event-Driven Architecture (SEDA) decomposing systems into event queues. | Event-driven pipeline; introduces asynchronous programming complexity. |
| Queueing & Scheduling | von Behren et al. (2003) (`VonBehren2003`) | Showed high-concurrency servers scale using lightweight threads and compiler support. | Early user-threading rationale; predates Java 21 continuations. |
| Concurrency Models | Lamport (1979) (`Lamport1979`) | Formalized sequential consistency for multiprocessor systems. | Hardware memory model; does not evaluate thread scheduling. |
| Concurrency Models | Herlihy & Shavit (2008) (`Herlihy2008`) | Mathematical foundations of mutual exclusion and queue locks. | Focuses on multi-core hardware; does not model carrier pools. |
| Concurrency Models | Goetz et al. (2006) (`Goetz2006`) | Standard reference on `java.util.concurrent` and explicit locking. | Written for 1:1 platform threads; predates Loom unmounting. |
| Concurrency Models | Lea (2000, 2004) (`Lea2000`, `Lea2000FJ`, `Lea2005AQS`) | Engineered AQS and work-stealing `ForkJoinPool` powering Loom scheduler. | Runtime foundation; does not evaluate full Spring MVC request lifecycles. |
| Concurrency Models | Manson et al. (2005) (`Manson2005`) | Formulated Java Memory Model (JSR-133) happens-before consistency. | Memory visibility semantics; does not analyze throughput under load. |
| Concurrency Models | Mellor-Crummey & Scott (1991) (`MellorCrummey1991`) | Introduced MCS FIFO queue locks, contributing to scalable queue lock designs in AQS. | Hardware algorithms; predates Java virtual thread parking. |
| Concurrency Models | Bacon et al. (1998) (`Bacon2001`) | Optimized Java monitor acquisition via mark-word CAS fast paths (thin locks). | JVM monitor design; does not address carrier pinning in monitors. |
| Benchmarking Method | Georges et al. (2007) (`Georges2007`) | Rigorous principles for warm-up, steady-state, and multi-process variance. | Evaluates JIT/GC steady-state; does not evaluate virtual thread harnesses. |
| Benchmarking Method | Blackburn et al. (2006) (`Blackburn2006`) | DaCapo benchmark suite standardizing macro-level Java evaluation. | Macro-benchmarks predating virtual threads; no web I/O evaluation. |
| Benchmarking Method | Kalibera & Jones (2013) (`Kalibera2013`) | Treatment of correlated measurement errors and process repetitions. | Methodological foundation; requires independent process invocations. |
| Benchmarking Method | Stefan et al. (2017) (`Bulej2017`) | Large-scale GitHub mining and developer survey quantifying performance unit-testing (JMH, Caliper) adoption and overhead in Java. | Empirical adoption survey; does not benchmark JVM virtual threads. |
| Benchmarking Method | Traini et al. (2022/2023) (`Traini2022`) | Empirical study showing fixed warm-up durations frequently fail to reach true JVM steady-state performance. | Microbenchmark warm-up assessment; does not define or validate this thesis's dual-window `[15s, 45s]` hold protocol or Virtual Threads. |
| Benchmarking Method | Schroeder et al. (2006) (`Schroeder2006`) | Proved closed-loop harnesses enforce self-throttling; open-loop tests capacity. | Justifies closed-loop k6 testing to isolate internal mechanisms. |
| JDK Specifications | JEP 425 & 436 (`JEP425`, `JEP436`) | Preview releases of Virtual Threads in JDK 19 and JDK 20 (Pressler & Bateman). | Incubation specifications; superseded by Java 21 LTS standard. |
| JDK Specifications | Pressler & Bateman (JEP 444, 2023) (`JEP444`) | Normative specification of Virtual Threads and monitor pinning in Java 21 LTS. | Platform specification; does not quantify application lock interactions. |
| JDK Specifications | Mateo & Bateman (JEP 491, 2025) (`JEP491`) | Redesigns HotSpot monitors to allow unmounting inside `synchronized` (delivered in JDK 24 GA). | Platform enhancement; provides no empirical data for Spring MVC. |
| JDK Specifications | Haley & Dinn (JEP 506, 2025) (`JEP506`) | Scoped Values as immutable context sharing to replace `ThreadLocal`. | Newer JDK feature; does not resolve `ThreadLocal` in Java 21 systems. |
| JDK Specifications | Cimadamore & Minborg (JEP 454, 2024) (`JEP454`) | Foreign Function & Memory API replacing legacy JNI boilerplate in JDK 22+. | Managed FFM boundary; native blocking behavior requires separate evaluation. |
| JDK Specifications | Lindholm et al. (JVMS 21) (`JVMS21`) | Normative JVM bytecode instructions, monitors, and thread states. | Specification; does not evaluate application throughput under load. |
| JDK Specifications | Gosling et al. (JLS 21) (`JLS21`) | Normative Java language semantics, monitors, and memory model (§17). | Language specification; does not model carrier thread multiplexing. |
| JDK Specifications | Oracle (2023) (`OracleVTGuidance`) | Official guidance and best practices for virtual thread adoption. | General guidance; provides no empirical data under carrier limits. |
| Modern Frameworks | Beronić et al. (2021) (`Beronivc2021`) | Early exploratory analysis by Dora Beronić, Paula Pufek, Branko Mihaljević, and Aleksander Radovan of structured concurrency in Loom prototypes. | Evaluated pre-standard Loom; does not evaluate Java 21 LTS or JFR. |
| Modern Frameworks | Navarro et al. (2023) (`Navarro2023`) | Quarkus benchmark showing reactive core outperformed VT near saturation. | Focuses on Quarkus reactive; does not report lock isolation, JDBC hold ablation, or JNI tests in available scope. |
| Modern Frameworks | Lašić et al. (2024) (`Lasic2024`) | Evaluated aggregate virtual thread throughput against relational database backends. | Abstract/record indicates HTTP/DB latency focus; no JFR pinning or JNI/held-delay ablation reported in accessible summary (full IEEE PDF paywalled). |
| Modern Frameworks | Likus & Krużel (2025) (`Likus2025`) | Evaluated I/O vs. CPU REST endpoints on Spring applications with Java 21. | Open-access ECMS paper (`0555_dis_ecms2025_0034.pdf`) evaluates simulated I/O vs. computational request-processing times; lock refactoring, JFR stack attribution, and JNI downcalls not reported. |
| Modern Frameworks | Dundov et al. (2026) (`SpringHelidon2026`) | Crosses Spring Boot and Helidon with platform vs. virtual threads. | Abstract/metadata indicates framework-level HTTP throughput/latency/resource evaluation; JFR pinning traces, mutex swapping on identical serialized endpoints, and JNI bounds not reported in accessible IEEE record (full IEEE PDF paywalled). |
| Modern Frameworks | Charlak et al. (2026) (`Charlak2026`) | Comparative web server study of reactive programming vs. Java virtual threads. | Focuses on paradigm comparison; lacks Spring MVC lock-refactoring and JNI migration framework. |
| Modern Frameworks | dotCMS Core (2024) (`DotCMS2024`) | Industrial rollback: reverted async cache commits due to lock pinning. | Industry post-mortem; confirms failure modes but lacks controlled benchmark data. |

---

## Dated Closest-Work Search & Verification Scope

* **Search Cutoff & Re-verification Date:** 27 November 2026 (verified against primary records 29 November 2026).
* **Reproducible Search Queries:**
  1. `("Java 21" OR "Project Loom" OR "virtual threads") AND ("Spring" OR "MVC" OR "pinning" OR "JNI" OR "connection pool")` (peer-reviewed Java server evaluations, 2021–2026).
  2. `("Java" OR "JVM") AND ("benchmarking" OR "steady state" OR "performance unit testing")` (methodology standards).
  3. Targeted foundational lookup for $M:N$ two-level scheduling, mutual exclusion monitors, AQS, and closed/open queueing laws.
* **Screening & Inclusion Criteria:** Candidate records were retained only when directly establishing (a) empirical comparison of Java 21+ Virtual Threads on enterprise/Spring/reactive servers, (b) JVM synchronization/continuation mechanics or OpenJDK JEP specs, (c) managed-runtime benchmarking protocol rules, or (d) classical scheduling/queueing bounds (`51` retained `.bib` entries, all cited in thesis prose/tables).
* **Databases & Primary Sources Queried:** IEEE Xplore (`10.1109/*`), ACM Digital Library (`10.1145/*`), SpringerLink (`10.1007/*`), ScienceDirect (`10.1016/*`), ECMS Digital Library (`10.7148/*`), Journal of Computer Sciences Institute (`10.35784/*`), OpenJDK JEPs (`openjdk.org/jeps/*`), OpenJDK HotSpot/JDK21u (`github.com/openjdk/jdk21u/tree/jdk-21.0.8-ga`), and Oracle Java SE 21/24/25 documentation.
* **Access Qualification:** Normative OpenJDK JEPs, HotSpot/Java SE API docs, dotCMS PR `#36900`, Crossref DOI metadata, ScienceDirect/Springer metadata, JCSI (`Charlak2026`), and full ECMS PDF (`Likus2025`, `0555_dis_ecms2025_0034.pdf`) were directly verified online. For paywalled IEEE proceedings (`Beronivc2021`, `Lasic2024`, `SpringHelidon2026`), full publisher PDF text was not downloaded locally; negative comparative cells in Thesis Table 2.1 are therefore explicitly scoped to what is documented vs. unreported in accessible bibliographic records and abstracts rather than asserting unverified full-text absence.

---

## Complete 51-Entry Primary-Record Crosswalk (`overleaf/references.bib`)

| # | BibTeX Key | Verified Authors / Organization | Year | Venue / Publisher | Primary DOI / URL & Verification Notes |
|---:|---|---|---:|---|---|
| 1 | `elteikMscRules` | ELTE Faculty of Informatics | 2026 | Faculty MSc Guidelines | `https://www.inf.elte.hu/en/guidelines-thesis-final-examination-msc` (verified online) |
| 2 | `elteikAiPolicy` | ELTE Faculty of Informatics | 2026 | Faculty AI Policy & Dean's Directive 1/2026 | `https://www.inf.elte.hu/en/ai-usage-policy` (verified online) |
| 3 | `morseMscGuidance` | Gregory Reynolds Morse | 2026 | ELTE Supervision Guidance | `https://grm.web.elte.hu/` (verified online) |
| 4 | `Bacon2001` | David F. Bacon, Ravi Konuru, Chet Murthy, Mauricio J. Serrano | 1998 | ACM SIGPLAN PLDI '98, pp. 258–268 | `10.1145/277650.277734` (corrected Murthy first name to Chet) |
| 5 | `Dijkstra1965` | Edsger W. Dijkstra | 1965 | Commun. ACM 8(9), p. 569 | `10.1145/365559.365617` |
| 6 | `Goetz2006` | Brian Goetz, Tim Peierls, Joshua Bloch, Joseph Bowbeer, David Holmes, Doug Lea | 2006 | Addison-Wesley Professional | ISBN `978-0321349606` |
| 7 | `Herlihy2008` | Maurice Herlihy, Nir Shavit | 2008 | Morgan Kaufmann / Elsevier | ISBN `978-0123705914` |
| 8 | `Hoare1974` | C. A. R. Hoare | 1974 | Commun. ACM 17(10), pp. 549–557 | `10.1145/355620.361161` |
| 9 | `Lamport1979` | Leslie Lamport | 1979 | IEEE Trans. Computers C-28(9), pp. 690–691 | `10.1109/TC.1979.1675439` |
| 10 | `Lea2000` | Doug Lea | 2000 | Addison-Wesley (2nd ed.) | ISBN `978-0201310092` |
| 11 | `Lea2000FJ` | Doug Lea | 2000 | ACM JAVA '00, pp. 36–43 | `10.1145/337449.337465` (Fork/Join framework only; not AQS) |
| 12 | `Manson2005` | Jeremy Manson, William Pugh, Sarita V. Adve | 2005 | ACM POPL '05, pp. 378–391 | `10.1145/1040305.1040336` |
| 13 | `MellorCrummey1991` | John M. Mellor-Crummey, Michael L. Scott | 1991 | ACM TOCS 9(1), pp. 21–65 | `10.1145/103727.103729` |
| 14 | `Amdahl1967` | Gene M. Amdahl | 1967 | AFIPS '67, pp. 483–485 | `10.1145/1465482.1465560` |
| 15 | `Anderson1991` | Thomas E. Anderson, Brian N. Bershad, Edward D. Lazowska, Henry M. Levy | 1992 | ACM TOCS 10(1), pp. 53–79 | `10.1145/146941.146944` (verified Crossref DOI; TOCS Feb. 1992, SOSP '91 earlier) |
| 16 | `Kleinrock1975` | Leonard Kleinrock | 1975 | John Wiley & Sons (Vol. 1) | ISBN `978-0471491101` |
| 17 | `Little1961` | John D. C. Little | 1961 | Operations Research 9(3), pp. 383–387 | `10.1287/opre.9.3.383` |
| 18 | `Little2011` | John D. C. Little | 2011 | Operations Research 59(3), pp. 536–549 | `10.1287/opre.1110.0940` |
| 19 | `Ousterhout1996` | John Ousterhout | 1996 | USENIX ATC Invited Talk | San Diego, CA (1996) |
| 20 | `Schroeder2006` | Bianca Schroeder, Adam Wierman, Mor Harchol-Balter | 2006 | USENIX NSDI '06, pp. 239–252 | USENIX Association |
| 21 | `VonBehren2003` | Rob von Behren, Jeremy Condit, Eric Brewer | 2003 | HotOS IX, pp. 19–24 | USENIX Association |
| 22 | `Welsh2001` | Matt Welsh, David Culler, Eric Brewer | 2001 | ACM SOSP '01, pp. 230–243 | `10.1145/502034.502057` |
| 23 | `Blackburn2006` | Stephen M. Blackburn et al. (19 authors) | 2006 | ACM OOPSLA '06, pp. 169–190 | `10.1145/1167473.1167488` |
| 24 | `Bulej2017` | Petr Stefan, Vojtěch Horký, Lubomír Bulej, Petr Tůma | 2017 | ACM/SPEC ICPE '17, pp. 401–412 | `10.1145/3030207.3030226` (corrected Stefan first name to Petr) |
| 25 | `Georges2007` | Andy Georges, Dries Buytaert, Lieven Eeckhout | 2007 | ACM OOPSLA '07, pp. 57–76 | `10.1145/1297027.1297033` |
| 26 | `Kalibera2013` | Tomas Kalibera, Richard Jones | 2013 | ACM ISMM '13, pp. 63–74 | `10.1145/2555670.2464160` |
| 27 | `Runeson2009` | Per Runeson, Martin Höst | 2009 | Empirical Software Engineering 14(2), pp. 131–164 | `10.1007/s10664-008-9102-8` |
| 28 | `Traini2022` | Luca Traini, Vittorio Cortellessa, Daniele Di Pompeo, Michele Tucci | 2023 | Empirical Software Engineering 28(1), 13 | `10.1007/s10664-022-10247-x` (published online 28 Nov. 2022; Vol. 28 issue Jan. 2023) |
| 29 | `Wohlin2012` | Claes Wohlin et al. | 2012 | Springer | `10.1007/978-3-642-29044-2` |
| 30 | `HotSpotSource` | OpenJDK | 2025 | GitHub `openjdk/jdk21u` (`jdk-21.0.8-ga`) | `https://github.com/openjdk/jdk21u/tree/jdk-21.0.8-ga` (`continuationFreezeThaw.cpp`, `VirtualThread.java`, `AbstractQueuedSynchronizer.java`) |
| 31 | `JEP425` | Ron Pressler, Alan Bateman | 2022 | OpenJDK JEP 425 (JDK 19 Preview) | `https://openjdk.org/jeps/425` |
| 32 | `JEP436` | Ron Pressler, Alan Bateman | 2023 | OpenJDK JEP 436 (JDK 20 2nd Preview) | `https://openjdk.org/jeps/436` |
| 33 | `JEP444` | Ron Pressler, Alan Bateman | 2023 | OpenJDK JEP 444 (JDK 21 LTS GA) | `https://openjdk.org/jeps/444` |
| 34 | `JEP454` | Maurizio Cimadamore, Per-Åke Minborg | 2024 | OpenJDK JEP 454 (JDK 22 GA) | `https://openjdk.org/jeps/454` |
| 35 | `JEP491` | Patricio Chilano Mateo, Alan Bateman | 2025 | OpenJDK JEP 491 (JDK 24 GA, Mar 2025) | `https://openjdk.org/jeps/491` (verified author/owner online) |
| 36 | `JEP506` | Andrew Haley, Andrew Dinn | 2025 | OpenJDK JEP 506 (JDK 25 GA, Sep 2025) | `https://openjdk.org/jeps/506` |
| 37 | `JLS21` | James Gosling et al. | 2023 | Oracle Java Language Spec SE 21 | `https://docs.oracle.com/javase/specs/jls/se21/html/` |
| 38 | `JVMS21` | Tim Lindholm et al. | 2023 | Oracle JVM Spec SE 21 | `https://docs.oracle.com/javase/specs/jvms/se21/html/` |
| 39 | `OracleVTGuidance` | Oracle Corporation | 2023 | Java SE 21 Core Libraries Guide | `https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html` |
| 40 | `Beronivc2021` | Dora Beronić, Paula Pufek, Branko Mihaljević, Aleksander Radovan | 2021 | IEEE MIPRO 2021, pp. 1684–1689 | `10.23919/MIPRO52101.2021.9596855` (verified Crossref four-author byline) |
| 41 | `Charlak2026` | Daniel Charlak, Jakub Brzeziński, Grzegorz Kozieł | 2026 | J. Computer Sciences Institute 39, pp. 154–160 | `10.35784/jcsi.9409` (corrected author order: Charlak first) |
| 42 | `DotCMS2024` | dotCMS Core Engineering Team | 2024 | GitHub PR `#36900` | `https://github.com/dotCMS/core/pull/36900` |
| 43 | `Lasic2024` | Luka Lasić, Dora Beronić, Branko Mihaljević, Aleksander Radovan | 2024 | IEEE MIPRO 2024, pp. 2045–2050 | `10.1109/MIPRO60963.2024.10569754` |
| 44 | `Likus2025` | Patryk Likus, Filip Krużel | 2025 | ECMS 2025 (Vol. 39), pp. 555–561 | `10.7148/2025-0555` (`0555_dis_ecms2025_0034.pdf`: Patryk Likus first author) |
| 45 | `Lea2005AQS` | Doug Lea | 2005 | Science of Computer Programming 58(3), pp. 293–309 | `10.1016/j.scico.2005.03.007` |
| 46 | `Navarro2023` | Arthur Navarro, Julien Ponge, Frédéric Le Mouël, Clément Escoffier | 2023 | ACM DEBS '23, pp. 103–114 | `10.1145/3583678.3596895` |
| 47 | `GrafanaK6` | Grafana Labs | 2026 | k6 Docs (`v1.7.1` / `v2.3.0`) | `https://k6.io/docs/` (rolling online docs) |
| 48 | `HikariCPReference` | Brett Wooldridge | 2025 | HikariCP Pool Sizing Wiki (`v6.3.3`) | `https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing` (`6.3.3` via Maven) |
| 49 | `SpringReference` | VMware / Broadcom | 2026 | Spring Boot 3.5 Docs (v3.5.12 Maven) | `https://docs.spring.io/spring-boot/3.5/reference/index.html` (`200 OK`; virtual threads in `/features/spring-application.html`) |
| 50 | `TomcatReference` | Apache Software Foundation | 2026 | Tomcat 10.1 Docs (v10.1.52 Maven) | `https://tomcat.apache.org/tomcat-10.1-doc/` (rolling `10.1.x` docs; POM resolves `10.1.52`) |
| 51 | `SpringHelidon2026` | Anja Dundov, Mia Šimatović, Dora Beronić, Branko Mihaljević, Aleksander Radovan | 2026 | IEEE MIPRO 2026, pp. 2208–2213 | `10.1109/MIPRO70003.2026.11591610` |
