# Architecture of cognitive engineering

An experience-first, single-page portfolio for **G. K. M. Jarif Ur Rahim**, published with GitHub Pages and intended for `https://www.jarifurrahim.one/`.

## Experience

The page leads with an interactive, six-part model—question, signal, model, interface, feedback, and impact—then lets visitors test orientation, clarity, and agency lenses, move through a working pattern, and inspect selected project records. It keeps the architect's biography secondary to the visitor journey.

The visual model uses Three.js when WebGL is available and falls back to a 2D canvas. Labeled controls provide an accessible alternative to dragging; reduced-motion preferences are respected. There is no autoplay audio, sign-in requirement, or analytics tracking script.

The perspective exercise uses a transparent photographic cutout and a stylized portrait supplied by the architect, with native expandable notes that also work without JavaScript. Supported browsers add a small scroll-linked positioning effect to the cutout; opening the other portrait's note gently brings that image into focus. Both remain static under reduced motion, and the cutout remains static where scroll timelines are unavailable. Responsive image files are hosted at the site root; the original `favicon.ico` remains in use.

## Status and source links

- **AgentOS:** public Python prototype / open-source repository: <https://github.com/JarifUrRahim/AgentOS>
- **Fluent Learner:** documented client delivery: <https://jarifurrahim.one/projects/fluent-learner>
- **Daily News Bagerhat:** client project case study: <https://jarifurrahim.one/projects/dailynewsbagerhat>

The site intentionally distinguishes a prototype from a documented client delivery. Project summaries are pointers to their own public sources, not independent verification of every claim.

## Search and agent-readable metadata

The repository includes a canonical URL, Open Graph/Twitter card fields, Schema.org JSON-LD, `robots.txt`, `sitemap.xml`, `llms.txt`, and `llms-full.txt`. These help describe and discover the page; they do not guarantee search ranking or AI citations.

## Publishing

GitHub Pages publishes the `main` branch from the repository root. The requested custom host is `www.jarifurrahim.one`; the apex `jarifurrahim.one` remains a separate site and will be left unchanged.
