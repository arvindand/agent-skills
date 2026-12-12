# Changelog

## 1.8.1 - 2026-12-12

Skill Crafting and UI/UX Design now check their work in the skill instructions. A session-wide Stop hook could end up checking unrelated tasks. GitHub Navigator can run inline on clients without subagents.

The Context7 script uses the current search and documentation endpoints and keeps the API key on the initial request. The skill checks now catch an oversized compatibility field as well.

## 1.8.0 - 2026-12-12

The Maven skill now checks transitive findings against the versions your build selected. It can compare two local dependency trees without an MCP server and flags missing evidence when a scan is incomplete. For private projects, it keeps coordinates local until the server’s outbound policy is confirmed.

## 1.7.0 - 2026-10-31

- Add a small release-review skill covering current-head CI, dependency overrides, release value and published-artifact verification within the user-authorized scope.
- Correct Maven POM recommendation field names and document stale/shared-property edit handling and incomplete security results.
- Share portable naming/description validation between analyzers; reject trailing/consecutive hyphens, directory mismatches and empty descriptions while accepting digit-leading names.
- Use a 30-second Context7 network timeout and a 2 MiB response limit, with offline request/error tests.
- Add standard-library CI, synchronized plugin/tag version checks, honest client compatibility guidance and manual behavioral scenarios.

## 1.6.1 - 2026-10-04

See the [GitHub release](https://github.com/arvindand/agent-skills/releases/tag/v1.6.1) for earlier release history.
