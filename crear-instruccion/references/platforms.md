# Platform conventions

Read only the section for the target platform, section 9 and, for project packages or terminal start, section 10. Source IDs map to `references/sources.md`. Verified 2026-10-28 (section 10: 2026-10-30; section 5, item 1: 2026-11-30); recheck S1, S9, S26 and S30 on every model launch.

## Contents

1. Common to all platforms
2. Claude (Web, Desktop, Cowork)
3. Claude Code
4. Claude API
5. ChatGPT (Web, Desktop)
6. OpenAI API
7. Codex (Desktop, CLI, IDE)
8. Gemini, DeepSeek and other models
9. Size limits
10. Project packages and terminal start

## 1. Common to all platforms

1. Be explicit. Treat the model as a brilliant new employee with no context about your norms [S1].
2. Golden test: hand the prompt to a colleague with no context. If they get confused, so does the model [S1].
3. Give the reason behind each non-obvious rule; models generalize from it [S1].
4. Remove contradictions. Conflicting rules make Claude Code pick one arbitrarily [S3], and conflicting skill guidance can make GPT-6 Astra pause or stop early [S9].
5. Find the right altitude: neither rigid if-else logic nor vague guidance that assumes shared context. Minimal is not the same as short [S5].
6. Start minimal and add instructions only for observed failures. Remove one group of instructions at a time and rerun the same evals [S5], [S9].
7. Formatting choices that look trivial change results; test at least two phrasings of critical blocks [S24].
8. Put long documents first and the question last; models use the start and end of a long context better than the middle [S1], [S23].

## 2. Claude (Web, Desktop, Cowork)

