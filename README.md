<p align="center"><img src="assets/hero.svg" alt="DesignTuneKit: tune the design you have, build the one you don't" width="100%"></p>

<p align="center">
<a href="https://github.com/shobhit-pixel/design-tune-kit-skills/releases/latest"><img src="https://img.shields.io/github/v/release/shobhit-pixel/design-tune-kit-skills?label=release" alt="Latest release"></a>
<a href="https://designtunekit.shobhit.tech/"><img src="https://img.shields.io/badge/docs-website-3552d1" alt="Documentation website"></a>
<a href="https://github.com/shobhit-pixel/design-tune-kit-skills/actions/workflows/validate.yml"><img src="https://github.com/shobhit-pixel/design-tune-kit-skills/actions/workflows/validate.yml/badge.svg" alt="Validation status"></a>
<a href="https://github.com/shobhit-pixel/design-tune-kit-skills/actions/workflows/pages.yml"><img src="https://github.com/shobhit-pixel/design-tune-kit-skills/actions/workflows/pages.yml/badge.svg" alt="Website deployment status"></a>
<a href="#install-the-skills"><img src="https://img.shields.io/badge/install-npx%20skills%20add-1f2937" alt="Install with npx skills add"></a>
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
<img src="https://img.shields.io/badge/Agent%20Skills-34-3552d1" alt="34 Agent Skills">
<img src="https://img.shields.io/badge/DesignTuneKit%20API%20key-not%20needed-2e7d32" alt="No DesignTuneKit API key needed">
</p>

```sh
npx skills add shobhit-pixel/design-tune-kit-skills
```

