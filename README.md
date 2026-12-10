# VESPERA · scroll fashion site

A one-page, scroll-driven site for a fictional evening-wear house. Scrolling zooms
through five scenes, each one hidden inside the frame of the one before
(street window, atelier mirror, velvet doorway, theatre, stage).

**Live:** https://adhidevx369.github.io/vespera-fashion-site/

Built with the [frame-within-frame](https://github.com/AdhiDevX369/frame-within-frame) Claude Code skill.
How it was made: [I built a website you walk into](https://adithyabandara.medium.com/i-built-a-website-you-walk-into-five-ai-images-one-scroll-no-video-a748a6cdccec).

## After the flight

- **Showcase**: three models (Anaya, Meera, Isha), four looks each. Pick a look and
  the outfit changes in place with a top-to-bottom wipe; every look is an edit of
  the same photograph, so the pose and the set line up.
- **Closet**: a pinned walk-in closet holding the collection: six showcase gowns on the rail, the Soirée clutch on the jewel island and Nocturne, Atelier and Crescent on the bag wall. Scrolling walks the camera to each piece in turn (11 stops) with a spotlight and a card for that piece: Try it on for gowns, Enquire for bags and jewels.
- **About**: the atelier story, with the head cutter and the hand-finished hem.
- **Fitting**: book a private fitting.

## Open it

Double-click `index.html`, or serve the folder:

    npx serve .

## What is here

- `index.html`, `scrollcraft.css`, `scrollcraft.js`: the page and the scroll-craft engine
- `assets/l1.webp` to `l5.webp` (`-m` = phone set): the five scenes the page uses
- `assets/looks/`: twelve showcase looks (`-m` = phone size), `assets/about-*.webp`
- `src/`: the original PNGs from Nano Banana 3 (via OpenRouter)
- `tools/`: image generation (`or-image.mjs`, needs `OPENROUTER_API_KEY`), alignment, and the smoothness check
- `BRIEF.md`: the creative brief
