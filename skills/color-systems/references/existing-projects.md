# Working on an existing project

## 1. Decide what kind of request this is

| Situation | Approach |
|---|---|
| Nothing exists yet | Ask only the questions that change the outcome, then build |
| Enhance a working project | Keep identity, stack and behavior; improve within them |
| Redesign it | Change presentation; confirm any brand change; keep logic and routes |
| Improve one page or component | Stay inside that scope; check other consumers of shared styles |
| Add animation | Reuse the installed motion stack; add a reduced-motion path |
| Accessibility, responsiveness or performance | Measure first, fix the specific problem |
| Extend a media workflow | Match the existing script, style, naming and delivery settings |

## 2. Inspect before editing

Repository instructions, uncommitted changes, framework, project structure, dependencies, component library and components, routes and layouts, design tokens, colors, type, spacing, grid, radii, shadows, themes and dark mode, breakpoints, motion libraries with their durations and easing, interaction patterns, accessibility behavior, and build and test commands. Inspect the rendered product when you can.

## 3. Reuse what is there

Tailwind stays Tailwind. CSS variables keep their names and values. GSAP or Motion stays the animation tool. A custom component library keeps its APIs. Light and dark themes change together. Never impose a house style.

**A redesign changes layout and hierarchy inside the same visual system.** Keep the project's typefaces, corner radius, spacing scale and palette, and read values from its theme (CSS variables, theme object or framework config) instead of writing new literals. A new typeface, hue, radius style, icon set or illustration is a brand change: ask first, and if you cannot ask, leave it out and offer it in your report.

## 4. Preserve function

**Keep existing motion, control labels and accessible names.** An enhancement adds to them or tunes them. Removing or replacing an existing effect, or renaming a control, needs to be asked for.

Do not change authentication, authorization, backend services, database models, API contracts, payments, routes, business logic, state management, form submission, validation, admin features, deployment configuration or user data as part of design work. A new dependency, framework or architectural change needs a clear reason and the user's approval.

## 5. Workflow

1. Inspect the project and settle the requested scope.
2. Capture baseline behavior and screenshots; run build and tests and note existing failures.
3. Analyze the design system. With MCP: `analyze_current_project` or `analyze_project_snapshot`.
4. Plan the change. With MCP: `plan_project_enhancement`.
5. Implement with your own editing tools, as small reversible changes.
6. Compare before and after. With MCP: `compare_project_profiles`. A clean static comparison is not a test.
7. Run functional regression checks; verify appearance, responsive widths, accessibility and motion.
8. Report exact changes, real results and remaining limitations.

A small change does not need a full redesign or exhaustive research.
