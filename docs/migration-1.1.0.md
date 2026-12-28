# Migrationskontroll 1.1.0
Källa: v1.0.0 / main 9bf725d. Målet är senaste installerade GPT Byggaren (1.7.1), inte en omskrivning av CV-funktionen.

1. Inventering: genomförd med säker kopieringsmigrering.
2. Projektmodell: bevara sammanhängande stateful CV-workflow; en Skill eftersom research, approval och CV-strategi delar samma tillstånd. Custom GPT avvecklat som aktivt buildmål. Sex moderna mål paketeras som kandidater, inte host-godkända.
3. Motor: kanonisk byggmotor 1.7.1 självtestad, installerad i källan; projektets Engine innehåller de sex befintliga CV-skripten, mallar och exekverbart självtest (PyYAML). Inga byggscript är runtimeverktyg.
4. Distributioner: kör canonical validatorer och kontrollera checksummor; Claude Projects behöver Engine för lokala skript. Övriga får explicita scriptresurser men hoståtkomst varierar.
5. Hygien: flyttat workspace-template och deliverables-template till knowledge/ så de distribueras; rättat fit-analysis.yaml-sökväg. Äldre release-/paritetsrapporter flyttade till docs/history/v1.0.0; tom release-011.log borttagen. Gamla Custom GPT- och Chat-validatorer samt paritetsvalidator bevaras som historiskt referensmaterial men anropas inte av nya CI. Byggare/lint/robustness ersatta av originalmotorns motsvarigheter. Ursprunglig instruktion bevarad med tillägg för portabel runtime. Lint körs i temporär källkopia med blank statefil eftersom runtime-path inte finns före initiering.
6. Slutverifiering: reports/release-readiness.json redovisar faktiskt lokalt resultat. Host-acceptans och GitHub CI återstår. Release-taggen styr versionsnummer; inga nya taggar skapas av migrationen.

## Host-matris
Alla paket har samma kärnbeteende. Chat behöver fil- och webbstöd; Plugin behöver filåtkomst och vid behov separat Engine; Claude Projects behöver fil-/webbstöd och Engine för Python-verktygen; Claude Skills/Plugin kräver kompatibel exekvering; OpenCode behöver lokal Python och webbintegration samt tillåtelse för arbetsfiler. Word/PDF-export är hostberoende, inte en funktion i CV Engine. Ingen verklig språkmodellskörning eller host-acceptans genomförd.

## Bevarat innehåll
Samtliga ursprungliga domäninstruktioner, kunskapsreferenser, evalfall och CV-validatorer. CV-utkastets defaultvalidator läser nu vald längd från workspace-state när argument saknas, för OpenCode-verktygets standardanrop; explicit flagga fungerar som tidigare. Bygg endast i en ren källkopia, aldrig i kandidatens arbetsyta. Migrationsrapporten från den säkra kopieringen är en initial inventering, inte det aktuella releasebeslutet.
