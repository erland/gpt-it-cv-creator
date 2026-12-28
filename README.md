# IT CV Creator

IT CV Creator är en stateful research- och CV-assistent för IT-professionella. Den hittar först kandidatens relevanta professionella källor, låter användaren godkänna dem, gör därefter evidensspårbar research och skapar ett målrollsanpassat CV med inledande personligt brev.

## Viktiga egenskaper
- Source approval före deep research.
- Evidensspårning och skydd mot fabricerade meriter.
- Krav-/passformsanalys utan falsk numerisk matchpoäng.
- Kort chat; mellanresultat lagras i workspace.
- 2–4 sidors slutdokument med inledande personligt brev.
- Återupptagningsbart research-workspace.
- Research-ZIP med manifest/checksummor utan råkopior av externa webbsidor.
- Slutleverans som Word eller PDF beroende på användarens val och runtime-stöd.
- Release-readiness med runtime-paritet, hygiene, lint och regressionskontroller.

Se `docs/development-plan.md`, `project-status.yaml` och `assistant/instructions.md`.

## CV-längd

Användaren kan välja `short` (ca 2–4 sidor), `extended` (ca 4–7 sidor) eller `recommended`. Researchen är alltid fullständig; valet styr bara slutdokumentets urval och detaljnivå. `short` är standard.

## Distributioner (1.1.0)
Kanonisk byggmotor: GPT Byggaren 1.7.1. Bygg ChatGPT Chat, OpenAI Plugin, Claude Projects, Claude Skills, Claude Plugin och OpenCode samt separat CV Engine. Custom GPT är historiskt och byggs inte. Projektnamn och distributions-id saknar `gpt-`-prefix.

Kör i en ren källkopia (inte kandidatens workspace) med Python 3, PyYAML och jsonschema:
```sh
python scripts/validate_release_readiness.py --project-root . --version 1.1.0
```
Paketen hamnar i dist/. Värdmiljöerna behöver webb, privat filarbetsyta och kompatibel Python för deterministisk validering. Dokumentexport kräver respektive hosts stöd. Endast strukturell paketerings- och skriptverifiering utförs i CI; funktionell host-acceptans krävs separat. Se STATUS.md och docs/migration-1.1.0.md.
