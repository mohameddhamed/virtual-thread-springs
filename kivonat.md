# Spring Boot MVC Rendszerek Migrációja Java 21 Virtuális Szálakra: Architektúra, Kockázatok és Mérnöki Irányelvek

**Szerző:** Hamed Mohamed  
**Képzés / Szakirány:** Okleveles informatikus (MSc) — Szoftverarchitektúra szakirány  
**Intézmény:** Eötvös Loránd Tudományegyetem (ELTE), Informatikai Kar, Budapest  
**Témavezetők:**  
- Dr. habil. Kozsik Tamás (egyetemi docens, tanszékvezető, Programozási Nyelvek és Fordítóprogramok Tanszék, ELTE)  
- Gregory Reynolds Morse (külső konzulens / mesteroktató, ELTE)  
**Esemény:** ELTE IK Kari TDK Konferencia 2026 Ősz / 38. OTDK Informatikatudományi Szekció  
**Nyelv:** Magyar  

---

### Kivonat

A vállalati Java rendszerekben egyre többen vezetik be a Java 21 virtuális szálakat (JEP 444) a platformszál-készletek korlátainak mérséklésére. A felhasználói szintű multiplexelés azonban nem oldja fel az alkalmazásszintű sorosítást, a háttér-kapcsolatkészletek kapacitáskorlátját, sem a natív hívások alatti hordozószál-foglalást. E határok elkülönített vizsgálata elengedhetetlen a Spring Boot MVC migrációs kockázatok pontos azonosításához.

A jelenségek feltárására egy Spring Boot 3.5.12 MVC tesztrendszeren 125 fizikai mérést végeztünk nyolc elkülönített rétegben, 543 helyileg SHA-256 ellenőrzött állományt (~1,05 GB) rögzítve. A zárt hurkú k6 terhelést egy- (parallelism=1) és nyolchordozós módban futtattuk, összekapcsolva az aktív JFR eseménykövetést (>= 20 ms), az OS folyamat-CPU és HikariCP sor-telemetriát, valamint a kétablakos (teljes tartam vs. 30 s tartási ablak) kiértékelést.

Java 21.0.8 egyhordozós mérésekben a synchronized kiváltása ReentrantLock-kal 108-ról 0-ra csökkentette a küszöbérték feletti JFR rögzítéseket, miközben a tartási átvitel hasonló maradt (1.956 vs. 1.967 req/s; 176 vs. 177 kérés; elméleti korlát mu = 2.0 req/s), három medián mintaszórása pedig s = 16.34 vs. 0.82 ms volt. A JNI POSIX nanosleep() 1.97 req/s átvitelt és 1.06% CPU-t adott 0 küszöbérték feletti JFR eseménnyel. A Stratum 8 kampányban (Java 21.0.12.1) a K=1->10 skálázás 3.27-ről 32.60 req/s-ra nőtt az X <= K / E[T_lease] korláton belül.

Az egygépes, zárt hurkú és N=3 leíró határokon belül a virtuális szálak bevezetése nem automatikus skálázási kapcsoló. A dolgozat eredményeit a Háromszintű Párhuzamossági Taxonómia, öt feltételes architekturális szabály, négy refaktorálási minta és egy migrációs döntési mátrix foglalja össze, hangsúlyozva a peremhálózati korlátozást és a terheléstesztelést.

---

**Kulcsszavak:** Project Loom, Szálrögzítés, Hordozó-kiéheztetés, Java Flight Recorder, Kapcsolatkészlet-méretezés
