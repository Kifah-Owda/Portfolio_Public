Problem we're solving: <copied from 04-prd.md>

## What the app can do
<!-- Plain words for the human, no technical terms. One line per action. -->
- [Must M1] You can …
- [Extra for M1] You can … Added because …

## Endpoints
| Method | Path | Purpose | Must item |
|---|---|---|---|
| GET | /… | … | M1 |

## Request and response (per endpoint)
### <METHOD> <path>
Request:
```json
{}
```
Response (200):
```json
{}
```
Validation: …

## AI (only if the app uses AI, else remove this section)
- What it does: <plain words> for <M1, M2…>
- Needed for a Must item: yes / no
- Service and key name: <service>, `<KEY_NAME>` in `app/backend/.env`
- "Use AI" switch: <the field or setting that turns it on and off>
- With AI off: <what the app does instead>
- If the AI fails: <what the user sees>

## Error responses
| Status | When | Body |
|---|---|---|
| 404 | … | `{"detail": "…"}` |

## Data model (SQLite)
- Table `<name>`: `<column> <type>`, …
- Relationships: …

## Seed data rules
- …

<!-- About 1 page. This file is the single source of truth for frontend and backend. -->
