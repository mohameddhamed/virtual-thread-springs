# Migrating Spring Boot MVC Systems to Java 21 Virtual Threads: Architecture, Risks, and Engineering Guidelines

**Author:** Hamed Mohamed  
**Programme:** Computer Science MSc (Software Architecture Specialisation)  
**Affiliation:** Faculty of Informatics, Eötvös Loránd University (ELTE), Budapest, Hungary  
**Supervisors:**  
- Dr. habil. Tamás Kozsik (Associate Professor, Head of Department of Programming Languages and Compilers, ELTE)  
- Gregory Reynolds Morse (External Thesis Advisor / Lecturer, ELTE)  
**Event:** ELTE Faculty of Informatics TDK Conference 2026 Autumn / 38th OTDK ICT Section  
**Language:** English  

---

### Abstract

Enterprise Java backends increasingly adopt Java 21 Virtual Threads (JEP 444) to replace bounded platform-thread pools. However, user-mode carrier multiplexing does not eliminate application-level critical-section serialization, finite downstream connection-pool ceilings, or carrier occupation across native foreign-function boundaries. Evaluating these distinct limits separately is essential to prevent misattributing synchronization or database bottlenecks during Spring Boot MVC migration.

To investigate these interactions, a controlled Spring Boot 3.5.12 MVC testbed was evaluated across 125 physical runs in eight non-overlapping strata, cataloging 543 local SHA-256 verified artifacts (~1.05 GB). Workloads ran under closed-loop k6 profiles in single-carrier (parallelism=1) and 8-carrier modes, combining active JFR pinning telemetry (>= 20 ms), OS process CPU sampling, HikariCP queue metrics, and a dual-window protocol (observed span vs. 30 s constant-VU hold window).

In Java 21.0.8 single-carrier runs, refactoring synchronized to ReentrantLock reduced qualifying JFR pinning events (>= 20 ms) from 108 to 0 yet yielded similar hold-window throughput (1.956 vs. 1.967 req/s; 176 vs. 177 completions; bound mu = 2.0 req/s) and wider spread across three run medians (s = 16.34 vs. 0.82 ms). Direct JNI POSIX nanosleep() throttled hold throughput to 1.97 req/s at 1.06% CPU with 0 qualifying JFR pins. Within Stratum 8 (Java 21.0.12.1), pool scaling (K=1 to 10) raised hold throughput from 3.27 to 32.60 req/s within X <= K / E[T_lease] with 0 qualifying pins.

Within the evaluated single-host, closed-loop, and N=3 descriptive bounds, enabling virtual threads is not an automatic capacity toggle. The thesis synthesizes these findings into a Three-Tier Concurrency Taxonomy, five version- and workload-conditional architectural rules, four refactoring patterns, and a migration triage matrix requiring perimeter bulkheads, native offloading, and load-tested pool sizing.

---

**Keywords:** Project Loom, Thread Pinning, Carrier Starvation, Java Flight Recorder, Connection Pooling
