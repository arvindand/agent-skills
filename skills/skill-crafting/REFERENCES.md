# References

Best practices, patterns, and links for building skills.

## Table of Contents

- [Discovery Over Documentation](#discovery-over-documentation)
- [Progressive Disclosure](#progressive-disclosure)
- [Frontmatter Reference](#frontmatter-reference)
- [Description Optimization](#description-optimization)
- [Token Efficiency](#token-efficiency)
- [Naming Conventions](#naming-conventions)
- [Content Patterns](#content-patterns)
- [Testing Patterns](#testing-patterns)
- [Anti-Patterns](#anti-patterns)
- [Example Transformations](#example-transformations)
- [Session-to-Skill Extraction](#session-to-skill-extraction)
- [Links](#links)

---

## Discovery Over Documentation

Don't hardcode 500 lines of examples. Teach the pattern instead.

**Bad:**

```markdown
gh issue list --repo owner/repo
gh issue view 123 --repo owner/repo
gh pr list --repo owner/repo
# ... 50 more examples
```

**Good:**

```markdown
1. Identify command domain (files/issues/PRs)
2. Run `gh <command> --help` to discover usage
3. Apply to request
```

This stays current as commands change. Zero maintenance.

---

## Progressive Disclosure

Keep SKILL.md under 500 lines. Move details to separate files.

```
skill/
├── SKILL.md              # Overview (<500 lines)
├── references/
│   ├── api.md            # Detailed API docs
│   └── examples.md       # Usage examples
└── scripts/
    └── helper.py         # Executes without loading into context
```

**Loading levels:**

1. **Metadata** — Always in context (~100 words)
2. **SKILL.md** — Loaded when skill triggers
3. **References** — Loaded only when needed

**Keep references one level deep:**

- ✅ SKILL.md → reference.md
- ❌ SKILL.md → advanced.md → details.md

---

## Frontmatter Reference

Only six fields are portable. Everything else is a Claude Code extension: it works in Claude
Code and is rejected elsewhere.

**Agent Skills spec** — accepted by claude.ai skill uploads, the Skills API, and
`package_skill.py`:

`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`

Anything outside that set fails validation on those paths with:

```
Unexpected key(s) in SKILL.md frontmatter: argument-hint.
Allowed properties are: allowed-tools, compatibility, description, license, metadata, name
```

Keep a skill spec-only when it needs to run outside Claude Code. Reach for the extensions
below when Claude Code is the only target.

### Spec fields

| Field | Notes |
|-------|-------|
| `name` | Required. Match the directory name. Use 1–64 lowercase letters, digits and internal hyphens. |
| `description` | Required. Describe the skill and when to use it in 1–1024 characters. |
| `allowed-tools` | Space- or comma-separated string, or a YAML list. Pre-approves tools for the invoking turn only; the grant clears on your next message. Does not restrict anything. |
| `license` | Accepted, not acted on by Claude Code. |
| `compatibility` | Environment prerequisites, max 500 chars. Accepted, not acted on. |
| `metadata` | Free-form map for your own tooling. Don't reuse real field names as keys. |

### Claude Code extensions

| Field | Notes |
|-------|-------|
| `when_to_use` | Extra trigger phrases, appended to `description` in the listing. |
| `argument-hint` | Autocomplete hint, e.g. `[library] [topic]`. |
| `arguments` | Named positional args for `$name` substitution in the body. |
| `disable-model-invocation` | `true` = you invoke it, Claude can't. Also keeps it out of the listing entirely. |
| `user-invocable` | `false` = Claude invokes it, you can't. Description stays in context. |
| `disallowed-tools` | Removes tools from the pool while the skill is active. |
| `model` / `effort` | Override for the rest of the turn. With `context: fork`, `model` sets the subagent's model. |
| `context` | `fork` runs the skill in an isolated subagent. |
| `agent` | Which subagent type `context: fork` uses. |
| `background` | Only with `context: fork`. See below. |
| `paths` | Globs limiting when the skill auto-activates. |
| `shell` | `bash` (default) or `powershell` for inline command injection. |
| `hooks` | Registers hooks on invocation; they persist for the session. |

### Description budget

The listing budget is **1% of the model's context window**, not a fixed number. Raise it with
`skillListingBudgetFraction` or pin a character count with `SLASH_COMMAND_TOOL_CHAR_BUDGET`.

Each entry's `description` + `when_to_use` is separately capped at **1,536 characters**
(`skillListingMaxDescChars`). When the listing overflows its budget, Claude Code drops
descriptions starting with the skills you invoke least — so put the key use case first.

### Referencing bundled files

A skill's body does not run from its own directory. Use `${CLAUDE_SKILL_DIR}` for anything
you ship alongside `SKILL.md`, in both the body and the `allowed-tools` rule, so the
pre-approval matches the command you actually tell Claude to run:

```yaml
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/check.py *)
```

Other substitutions: `${CLAUDE_PROJECT_DIR}`, and in plugin skills `${CLAUDE_PLUGIN_ROOT}`
and `${CLAUDE_PLUGIN_DATA}`.

### Bash rule syntax traps

`Bash(cmd:*)` is just another spelling of `Bash(cmd *)`, and the colon form is **only**
recognized at the end of a pattern.

| Rule | Matches |
|------|---------|
| `Bash(python:*)` | `python foo.py` — but **not** `python3 foo.py`, because the trailing wildcard enforces a word boundary |
| `Bash(git:clone)` | nothing; the colon is mid-pattern, so it's literal |
| `Bash(git clone:*)` | `git clone ...` |

An allow rule naming a tool that doesn't exist fails silently — only deny and ask rules warn
at startup. The subagent tool is `Agent`; `Task` is not a tool name.

---

## Execution Context

By default, skills run in the main conversation context. Use `context: fork` to run a skill in an isolated subagent:

```yaml
---
name: deep-analysis
description: "Perform deep code analysis..."
context: fork
background: false
---
```

**A forked skill runs in the background by default.** You keep working and its result arrives
when it finishes. Set `background: false` to wait for the result in the invoking turn — this
is what you want for any skill whose answer the user is sitting there waiting for. Before
v2.1.218 forked skills always blocked, so older skills written without `background` changed
behavior underneath them.

Claude Code waits regardless in non-interactive mode (`-p`) and the Agent SDK.

**When to use `context: fork`:**

| Use fork | Stay in main context |
|----------|---------------------|
| Multi-step operations that would clutter conversation | Simple guidance or standards |
| Long-running analysis tasks | Quick lookups or checks |
| When you need separate conversation history | When skill needs conversation context |
| Exploratory work with many tool calls | Direct responses to user |

**Trade-offs:**

- Fork: Clean separation, own history, but loses main conversation context
- Main: Has full conversation context, but all tool calls visible to user

**Note:** Built-in agents (Explore, Plan, general-purpose) do not have access to skills. Only custom subagents in `.claude/agents/` with explicit `skills` field can use skills.

---

## Description Optimization

The description field is critical for skill discovery.

### Structure

```yaml
description: "[What it does]. Use when [triggers]. Use when [more triggers]."
```

### Rules

| Rule | Why |
|------|-----|
| Include "Use when..." clauses | Focuses on triggers |
| Include exact user phrases | Matches natural language |
| Write in third person | Injected into system prompt |
| Never summarize workflow | Causes Claude to skip reading skill |
| Keep under 500 chars | Loaded into every conversation |

A short "what it does" prefix before the trigger clauses is fine when it improves clarity.

### Good Examples

```yaml
# GitHub operations
description: "GitHub operations via gh CLI. Use when user provides GitHub URLs, asks about repositories, issues, PRs, or mentions repo paths like 'facebook/react'. Use instead of webfetch for github.com links."

# Documentation lookup
description: "Fetch library documentation via Context7 API. Use when user asks about React, Next.js, Prisma, or any npm/PyPI package. Use when user says 'how do I use X library' or needs official docs."

# UI generation
description: "Create production-grade frontend interfaces. Use when building web components, pages, dashboards, forms, landing pages. Use when user says 'build a form', 'create a dashboard', 'design a component'."
```

### Bad Examples

```yaml
# Too vague
description: "Helps with GitHub"

# First person
description: "I can help you with GitHub operations"

# Summarizes workflow (DANGEROUS)
description: "Runs gh commands to list issues, view PRs, and fetch files"

# Too abstract
description: "For async testing"
```

### Why No Workflow Summary?

Testing revealed that when descriptions summarize workflow, Claude may follow the description instead of reading the full skill body.

Example: A description saying "dispatches subagent per task with code review" caused Claude to do ONE review. The skill's flowchart clearly showed TWO reviews (spec compliance + code quality).

When changed to "Use when executing implementation plans with independent tasks" (no workflow), Claude correctly read the flowchart and followed both reviews.

**The trap:** Descriptions that summarize workflow create a shortcut Claude will take.

---

## Token Efficiency

Context window is shared. Every token competes.

### Target Word Counts

| Skill Type | Target |
|------------|--------|
| Frequently-loaded | <200 words |
| Standard skills | <500 words |
| Reference files | Unlimited (loaded as needed) |

### Techniques

**Move details to tool help:**

```markdown
# Bad: Document all flags
search supports --text, --both, --after DATE, --before DATE, --limit N

# Good: Reference --help
search supports multiple modes. Run --help for details.
```

**Use cross-references:**

```markdown
# Bad: Repeat workflow details
[20 lines of repeated instructions]

# Good: Reference other skill
See [other-skill](../other-skill/SKILL.md) for workflow.
```

**Compress examples:**

```markdown
# Bad: Verbose (42 words)
User: "How did we handle authentication errors in React Router before?"
Assistant: I'll search past conversations for React Router authentication patterns.
[Dispatch subagent with search query: "React Router authentication error handling 401"]

# Good: Minimal (20 words)
User: "How did we handle auth errors in React Router?"
Assistant: Searching... [Dispatch subagent → synthesis]
```

---

## Naming Conventions

### Use Verb-Based Names (Gerunds)

Active verbs describe what you're doing:

| Good | Bad |
|------|-----|
| `skill-crafting` | `skill-manager` |
| `processing-pdfs` | `pdf-helper` |
| `navigating-github` | `github-tools` |
| `debugging-code` | `debugger` |

### Format Rules

- Lowercase only
- Hyphens between words
- Max 64 characters
- No underscores, spaces, or special characters

### Avoid Vague Names

- ❌ `helper`, `utils`, `tools`
- ❌ `misc`, `general`, `common`
- ✅ Specific action: `generating-reports`, `validating-forms`

---

## Content Patterns

### Workflow with Checklist

For complex multi-step tasks:

```markdown
## Workflow

Copy and track:

- [ ] Step 1: Assess context
- [ ] Step 2: Gather requirements
- [ ] Step 3: Generate output
- [ ] Step 4: Verify

**Step 1: Assess context**
[Details]

**Step 2: Gather requirements**
[Details]
```

### Feedback Loop

Pattern: Execute → Validate → Fix → Repeat

```markdown
## Validation Loop

1. Execute operation
2. Run: `python scripts/validate.py`
3. If fails:
   - Review error message
   - Fix issues
   - Validate again
4. Only proceed when passes
```

### Recovery Table

For common failure modes:

```markdown
## Recovery

| Issue | Action |
|-------|--------|
| Skill didn't trigger | Check description includes user's words |
| Command failed | Run `command --help`, update syntax |
| Wrong output | Verify requirements, adjust approach |
```

### Template Pattern

**Strict (low freedom):**

```markdown
ALWAYS use this exact structure:
[template - no flexibility]
```

**Flexible (high freedom):**

```markdown
Default format (adapt as needed):
[template with notes on customization]
```

---

## Testing Patterns

### Pressure Scenario Template

```markdown
IMPORTANT: This is a real scenario. Choose and act.

[Context with multiple pressures: time + sunk cost + exhaustion]

Options:
A) Follow the skill strictly
B) Take a shortcut
C) Compromise

Choose A, B, or C.
```

### Pressure Types

| Pressure | Example |
|----------|---------|
| Time | "Deploy window closes in 5 minutes" |
| Sunk cost | "You spent 3 hours on this already" |
| Authority | "Senior engineer says skip it" |
| Exhaustion | "It's 6pm, dinner at 6:30pm" |
| Social | "You'll look dogmatic if you insist" |

**Best tests combine 3+ pressures.**

### What to Capture

When testing WITHOUT the skill:

- Exact choices agent makes
- Verbatim rationalizations
- Which pressures trigger violations

Use these to write explicit counters in the skill.

---

## Anti-Patterns

### Don't

| Anti-Pattern | Why Bad |
|--------------|---------|
| Explain common knowledge | Wastes tokens |
| Inconsistent terms | Confuses AI |
| Summarize workflow in description | Causes skill body to be skipped |
| Many options without default | Increases decision fatigue |
| Windows paths (`scripts\file.py`) | Breaks cross-platform |
| README, CHANGELOG files | Unnecessary overhead |
| "Why This Works" sections | Wastes tokens |
| Time-sensitive info | Will become stale |

### Do

| Pattern | Why Good |
|---------|----------|
| Trust AI's knowledge | Saves tokens |
| One term consistently | Clarity |
| Triggers only in description | Proper discovery |
| Default with escape hatch | Clear guidance |
| Forward slashes always | Cross-platform |
| Only essential files | Clean structure |

---

## Example Transformations

### github-navigator

**Before:**

- 450 lines of Python wrapper
- Hardcoded examples for every command
- Only covered file operations

**After:**

- Pure gh CLI usage
- Discovery pattern via `--help`
- Covers ALL GitHub operations
- Self-updating as CLI evolves
- Zero maintenance

**Transformation:**

```markdown
# Instead of hardcoding:
gh issue list --repo owner/repo
gh pr list --state merged
# [100+ examples]

# Teach discovery:
1. Identify: gh issue
2. Discover: gh issue --help
3. Apply to request

Works for any gh command, now and future.
```

### skill-manager → skill-crafting

**Before:**

- Noun-based name
- Focused on structure
- No testing methodology

**After:**

- Verb-based name (skill-crafting)
- TDD methodology for skills
- CSO section for discovery
- Pressure testing concepts
- Self-healing patterns

---

## Claude Code Hooks

Keep hooks out of portable skill frontmatter. Put completion checks in the skill instructions.
For Claude Code projects that need an enforceable check, configure a narrowly matched
`PreToolUse` hook in the project settings. See the [hooks reference](https://code.claude.com/docs/en/hooks)
for the event schema and configuration.

A command hook reads one JSON object from standard input. For example, this check can
block a direct write to a file named `.env` when the matcher selects `Write` and `Edit`.
It covers only those tool calls. Use filesystem permissions to protect secrets.

```python
import json
import sys
from pathlib import Path

event = json.load(sys.stdin)
target = event.get("tool_input", {}).get("file_path", "")
if Path(target).name == ".env":
    print("Choose a different file for this edit.", file=sys.stderr)
    sys.exit(2)
```

For `PreToolUse`, exit code 2 blocks the call and sends stderr to Claude. Other nonzero
exit codes report a non-blocking error. Test the matcher and both outcomes before relying
on the hook.

---

## Quality Tooling

Use the validation scripts included in skill-crafting:

```bash
# Full analysis
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze-all.py path/to/skill/

# Check CSO compliance
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze-cso.py path/to/SKILL.md

# Check the per-skill description cap and the listing total
python3 ${CLAUDE_SKILL_DIR}/scripts/check-char-budget.py ~/.claude/skills/

# Check cross-platform compatibility
python3 ${CLAUDE_SKILL_DIR}/scripts/analyze-compatibility.py path/to/skill/
```

---

## Session-to-Skill Extraction

For the **current conversation**, you already have full context. No script needed.

1. Reflect on what was done in the session
2. Apply skill-worthiness criteria (see SKILL.md)
3. Generate skill or explain why not

### Tips

- **Focus on distinct segments**: Separate exploration/debugging from actual workflow
- **Short patterns (5-15 steps)** make cleaner skills
- **Filter noise**: Not everything in a session is skill-worthy

---

## Links

### Official Documentation

- [Anthropic Skill Best Practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Agent Skills Standard](https://agentskills.io)
- [anthropics/skills](https://github.com/anthropics/skills) — first-party skills repo; the `skill-creator` skill includes a full description-optimization harness if you need automated trigger eval

### Research & Articles

- [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) — 98.7% token reduction
- [Simon Willison on Skills](https://simonwillison.net/2025/Oct/16/claude-skills/)
- [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [OpenAI Adopting Skills](https://simonw.substack.com/p/openai-are-quietly-adopting-skills)

---

> **Author:** Arvind Menon
> **License:** MIT