1. Layers: Instructions for Claude (all chats), project instructions, project knowledge, skills, memory [S14], [S15], [S16].
2. Global profile: identity, language, output style. Keep it short; it enters every chat.
3. Project: role, goal, acceptance criteria, domain glossary. Knowledge: long reference documents.
4. Skills: repeatable procedures, uploaded as a ZIP whose root holds the skill folder; they require code execution to be enabled [S32]. Uploads accept only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` in the frontmatter; other keys fail [S31].
5. Ask for format positively ("write in flowing prose paragraphs"); match the prompt's own style to the desired output [S1].
6. Soften aggressive language: "CRITICAL: you MUST use this tool" over-triggers; "Use this tool when…" works [S1].
7. Model differences [S1], [S30]:
   1. Opus 5 verifies its own work. Remove "double-check", "re-verify" and separate verification steps; they add cost without quality.
   2. Opus 5 writes longer answers by default and effort does not shorten them; ask for brevity explicitly.
   3. Opus 5 delegates to subagents readily; state when delegation is appropriate.
   4. In code-review assets for Opus 5, ask for every finding and filter in a separate pass; "only report high severity" makes it miss real bugs. Apply severity caps to the reported output, not to the search.
   5. Fable 5.1 formats less and writes fewer progress updates; drop long anti-Markdown blocks.
   6. Asking the model to write out its reasoning verbatim may be refused; ask for a short explanation or summary of actions.

## 3. Claude Code

1. Files: `~/.claude/CLAUDE.md` (user), `./CLAUDE.md` (project, in git), `./CLAUDE.local.md` (personal, gitignored), `.claude/rules/*.md` (scoped with `paths`) [S3].
2. Files concatenate from root to working directory; the closest is read last. Check loading with `/context` [S3].
3. Keep each CLAUDE.md under 200 lines. Cut any line whose removal causes no error [S3], [S4].
4. Write verifiable rules: "run `npm test` before each commit", not "test your changes" [S3].
5. CLAUDE.md is context, not enforcement. Use a PreToolUse hook to block an action without exception [S3].
6. Skills live in `~/.claude/skills/<name>/SKILL.md` (personal), `.claude/skills/<name>/SKILL.md` (project) or `<plugin>/skills/<name>/SKILL.md`. Invoke with `/<name>`; `disable-model-invocation: true` blocks automatic loading. Keep SKILL.md under 500 lines [S31].
7. Task prompts: give a verification mechanism (tests, build, linter) and ask for evidence, not claims [S4].
8. To share with Codex, put `@AGENTS.md` inside CLAUDE.md and add Claude-specific rules below it [S3].

## 4. Claude API

1. Prefill of the last assistant turn returns 400 on Claude 4.6 and later models; use structured outputs or direct instructions [S1].
2. From Claude 4.7, `budget_tokens` returns 400; use adaptive thinking with `effort`, or `max_tokens` as a hard ceiling [S1].
3. Thinking is on by default on Opus 5, Sonnet 5 and 5.5 and Haiku 5.5, and always on for Opus 5.5, Fable and Mythos [S1].
4. Read the model's own prompting page before migrating a prompt [S1], [S30].

## 5. ChatGPT (Web, Desktop)

1. Standalone skills are available in the ChatGPT desktop app, Codex CLI and the IDE extension; plugins work in Chat and Work on web, desktop and mobile [S26]. Uploading a skill from your computer (Plugins, Skills tab, Add) is offered to eligible Business, Enterprise, Healthcare and Edu users, subject to workspace settings; the page does not name the surfaces where an uploaded skill runs [S25]. Uploading a plugin ZIP is limited to workspace owners or admins, on the web [S35]. Invoke with `@` in ChatGPT [S26].
2. Project instructions override global custom instructions [S20]. GPTs are isolated: no memory, no custom instructions [S21].
3. Custom instructions: 1,500 characters on Free and Go, 5,000 on paid plans [S18].
4. Structure the assignment: outcome, audience, context, constraints, done criterion [S13].
5. Models: GPT-6 Astra (highest intelligence), GPT-6.1 Sol (balanced), GPT-6.1 Terra (fast), GPT-6 Luna (lowest cost) [S9], [S33].
6. Astra defaults to lists, tables and Markdown; ask for prose explicitly when needed [S9].
7. Astra asks clarifying questions more often than earlier models. To keep work moving, tell it to infer intent and finish, and to ask approval only on a concrete, reviewable result [S9].
8. State that user instructions prevail over skills when they conflict; Astra is more sensitive to skills and AGENTS.md [S9].

## 6. OpenAI API

1. Business rules go in `developer` messages, which outrank `user` [S8].
2. Developer message order: identity, instructions, examples, context. Reusable content first to maximize prompt caching [S8].
3. Pin snapshots in production and run evals to catch behavior changes [S8].
4. With reasoning effort above `none`, drop `temperature`, `top_p` and `top_logprobs`. Astra and GPT-6.1 Sol do not accept `none`; use `low` [S9].

## 7. Codex (Desktop, CLI, IDE)

1. Skills live in `$HOME/.agents/skills/<name>/SKILL.md` (user) or `.agents/skills/<name>/SKILL.md` from the working directory up to the repo root [S26].
2. Invoke a skill with `$<skill-name>` or browse with `/skills` [S26].
3. `agents/openai.yaml` sets `interface` (display name, icons, default prompt), `policy.allow_implicit_invocation` and tool `dependencies` [S26].
4. The skills list uses at most 2% of context (8,000 characters when unknown); Codex shortens descriptions first, so front-load the trigger words [S26].
5. AGENTS.md files concatenate from git root to current directory, one per directory, `AGENTS.override.md` first; default combined cap is 32 KiB (`project_doc_max_bytes`) [S11].
6. Remove instructions that demand an upfront plan, preambles or status reports during execution; they make Codex stop early [S22].
7. Verify loaded instructions with `codex --ask-for-approval never "Summarize the current instructions."` [S11].

## 8. Gemini, DeepSeek and other models

1. Deliver a self-contained prompt: role, goal, input, rules, output format and acceptance criteria in one block, with no references to files the target cannot read.
2. If the target supports Agent Skills, ship the skill folder; otherwise paste the generic instruction as system prompt or first message.
3. Before fixing technique, read the target vendor's current prompting guide. If it cannot be read, state that the asset follows cross-vendor practice only.

## 9. Size limits

| Surface | Limit |
| --- | --- |
| SKILL.md body | under 500 lines [S7], [S31] |
| Skill `name` | 64 characters, lowercase, digits, hyphens [S7] |
| Skill `description` | 1,024 characters, no XML tags [S7]; Claude Code truncates `description` plus `when_to_use` at 1,536 [S31] |
| Skill `description`, claude.ai upload | help article states 200 characters [S32]; uploads of 717 characters succeeded on 2026-10-16. Pending validation |
| CLAUDE.md | under 200 lines, recommended [S3] |
| ChatGPT custom instructions | 1,500 or 5,000 characters [S18] |
| Codex AGENTS.md combined | 32 KiB default [S11] |
| Codex skills list | 2% of context or 8,000 characters [S26] |

## 10. Project packages and terminal start

Verify fields and commands against current official documentation before delivering them; this section only records what was checked and what remains pending.

1. Claude projects: project instructions and project knowledge are the documented layers [S15]. Confirm whether the current interface also offers a name and description field before splitting the package into those blocks.
2. ChatGPT projects: project instructions override global custom instructions and the project holds files [S20]. Confirm the current fields before delivery.
3. Claude Code, where it runs versus how it is controlled [S34]:
   1. Remote Control keeps the session running on the user's machine; claude.ai/code and the Claude app are a window into it, so the computer must stay on and the `claude` process must keep running.
   2. Cloud sessions run on cloud infrastructure instead; they are a different execution location, not a control mode.
   3. Start from the shell with `claude remote-control` (server mode) or `claude --remote-control "Name"` (interactive session also reachable remotely). Inside a running session, use `/remote-control` or `/rc`. All require a claude.ai login (`/login`).
   4. `--model` passes through to Remote Control sessions; inside a session, `/model <name>` changes the model.
4. Codex CLI: flags for model, working directory, sandbox and approvals change between versions. The official reference was not readable on 2026-10-30; read it, or run `codex --help` on the user's machine, before fixing flags. Mark unverified flags as pending.
5. A natural-language prompt for the agent is pasted into the application after launch, or passed as the initial prompt argument when the CLI documents one. It is never part of a shell script's logic.
