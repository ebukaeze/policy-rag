# policy-rag

Ask questions about company policies and get answers grounded in the source documents, with citations.

The system runs entirely on a local machine with [Ollama](https://ollama.com): one model turns text into embeddings, another writes the answer. It also includes an evaluation suite, so every change to retrieval or prompting is measured against a fixed set of questions with known answers.

> Status: work in progress. The project is built in stages, and each stage is its own commit.

## Documents

The corpus is 37 policy pages from two public handbooks with reuse-friendly licences:

- **PostHog** (software company, MIT licence): time off, benefits, spending, security, onboarding and more
- **GSA Technology Transformation Services / 18F** (US government, public domain): leave, travel, overtime, password rules, security incidents and more

The two organisations often disagree (unlimited time off versus federal leave types), so answers must say which organisation a policy belongs to. Details and licence notices are in [`data/SOURCES.md`](data/SOURCES.md).

## Setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

You also need Ollama running locally with an embedding model and a chat model pulled. The exact models are documented once the pipeline stages are in place.

## Project layout

```
data/raw/          source documents, unchanged
src/policy_rag/    pipeline code
tests/             unit tests
notebooks/         exploration and result charts
```

## Licence

Code: MIT, see [`LICENSE`](LICENSE). Documents keep their original licences, listed in `data/SOURCES.md`.
