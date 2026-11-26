# API Studio

HTTP request workbench with collections, variables, JSON assertions, response inspection, guided examples and cURL export. Only four controlled sample endpoints are enabled; not a general-purpose HTTP proxy.

[Live demo](https://portfolio-suite-jv.vercel.app/api) · [Portfolio](https://jv-software-portfolio.vercel.app/)

**Owner and maintainer:** João Victor da Silva ([JustJao1](https://github.com/JustJao1)).

## Architecture

HTML, CSS and JavaScript frontend with Python domain operations and temporary SQLite storage. Each browser stores its own snapshot; the hosted API reconstructs temporary state for each operation. The public demo is not a production multi-user service.

## Local setup

Python 3.11+. Create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:8765/. The local runner is bound to loopback. Use `python -m unittest discover -s tests -v` for the included tests. The GitHub Actions workflow checks compilation and core behavior. Browser and external integration tests are separate.

[Ownership](OWNERSHIP.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
