# Mabonx Future Human Index

A career reinvention assessment. People share a current role or a resume, answer 10 questions, and get an on screen report: trait scores, automation exposure, transferable human skills, careers to consider, and a 30, 90 and 180 day plan.

Resume files are read in memory and discarded. Nothing in this app calls a paid API.

## Run

```bash
cd career-skills
npm install
npm start
```

The process listens on `0.0.0.0` and `process.env.PORT` (3000 if unset). Open `/` for the assessment and `/admin` for submissions.

```bash
npm test
```

## Render

Create a separate web service. Do not point it at the repository root.

| Setting | Value |
| --- | --- |
| Root Directory | `career-skills` |
| Language / Environment | Node |
| Build Command | `npm install` |
| Start Command | `npm start` |
| Health Check Path | `/health` |

Environment variables:

| Variable | Required | Purpose |
| --- | --- | --- |
| `PORT` | Set by Render | Port the server binds |
| `DATABASE_URL` | No | Postgres connection string. When it is unset, submissions are not stored and the assessment still runs. |
| `ADMIN_TOKEN` | No | Shared secret for `/admin` and the CSV export. When it is unset, the admin API does not reveal submissions. |

`DATABASE_URL` from a Render Postgres instance usually needs SSL. The server turns SSL on unless the host is localhost or the URL contains `sslmode=disable`.

## What gets stored

Only when `DATABASE_URL` is set: name, email, title, field, years, source (dropdown or resume), answers, trait scores, and a short summary of recommended career names. The resume file and the raw resume text are not stored.
