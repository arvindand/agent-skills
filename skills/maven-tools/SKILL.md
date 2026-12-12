---
name: maven-tools
description: "Review JVM dependencies and upgrade impact. Use when the user asks about Maven or Gradle versions, transitive CVEs, license risks, release history or dependency health, pastes even a bare groupId:artifactId coordinate, or wants a review of pom.xml, build.gradle or build.gradle.kts. Examples include 'check my dependencies', 'is this version safe?', 'should I upgrade X?' and 'what changed in the dependency tree?'"
allowed-tools: mcp__maven-tools__* mcp__context7__* WebSearch WebFetch
license: MIT
compatibility: "Local review works with supplied build files and dependency trees. Live lookups use Maven Tools MCP 3.2+. Transitive scans require the scan_transitive_vulnerabilities tool introduced in 3.3."
---

# Maven Tools

Start with the question. A POM tells you what the project declares. A dependency tree tells you what the build selected for a particular module and scope. Use the latter to verify an upgrade or a reported transitive vulnerability.

## Before sending data

- Keep credentials, private coordinates, internal URLs and raw private POMs out of public services, including searches and documentation queries. Use a trusted internal server only when its outbound policy covers the data.
- For private builds, confirm that the deployed server (3.4+) enforces `MAVEN_REPOSITORY_ONLY=true` with an approved internal `MAVEN_CENTRAL_REPOSITORY_BASE_URL`. An older server may ignore this setting. A mirror URL alone doesn't disable OSV or deps.dev. Treat checks disabled by policy as unassessed.
- If the policy is unclear, stay local. Read the build files and any supplied dependency reports. State which versions, advisories or licenses you couldn't verify. Never retry a blocked lookup through a public fallback.
- Check which MCP tools and parameters the client exposes. Use only those available. A missing tool or a failed call leaves that part of the review open.

## Choose a lookup

Use the narrowest available tool for the job. The scan options below apply when public queries are allowed.

| Question | Tool | Input |
| --- | --- | --- |
| Latest version | `get_latest_version` | `groupId:artifactId`, `stabilityFilter: PREFER_STABLE` |
| Does this version exist? | `check_version_exists` | `dependency: groupId:artifactId` and separate `version` |
| Candidate list without versions | `check_multiple_dependencies` | `stabilityFilter: PREFER_STABLE` |
| Upgrade an existing dependency | `compare_dependency_versions` | `currentDependencies: groupId:artifactId:version`, `includeSecurityScan: true`, `stabilityFilter: STABLE_ONLY` |
| Which declaration controls a version? | `analyze_pom_dependencies` | Raw POM |
| What can I bump in this POM? | `recommend_pom_upgrades` | Raw POM, `mode: MINOR_PATCH` |
| Which transitives may have advisories? | `scan_transitive_vulnerabilities` (3.3+) | Versioned direct dependencies |
| Dependency age | `analyze_dependency_age` | Project's age threshold |
| Maintenance and release history | `analyze_release_patterns` | `monthsToAnalyze: 24` |
| Broad project audit | `analyze_project_health` | `includeSecurityScan: true`, `includeLicenseScan: true`, `stabilityFilter: PREFER_STABLE` |

For an audit, check the version actually scanned against the one requested. Older servers may analyze the latest release instead. If you can't verify the scanned version, leave the requested version's status unknown. For a single upgrade, surface any available stable same-major fallback alongside any major upgrade. Check the target against advisories and migration notes before recommending it. A patch label alone says little about compatibility.

## Review a POM upgrade

For an upgrade plan, call `recommend_pom_upgrades` once for the POM. Both POM tools resolve parents, managed versions and imported BOMs. Supply `sideloadedPoms` for unpublished parents or siblings if permitted. Inspect warnings about unresolved parents, profiles and skipped coordinates.

- Separate `deterministicActions[]` from `needsAttention[]`. The latter includes major changes, conflicting BOMs, explicit overrides, property pins, relocations and unresolved vulnerabilities. Keep these for review.
- For authorized edits, verify the current version and owner in the XML. `explicit_bump` edits a dependency, `bom_bump` its controlling parent or BOM, and `managed_decl_bump` an owned management entry. `plugin_dep_bump` changes a dependency inside the named plugin. `plugin_bump` (3.3+) changes the plugin itself.
- Follow `editTarget`, `propertyName`, `declaredIn` and the owner coordinates when present. Check all uses of a shared property. Stop on stale or ambiguous targets.
- On 3.3+, `incomplete: true` means some version lookups failed. An empty action list can still leave work outstanding. Report `securitySummary.unknown` separately. If the security summary is missing, report that coverage as unknown. Check `security.targetStatus` when present before describing an edit as a fix.

## Check a transitive finding

1. If available and permitted, call `scan_transitive_vulnerabilities`. Pass up to 100 direct `groupId:artifactId:version` entries as a comma- or newline-separated `dependencies` string. Set `includeDirect: false` for transitives only.
2. Use `findings[].introducedBy[].path` as a lead. deps.dev resolves each root independently. A BOM, exclusion or competing root can change what the project selects. Report `unresolvedRoots[]`, `summary.unknownCount` and graph warnings even if there are no findings.
3. Check the exact artifact, version, path and scope against the project's Maven tree or Gradle dependency report. On 3.2 or without the scanner, start here and check advisories for the selected versions where possible. A direct dependency scan alone doesn't cover the tree.
4. If the build selected a different version, assess that version separately. If evidence is missing, leave the finding unconfirmed. Even a confirmed version match doesn't establish exploitability.

## Compare a change locally

Prefer existing before and after Maven `dependency:tree` JSON from trusted builds. Match the module, profiles, scopes, filters, JDK and Maven settings. Keep build plugins separate from application dependencies. Avoid running an untrusted build to produce a report.

If the [Maven Tools companion agent](https://github.com/arvindand/maven-tools-mcp/tree/main/agents/copilot-maven-tools-agent) from Maven Tools 3.4+ provides `maven-impact`, run `maven-impact before.json after.json` locally. Add `--watch org.apache.tomcat.embed:tomcat-embed-core`, for example, to see whether a pinned version stayed the same or the artifact was absent. Without the CLI, compare the two trees directly by group, artifact, type and classifier. Neither comparison requires an MCP server.

Show the selected versions and dependency paths that changed. Explain which edit caused a change only when the evidence supports it. If trees are incomplete or captured under different conditions, identify the gap before drawing conclusions about removals or fixes.

## Follow up

For migration details, use the server's Context7 tools when available, then a standalone Context7 client or official release notes and migration guides. If those are unavailable, separate verified dependency facts from migration advice you couldn't check. Keep private project details out of those requests. If the [Maven Tools MCP server](https://github.com/arvindand/maven-tools-mcp) is unavailable, finish the local review and mention setup only if live checks would help.
