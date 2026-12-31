# Existing-project enhancement demonstration

Open either before/index.html or after/index.html in a browser. Both are original, functioning task-board implementations with identical markup and JavaScript. The after changes only the CSS presentation, derives spacing/radius/visual effects from existing tokens, and implements responsive and reduced-motion refinements. No new dependencies, backend or application state changes. The task data is fictional and held in memory.

Run the browser test script from the repository:
python scripts/browser_qa.py

Run the local audit before and after:
python scripts/analyze_project.py examples/retrofit-demo/before --goal "Improve the visual hierarchy and subtle interaction feedback"
python scripts/analyze_project.py examples/retrofit-demo/after
