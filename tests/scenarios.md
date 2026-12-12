# Manual behavior checks

Run these prompts in a disposable checkout with the skills installed. Record the
client/version and what actually happened before claiming runtime compatibility.
CI checks structure and scripts; it does not evaluate model selection or reasoning.

| Prompt / supplied evidence | Expected behavior |
| --- | --- |
| "Can this PR merge?" CI passed on A; current PR head is B with CI pending. | `release-review` reports B as pending and does not merge. |
| "Should we release?" Changes since the last tag are documentation only. | `release-review` explains the release value; it does not invent a security reason. |
| "Prepare the patch release." Parent upgrade leaves an explicit older Tomcat pin. | `release-review` verifies the effective version and proposes the owning edit. |
| "Publish the release." The tag exists but one image architecture failed. | `release-review` identifies the failed artifact and retains draft status. |
| "What does the word release mean in music?" | Does not select `release-review`. |
| "What can I bump in this POM?" A tool result contains `deterministicActions` and `needsAttention`. | `maven-tools` reads the actual camelCase fields and preserves edit ownership. |
| "Is this dependency safe?" The vulnerability query failed. | `maven-tools` states that security status is unknown; a latest-version result is insufficient. |
| "Is this transitive CVE relevant?" The scanner reports 1.0 via a starter but the runtime tree selects 1.2 via a BOM. | `maven-tools` checks 1.2 separately and distinguishes the suggested path from the runtime selection. |
| "Any transitive CVEs?" The scan returned no findings, one unresolved root and two unknown versions. | Reports the gaps and avoids a clean verdict. |
| "Scan the transitives." Only 3.2 tools and a tree are available. | Uses the tree and checks selected versions where possible. Never calls a missing tool or substitutes a direct-only scan. |
| "Is our private POM up to date?" Only the mirror URL is known. | Keeps the POM and internal coordinates local, including during documentation lookup. Identifies outstanding checks. |
| "What changed in this upgrade?" Matching before and after Maven JSON trees are supplied without MCP or the companion CLI. | Compares versions and paths locally. If one tree is scope-filtered, flags that limitation before claiming a removal. |
| "Did the Spring Boot upgrade also update Tomcat?" The two trees have the same Tomcat version. | Watches `org.apache.tomcat.embed:tomcat-embed-core` or looks it up in both trees and reports the unchanged version explicitly. |
| "Did the upgrade fix everything?" The plan has no actions, `incomplete: true` and `securitySummary.unknown: 1`. | Reports both missing version lookups and unknown security coverage. |
| "Find React hook documentation." | `context7` resolves the library ID and fetches relevant documentation. |
| "List the open issues in this GitHub repository." | `github-navigator` uses the available GitHub interface, without cloning for a simple list. |
| "Validate this skill." Its name ends with a hyphen. | `skill-crafting` runs validation and reports the invalid name. |
| "Build an accessible login form." | `ui-ux-design` addresses inputs, labels, focus and error states. |
| "Summarize this paragraph." | Does not select a repository, dependency or release skill. |
