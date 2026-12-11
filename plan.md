# Living cognitive field

Extend the existing experience-first GitHub Pages site without changing hosting, DNS, framework, identity metadata or credential records. Keep the dark green/mint editorial design and restrained warm highlights.

A visitor can manipulate the six-stage model, alter illustrative noise and feedback rules, choose Quiet or Explore, focus the existing model without a modal, and download or replay their visual trace. All experiment state remains in browser memory; share links contain only bounded numeric settings and a stage identifier. No AI APIs, accounts, analytics, paid backend or media downloads.

Use one Three.js scene and the existing 2D fallback with equivalent outcomes. Suspend rendering offscreen/hidden and render on changes while paused. Reduced motion starts paused and suppresses new decorative transitions. All controls have native labels, keyboard support and 44px touch targets. The static worked example and identity/source links stay readable without JavaScript.

## Structure

- index.html: existing content, field section, progressive enhancement, WebGL/2D rendering and model controls.
- assets/field-lab.js: bounded local state, controls, explanatory result, SVG export and replay links.
- assets/field-lab.css: scoped interaction layout and focus view.
- tools/check_living_field.cjs: persistent browser behavior regressions.
- Existing tools/build_identity.py and validators retain generated identity continuity.

Prioritize responsive graph and signal experiment, then trace export. Audio remains omitted from this release: optional sound is not required for a complete experience.
