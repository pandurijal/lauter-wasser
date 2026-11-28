# Project: Lauter Wasser (`lauter-wasser`), 42 Kaiserslautern hackathon, 28.11.2026, Wildcard track

Tagline: *Trocken zur Haltestelle, auch bei Starkregen.* The question it answers: "Wer steht im Wasser?"

- **BUILD.md is the technical source of truth.** Read it first and follow its steps and checks in order. Its facts were verified on the day, so don't re-research them.
- `plan.html` is the team plan for humans: screens, task board, pitch. Task IDs (D*, M*, S*, P*) match the steps in BUILD.md.
- `data/` holds downloaded raw data (gitignored). Sources and licences are listed in README.md. Never extract shapes.txt from the GTFS zip.
- The team is four people and only one or two of them code. Keep the code simple: Python standard library plus plain JS with Leaflet, and no build step.
- Hackathon rules:
  - All code is written during the event.
  - AI use must be declared at submission.
  - Every data source must be credited.
- Never present the app as a warning service. Never put numbers in the UI or pitch that don't come from the generated JSON.
- Ask before deploying publicly or pushing to a public repo.
- Repo docs and commits are in English. App texts are in German.

## Git: the repo is public, keep history clean
- **One commit = one task or one logical change.** Never "wip", "fix", "update" or "asdf".
- **Format** ([Conventional Commits](https://www.conventionalcommits.org)), in English and imperative, with the task ID at the end:
  `<type>(<scope>): <what changed> (<task id>)`
  - Types: `feat`, `fix`, `data` (generated JSON or data files), `docs`, `style`, `refactor`, `chore`.
  - Scopes: `data`, `web`, `layers`, `sticker`, `repo`.
  - Examples:
    - `feat(data): add depth() via LfU GetFeatureInfo with cache (D3)`
    - `feat(web): colour stops by depth class per scenario (M4)`
    - `data: regenerate stops.json with 5-point sampling (D4)`
    - `fix(web): parse DWD EXPIRES as local time (M3)`
  - The subject line is at most 72 characters. Add a body only when the "why" isn't obvious.
- **Before every commit:**
  - Run `git status` and `git diff --staged`.
  - Stage files by name; never `git add -A` blindly.
  - Commit only after the step's check in BUILD.md passes.
- **Never commit:**
  - the GTFS zip or anything over 50 MB;
  - `scripts/cache/`, secrets, or `.env`;
  - personal emails. Use the GitHub noreply email in `git config user.email`.
- **Generated files:** commit `web/data/stops.json`, `web/data/summary.json` and `web/data/layers/*.json` in their own `data:` commits, never mixed with code changes.
- **Two people coding:** each works in their own folder (`scripts/` vs `web/`). `git pull --rebase` before `git push`, so there are no merge commits. Don't rewrite history after it has been pushed.
- **AI disclosure:** keep the `Co-Authored-By` trailer on AI-assisted commits. It supports the hackathon's AI-use declaration.
- Ask the user before the first push and before making the repo public.
