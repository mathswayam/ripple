# RIPPLE

**Know what it takes before you make it happen.**

Student organizations can have the money and still not be allowed to spend it the way they planned. RIPPLE helps student leaders at Southern Miss plan events the right way.

Describe the event in your own words. RIPPLE tells you:

- whether the date works, and the first date that does
- what to do next, and by when
- what university money can't pay for
- which questions to ask, and which office to ask

Every answer points to a published USM rule or to an answer an office gave in writing. When a rule is unclear, RIPPLE helps you ask the right office once and keeps the answer for the next officer.

RIPPLE doesn't replace Eagle Hub or any office, and it never approves anything. Offices decide. RIPPLE keeps track of what they said.

## Run it

You need Python 3.11+ and Node.js 20.9+.

Backend, in one terminal:

```sh
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Frontend, in another:

```sh
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:3000. Or, once everything is installed, run `./scripts/dev.sh` to start both.

For a presentation, run `npm run build` in `frontend` first, then `./scripts/pitch.sh`. It works without internet.

The demo uses made-up people and documents. It signs you in as Maya, the RHA treasurer. You can switch to her advisor or to next year's treasurer from the top of the page.

## What it does

- **Plan in plain words.** Type or speak the plan. Follow-ups change only what you mention.
- **A clear answer.** A verdict, one next step, the money university funds can't cover, and three short lists: Do next, Can't do as planned, Ask first.
- **Rules with sources.** 14 rules cover registration, food, shirts, gift cards, inflatables, contracts, performers, printing and police. Each names its office and links its source.
- **Ask once.** An office's written answer, verified by the advisor, settles a question for that venue until July 1.
- **Tasks.** Office steps finish only when the office's written approval is attached.
- **Handover.** Next year's officer gets the knowledge, not last year's approvals or receipts.
- **Private by default.** An organization's answers and files stay inside it.
- **Delete a mistake.** An event with no records can be deleted. Events with records stay.

An optional AI model (OpenRouter, set `OPENROUTER_API_KEY`) can read the description and reword the answer. It can't add a rule, date or amount. Without a key, a built-in reader does the work.

## Check it

```sh
cd backend && source .venv/bin/activate && pytest app/tests -q
cd frontend && npm run typecheck && npm run lint && npm run build && npm run test:e2e
```

The browser tests reset the demo data, so don't run them during a presentation.

More detail: [design](./docs/DESIGN.md), [policy sources](./docs/POLICIES.md), [architecture](./docs/ARCHITECTURE.md), [security](./docs/SECURITY.md), [validation](./docs/VALIDATION.md).

## Limits

This is a local prototype. It has no university sign-in, no connection to Eagle Hub or SOARFIN, and it sends no email and makes no purchases. Policy quotes point to USM sources and aren't official decisions. Before real use it would need university sign-in, a privacy and security review, and LSI's input.
