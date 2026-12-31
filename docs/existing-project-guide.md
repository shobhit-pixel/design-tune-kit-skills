# Existing-project tuning, the key DesignTuneKit workflow

## Prompt examples

- "Enhance the design of my existing project. Keep all functionality and brand intact."
- "Improve the current landing-page hero animation using my existing setup; don't add a dependency."
- "Make my dashboard more polished, responsive and accessible; preserve dark mode and API behavior."
- "Redesign my existing app presentation, but don't alter authentication, backend, routes or deployment."
- "Only tune this component's visual interaction in its current stack."

The master skill detects existing-project context and automatically selects the retrofit path. It asks only material questions, not a brand-new project interview. The coding agent's local tools actually edit the project; DesignTuneKit supplies a structured project profile, preservation plan, applicable reference/knowledge and drift checks.

## Workflow

1. Inspect existing repo instructions, git status, target routes, actual UI and baseline behavior. Do not overwrite unrelated user changes.
2. Construct a bounded snapshot of relevant package and frontend files, using actual host file tools. Call analyze_project_snapshot. Alternatively launch the MCP with a single explicit project root and call analyze_current_project.
3. Call plan_project_enhancement with the profile and user goal. Default brand/dependency changes disabled; target_paths optional and must be present in baseline.
4. Retrieve specific entries and original examples; inspect current sources and rendered components. Use actual existing token names, component APIs and motion conventions; avoid unnecessary library installation. Apply presentation-only patch through host tools.
5. Re-capture equivalent screenshots and rerun existing builds/tests/primary workflows. Call compare_project_profiles on same-scope before/after profiles. Inspect unexpected token or dependency drift and actual source diff. A clean static comparison does not certify runtime behavior.
6. Confirm real results and remaining limitations. Never deploy or publish without approval.

## Local automatic scan

```powershell
.\.venv\Scripts\python.exe scripts/analyze_project.py "C:\Projects\my-project" --goal "Enhance the existing dashboard visual design" --mode polish --intensity balanced
```

Opt-in current-project MCP setup:
```powershell
claude mcp add --scope local --transport stdio design-tune-kit -- "C:\Projects\design-tune-kit\.venv\Scripts\python.exe" "C:\Projects\design-tune-kit\run_server.py" --project-root "C:\Projects\my-project"
```

Only one explicitly configured local project is scanned. For other projects the preferred portable path is a bounded host snapshot. The server never accepts arbitrary file paths or edits source. The CLI returns relative file evidence and no raw source. It skips hidden files, secrets, common backend/database directories, generated content, symlinks, binary files, and exceeds-limit content is not scanned exhaustively.

## What auto-adaptation detects

Package frameworks, styling and animation dependencies; CSS declared variables with base/dark heuristic; JSON design-token definitions; literal known theme config values; CSS colors/type/spacing/radius/shadow/layout/timing evidence; static utility classes; media query candidates; layout hints; theme and reduced-motion indicators; component/route candidates; and snapshot fingerprint. Supports common React/Next/Vite, Vue/Nuxt, Svelte/SvelteKit, Astro and static HTML/CSS evidence. Framework-specific state or routes require host verification; comments, computed dynamic styles, CSS cascade, JSX dynamic classes and runtime data are not fully resolved.

## Demonstration

examples/retrofit-demo/before and after contain an original working task board. After changes CSS presentation using the original tokens; markup and logic files are byte-identical. Run `python scripts/browser_qa.py` with Playwright Chromium installed to exercise the actual user paths and viewport checks. Browser tests in CI are separate from the static/SDK tests. This example is not a claim of compatibility with every app.
