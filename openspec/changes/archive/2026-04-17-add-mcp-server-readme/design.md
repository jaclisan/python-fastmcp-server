## Context

This is a pure documentation change: adding `README.md` to a fully implemented Python MCP server. There is no new code, no new architecture, and no migration required. A design document is not warranted for this change.

## Goals / Non-Goals

**Goals:**
- Define the content contract for `README.md` via a spec (captured in `specs/readme-doc/spec.md`)

**Non-Goals:**
- Architectural decisions (none needed for a documentation file)
- Migration or rollback planning

## Decisions

No technical decisions are required. All authoring decisions (section order, code example style, tool documentation format) are captured as requirements in the spec.

## Risks / Trade-offs

| Risk | Mitigation |
|---|---|
| README content drifts from implementation | README is derived directly from source and specs; re-read source before writing |
