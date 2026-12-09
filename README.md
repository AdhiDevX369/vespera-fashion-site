# VESPERA · scroll fashion site

A one-page, scroll-driven site for a fictional evening-wear house. Scrolling zooms
through five scenes, each one hidden inside the frame of the one before
(street window, atelier mirror, velvet doorway, theatre, stage).

**Live:** https://adhidevx369.github.io/vespera-fashion-site/

Built with the [frame-within-frame](https://github.com/AdhiDevX369/frame-within-frame) Claude Code skill.
How it was made: [I built a website you walk into](https://adithyabandara.medium.com/i-built-a-website-you-walk-into-five-ai-images-one-scroll-no-video-a748a6cdccec).

## Open it

Double-click `index.html`, or serve the folder:

    npx serve .

## What is here

- `index.html`, `scrollcraft.css`, `scrollcraft.js`: the page and the scroll-craft engine
- `assets/l1.jpg` to `l5.jpg`: the five scenes the page uses
- `src/`: the original PNGs from Nano Banana 3 (via OpenRouter)
- `tools/`: image generation (`or-image.mjs`, needs `OPENROUTER_API_KEY`), alignment, and the smoothness check
- `BRIEF.md`: the creative brief
