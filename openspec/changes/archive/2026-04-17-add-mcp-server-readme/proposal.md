## Why

The MCP server is fully implemented and tested but ships with no developer-facing documentation. Without a README, new contributors and adopters have no single entry point to understand what the server does, how to install and run it, or how to invoke its tools — forcing them to reverse-engineer the source code.

## What Changes

- Add a top-level `README.md` that covers project overview, architecture, prerequisites, installation, configuration, running the server, tool documentation, usage examples, error handling, development/testing, and known limitations

## Capabilities

### New Capabilities

- `readme-doc`: The README.md document itself — its required sections, the content contract for each section, and the quality bar each section must meet

### Modified Capabilities

<!-- No existing capability specs are changing -->

## Impact

- **New file**: `README.md` at the repository root
- **No code changes**: purely documentation; no source, tests, or configuration files are modified
- **Affected systems**: none — documentation only
