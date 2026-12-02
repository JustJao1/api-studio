# Engineering quality / Qualidade de engenharia

Owner: João Victor da Silva (JustJao1).

## Architecture
```mermaid
flowchart LR
  UI[Browser UI and local snapshot] --> API[Python workspace API]
  API --> W[Workspace operations]
  W --> DB[(Temporary SQLite)]
  W --> S[Controlled sample endpoints]
  API --> UI
```

ADR-001: Controlled sample endpoints are intentional. Arbitrary outbound URLs are rejected; the demo is not a proxy. ADR-002: Browser snapshots and temporary databases avoid persistent shared demo state; they do not provide production multi-user authentication.

## Reproduce / Reproduzir
Python 3.11: `python -m unittest discover -s tests -v`. Docker: `docker compose up --build --wait`, then http://127.0.0.1:8765/. Stop using `docker compose down`. Only loopback is published. The image uses a standard-library runtime; rebuilds may use a newer patch release of Python 3.11.

## Evidence
The [Engineering quality workflow](https://github.com/JustJao1/api-studio/actions/workflows/engineering-quality.yml) generates test logs and coverage XML/HTML from actual executions. No success or percentage is claimed without a run. Existing Verify workflow remains unchanged.

## Technical demonstration (EN)
Save a GET request to /sample/products; assert status 200 and that items is an array; send it, inspect response and run history. Try /sample/unavailable to observe a failing status assertion. Attempt an external URL and observe rejection. The demo is isolated, not a production API client.

## Demonstração (PT)
Salve uma requisição GET para /sample/products; valide status 200 e o tipo array de items; execute e inspecione a resposta e histórico. Teste /sample/unavailable e uma URL externa para observar erros controlados.

## AI-assisted development
Review procedure: inspect diff, validate inputs and permission boundaries, run automated tests, inspect CI output, then decide whether to merge. Never share secrets with AI tools; treat generated code as untrusted until verified. This describes the review policy, not a claim that every past commit followed it.