**Website and documentation: [designtunekit.shobhit.tech](https://designtunekit.shobhit.tech/)**

### Using ChatGPT or another chat app?

The command above is for a **terminal with Node.js and a supported coding agent**, not a message to a normal AI chatbot. A newly published repository may also be absent from public web search. If your chat cannot open GitHub or run a terminal, use the **[downloadable public chat reference](https://designtunekit.shobhit.tech/chat-guide.md)** instead. It contains all 34 public skill instructions and their supporting Markdown references.

1. Download the Markdown file and attach it to your AI chat.
2. Paste this prompt: Use the attached DesignTuneKit public reference for this task. Start with master-creative-production, select relevant specialist skills and read their references as needed. If an existing project is provided, inspect it first and preserve its behavior and design tokens unless I explicitly request a redesign. Report only checks you actually performed. Do not claim an installation or MCP connection unless it is verified.
3. Provide your project files or screenshots if the chat cannot access them.

If the download is unavailable, open the [entry skill directly](https://github.com/shobhit-pixel/design-tune-kit-skills/blob/main/skills/master-creative-production/SKILL.md) and follow the relevant public skill references. Chat-based reference use does not automatically install a skill or connect the local MCP server. Eligible ChatGPT workspaces may use the native Skills upload interface, depending on account settings. No DesignTuneKit API key is needed; the AI product's own limits and billing apply.

## What it does

Coding agents tend to restyle every project into the same look, or rebuild things that already work. DesignTuneKit gives them a different habit: **inspect first, reuse what is there, change presentation only, and prove it still works.**

- **34 Agent Skills** for design, frontend, animation, existing-project enhancement and media production. Plain Markdown, usable with no server.
- **Optional local MCP server** that profiles a project, plans an enhancement, compares before and after, and searches an offline knowledge base.
- **Free.** No DesignTuneKit API key, account, hosting or billing. Your AI agent and its model keep their own pricing.

<p align="center"><img src="assets/workflow.svg" alt="Existing-project workflow: inspect, baseline, plan, change, compare, verify, report" width="100%"></p>

## Two workflows

| Enhancing a working project | Creating a new one |
|---|---|
| No new-project questionnaire | Questions only where the answer changes the result |
| Reads framework, components, tokens, themes, motion and test commands | Settles audience, goal, features and assets |
| Records behavior before changing anything | Compares directions, then prototypes the riskiest part |
| Keeps routes, data, auth, payments and validation | Builds working journeys, not mock-ups |
| Compares, retests and reports what was not checked | Tests and delivers with known limits |

## Before and after

Original sample projects with before and after versions written for this repository. They show the kind of change the skills ask for; they are not recordings of agent runs (see [compatibility](#compatibility) for those). Each existing-project pair passes the same [behavior test](scripts/demo_qa.py) before and after.

| Dashboard, CSS only | React app, existing tokens applied |
|---|---|
| <img src="assets/dashboard.gif" alt="Task dashboard before and after" width="420"> | <img src="assets/react.gif" alt="React seed library before and after" width="420"> |
| [Still: before](assets/dashboard-before.png) · [after](assets/dashboard-after.png) | [Still: before](assets/react-before.png) · [after](assets/react-after.png) |

| Vue app, its own brand tokens | Svelte app, theme file only |
|---|---|
| <img src="assets/vue-before.png" alt="Vue room booking before" width="205"> <img src="assets/vue-after.png" alt="Vue room booking after" width="205"> | <img src="assets/svelte-before.png" alt="Svelte reading tracker before" width="205"> <img src="assets/svelte-after.png" alt="Svelte reading tracker after" width="205"> |

| Motion and scrolling | Accessibility and responsiveness, 360px |
|---|---|
| <img src="assets/motion.gif" alt="Sections arriving while scrolling" width="420"> | <img src="assets/accessibility-before.png" alt="Form before: overflows the screen" width="205"> <img src="assets/accessibility-after.png" alt="Form after: fits with labels" width="205"> |
| [Still image](assets/motion-still.png) · content stays visible under reduced motion | Submit script unchanged |

Also included: a [new website](demos/new-site/index.html) built from scratch and a [product video plan](demos/video-plan/PLAN.md). The video plan is guidance; DesignTuneKit does not render video.

## Install the skills

Needs Node.js 22.20 or newer for the [skills installer](https://github.com/vercel-labs/skills). Run inside your project.

```sh
# choose skills and agents interactively
npx skills add shobhit-pixel/design-tune-kit-skills

# everything, for one agent
npx skills add shobhit-pixel/design-tune-kit-skills --skill '*' --agent claude-code

# one skill
npx skills add shobhit-pixel/design-tune-kit-skills --skill existing-project-tuning

# for your user account instead of one project
npx skills add shobhit-pixel/design-tune-kit-skills --global

# see what is available, or what is installed
npx skills add shobhit-pixel/design-tune-kit-skills --list
npx skills list
```

### Update and uninstall

```sh
npx skills update               # update installed skills
npx skills remove               # choose skills to remove
npx skills remove gsap          # remove one
claude mcp remove design-tune-kit   # or your agent's equivalent
```

Then delete the cloned folder if you installed the MCP server.

**No Node.js?** Clone the repository and run `python scripts/install_skills.py claude --project /path/to/project --apply` (or `codex`), or copy any folder from [`skills/`](skills) into your agent's skills directory.

## Optional local MCP server

Needs Python 3.11+.

```sh
git clone https://github.com/shobhit-pixel/design-tune-kit-skills.git
cd design-tune-kit-skills
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
claude mcp add --scope user --transport stdio design-tune-kit -- "$PWD/.venv/bin/python" "$PWD/run_server.py"
```

Windows PowerShell and other clients: [MCP setup](docs/mcp-setup.md).

## Compatibility

Three levels are used: **verified** means the agent ran real tasks and the output was checked in a browser; **documented** means the steps follow the vendor's documentation and were not run inside the agent; **not verified** means no configuration is offered.

| Agent | Skills | Local MCP |
|---|---|---|
| Claude Code 2.1.331 | Verified | Verified |
| Codex CLI 0.180.0 | Verified | Verified |
| Cursor | **Not tested.** Installer writes to the documented folder | **Not verified** |
| GitHub Copilot | **Not tested.** Installer writes to the documented folder | Documented, **not tested** |
| Gemini CLI | **Not tested.** Installer writes to the documented folder | Documented, **not tested** |

What was run, on Windows 11 with each agent's headless mode:

| Task | Claude Code | Codex |
|---|---|---|
| New website, skills only | passed | passed |
| New website, with MCP | passed | passed |
| Existing Vue app, skills only | passed | passed |
| Existing Svelte app, with MCP | passed | passed |
| Existing React app, skills only | passed, with a layout flaw | passed |
| Existing React app, with MCP | passed, with a layout flaw | passed |

"Passed" means the app built, its behavior test passed at 320px and 1280px, dependencies were unchanged and there were no page errors or external requests. For new websites it means the form validated and submitted, nothing overflowed and nothing external loaded. It is not a judgment of design quality, and each task was run once, so expect variation.

- **Layout flaw:** both Claude Code React results left white strips beside the page at desktop width. Claude Code had no shell in these runs and could not look at its own output. Look at the result yourself.
- **Skill selection is the agent's choice.** In an earlier round, with shorter skill descriptions, Claude Code picked a skill in only one of four runs. Name the skill if it does not.
- **A connected server is not a used server.** In one earlier Claude Code run the server was connected and never called; the skill wording was changed and the task re-run. Ask for the tools by name if you want them.
- **Codex:** its first three snapshot calls in one run were malformed and rejected before it succeeded. On Windows its sandbox must be allowed to write to the project.

Other agents that read the Agent Skills format may work; they have not been checked.

## Skill catalogue

34 skills. Each works without the MCP server and has its own existing-project steps. Install any one with `--skill NAME`.

### Design and frontend

| Skill | What it does |
|---|---|
| [`accessibility`](skills/accessibility/SKILL.md) | Build or repair accessible interfaces: semantics, keyboard, focus, contrast, forms, dialogs and reduced motion. |
| [`color-systems`](skills/color-systems/SKILL.md) | Build or extend semantic color tokens with light and dark themes and verified contrast. |
| [`component-design`](skills/component-design/SKILL.md) | Design and enhance reusable components with complete states and stable APIs. |
| [`creative-direction`](skills/creative-direction/SKILL.md) | Turn a brief, or an existing product's identity, into a specific visual and motion direction. |
| [`frontend-engineering`](skills/frontend-engineering/SKILL.md) | Implement interfaces with clear state, semantic markup and maintainable styling. |
| [`master-creative-production`](skills/master-creative-production/SKILL.md) | Entry point for new creative projects and for improving working websites, apps and video. |
| [`responsive-design`](skills/responsive-design/SKILL.md) | Make layouts work from phones to wide screens with fluid grids, container queries and touch-friendly controls. |
| [`typography`](skills/typography/SKILL.md) | Choose and apply a readable type system: families, scale, rhythm and loading. |
| [`ui-ux-design`](skills/ui-ux-design/SKILL.md) | Design clear flows, hierarchy, states and copy. |
| [`website-performance`](skills/website-performance/SKILL.md) | Measure and improve loading, responsiveness and layout stability. |
| [`website-production`](skills/website-production/SKILL.md) | Use this whenever asked to build or create a website, web page or landing page, including small single-page sites with forms. |

### Animation and interaction

| Skill | What it does |
|---|---|
| [`css-animation`](skills/css-animation/SKILL.md) | Animate with native CSS transitions, keyframes and scroll-driven timelines. |
| [`gsap`](skills/gsap/SKILL.md) | Integrate and debug GSAP timelines and ScrollTrigger with clean teardown. |
| [`microinteractions`](skills/microinteractions/SKILL.md) | Design feedback for buttons, toggles, inputs, saves and status changes. |
| [`motion-design`](skills/motion-design/SKILL.md) | Define and apply a coherent motion system: purpose, timing, easing, choreography and reduced motion. |
| [`motion-for-react`](skills/motion-for-react/SKILL.md) | Use the Motion library (formerly Framer Motion) in React for layout, presence and gesture animation. |
| [`page-transitions`](skills/page-transitions/SKILL.md) | Add route and view transitions that keep navigation, history and focus intact. |
| [`scroll-storytelling`](skills/scroll-storytelling/SKILL.md) | Tell a story as the user scrolls, with native scrolling preserved. |
| [`threejs-webgl`](skills/threejs-webgl/SKILL.md) | Add 3D and shader scenes to websites with fallbacks, resource budgets and cleanup. |

### Existing-project enhancement

| Skill | What it does |
|---|---|
| [`design-consistency-review`](skills/design-consistency-review/SKILL.md) | Audit an existing interface for drift in color, type, spacing, radius, components and motion, then fix it with approval. |
| [`design-system-adaptation`](skills/design-system-adaptation/SKILL.md) | Infer an existing project's visual system and make new or changed UI match its real tokens, typography, spacing, themes, components and motion. |
| [`existing-project-tuning`](skills/existing-project-tuning/SKILL.md) | Use this first whenever asked to improve, restyle, polish, redesign, modernise or animate a website or app that already exists, even for a small visual change such as hover or press feedback. |
| [`motion-enhancement`](skills/motion-enhancement/SKILL.md) | Add purposeful animation and scrolling polish to a working website or app using its existing motion stack. |
| [`regression-verification`](skills/regression-verification/SKILL.md) | Verify behavior, responsive views, accessibility and architecture after design changes, comparing actual before and after results. |
| [`ui-modernization`](skills/ui-modernization/SKILL.md) | Refresh a dated but working interface incrementally without rewriting it. |

### Media production

| Skill | What it does |
|---|---|
| [`ai-video-prompting`](skills/ai-video-prompting/SKILL.md) | Write shot-level prompts for text-to-video and image-to-video models, keeping subjects and style consistent. |
| [`cinematography`](skills/cinematography/SKILL.md) | Plan framing, lens, camera movement and lighting for filmed or generated shots. |
| [`colour-grading`](skills/colour-grading/SKILL.md) | Correct and grade video so shots match and the look serves the story. |
| [`creative-quality-assurance`](skills/creative-quality-assurance/SKILL.md) | Review a finished or changed website, app or video against its brief with real evidence. |
| [`editing`](skills/editing/SKILL.md) | Structure and pace video edits: story order, cuts, rhythm, captions and versions. |
| [`motion-graphics`](skills/motion-graphics/SKILL.md) | Plan and build animated titles, diagrams, lower thirds and product explainers. |
| [`sound-design`](skills/sound-design/SKILL.md) | Plan and mix voice, music, effects and silence. |
| [`storyboarding`](skills/storyboarding/SKILL.md) | Turn a script or idea into timecoded shot cards and boards. |
| [`video-production`](skills/video-production/SKILL.md) | Plan and produce commercials, explainers and creative video from brief to verified export. |

3D website experiences are covered by `threejs-webgl`, and component enhancement by `component-design`.

## Example prompts

- "Improve my existing dashboard's hierarchy and spacing. Keep the brand, data and routes."
- "Add restrained scroll motion to this landing page using what is already installed."
- "Fix the keyboard and mobile problems on this form without redesigning it."
- "Build a new website for a small clinic. Ask me only what you need."
- "Plan a 20 second product video for this app and list the assets I need."

## Existing-project example

> Improve the visual design and hover feedback of this working app. Keep every feature working, keep the brand colors, and do not add dependencies.

The skills have the agent inspect the framework, tokens and components, change presentation within them, and report what it could not check. Run your own tests and read the diff.

## Privacy and security

The server is local, read-only and offline while serving. Scanning a project is opt-in and excludes secrets and backend folders on a best-effort basis. Your agent may send what it reads to its model provider. Details: [privacy](PRIVACY.md) and [security](SECURITY.md).

## FAQ

**Is it really free?** DesignTuneKit is: it is MIT licensed, with no account, subscription, hosted backend or API key of its own. Other things you use with it can cost money:

| What | Cost |
|---|---|
| DesignTuneKit skills, MCP server and documentation | Free |
| Your AI coding agent and the model behind it | Set by that vendor; may need a paid plan or usage billing |
| Image, video or audio generation tools, if a media task uses one | Set by that vendor |
| Libraries and assets you add to your project | Their own licenses and prices |

Installing needs a network connection to download from GitHub, npm and PyPI. The MCP server itself makes no network connection while serving.

**Do I need the MCP server?** No. Skills work alone; the server adds scanning, planning and search.

**Will it change my backend?** The skills instruct the agent not to. The agent makes the edits, so review its diff and run your tests.

**Can others see how the skills work?** Yes. Anything installed locally can be read.

## Troubleshooting

| Problem | Try |
|---|---|
| `npx skills` fails to start | `node --version` must be 22.20 or newer |
| Skills do not appear | `npx skills list`, check the folder you installed in, restart the agent |
| Server does not connect | Use absolute paths to the virtual environment's Python and `run_server.py` |
| Server prints nothing when run by hand | Expected: it waits for an MCP client |

## Tests and limits

`python -m unittest discover -s tests -v` covers skill metadata, the server over real stdio and the project scanner. `scripts/demo_qa.py`, `scripts/browser_qa.py` and `scripts/site_qa.py` run real Chromium checks. See the badge above for the current cross-platform result.

The scanner is static: it flags CSS-in-JS for the agent to inspect but does not evaluate styles computed by JavaScript, resolve the CSS cascade or follow runtime state. Firefox, Safari, physical touch devices and screen readers have not been tested.

## Contributing, license, changelog

Released under the [MIT license](LICENSE), copyright shobhit-pixel and DesignTuneKit contributors. Dependencies keep their own licenses: see [third-party notices](THIRD_PARTY_NOTICES.md).

[Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Security reporting](SECURITY.md)
