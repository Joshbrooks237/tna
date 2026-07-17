# California Tenant Rights — Case Intelligence

Private local tool to organize housing documents, timelines, facts, and California tenant-law research **before** talking to a qualified attorney.

**Not a lawyer. Not legal advice.** Always verify with counsel.

Runs at **http://localhost:7077**. Case files stay on your machine.

## Quick start

```bash
./run.sh
```

Requires Python 3.11+, Node 18+, and [Tesseract](https://github.com/tesseract-ocr/tesseract) for OCR (`brew install tesseract`).

Dev mode (hot reload): `./dev.sh`

## What it does

- Upload notices/leases (PDF, images) with OCR + candidate fact extraction
- Timeline (confirmed / recollection / unknown)
- Facts verification + action checklist + search
- AB 1482 / Civil Code research notes with citations and uncertainty
- Multi-perspective analysis panel + Red Team challenge
- Lawyer packet export (PDF + Markdown)

Optional AI narrative: set `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` before starting. Without a key, perspectives still produce offline worksheets from your case file.

## Stack

React + Vite + TypeScript · FastAPI · SQLite
