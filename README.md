# Claude skills

Personal [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) for Claude Code and claude.ai.

| Skill | What it does |
|---|---|
| [`paper-grade-report`](skills/paper-grade-report/SKILL.md) | Turns data from any project (experiments, benchmarks, ML/RL runs, simulations, field trials, analyses) into a paper-grade report: evidence audit, figures generated from raw data, two-column or single-column LaTeX, a paper-style web page and a rendered PDF. |

## Layout

```
skills/<skill-name>/
  SKILL.md          instructions + frontmatter (name, description = when it triggers)
  scripts/          helper code the skill runs (paper_builder.py, figstyle.py, html_to_pdf.py)
  references/       checklists and notes loaded only when needed
install.sh          link the skills into ~/.claude/skills (Claude Code)
package.sh          build dist/<skill-name>.skill zips (upload to claude.ai)
```

## Use in Claude Code

```bash
git clone <this repo> ~/claude-skills
~/claude-skills/install.sh          # symlinks skills/* into ~/.claude/skills
```

Symlinks mean `git pull` updates the installed skills. To remove: `~/claude-skills/install.sh --uninstall`.
For a single project instead of your whole user account: `install.sh --project <path>` links into
`<path>/.claude/skills`.

## Use on claude.ai

```bash
./package.sh                        # -> dist/paper-grade-report.skill
```

Upload the file in claude.ai under Settings -> Capabilities -> Skills. Re-upload after changes.

## Adding or changing a skill

- One folder per skill under `skills/`, folder name = `name:` in the frontmatter.
- The `description` decides when Claude uses the skill: say what it does and the phrases/contexts that should
  trigger it.
- Keep `SKILL.md` under ~500 lines; move detail to `references/` and point to it from `SKILL.md`.
