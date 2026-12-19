
## HOUSE STYLE - READ `editing-style.md` FIRST, EVERY TIME

This project uses the `/smooth-recut` doctrine in `editing-style.md`. It **overrides** the generic
motion guidance in the HyperFrames skills. Three eases (`snapOut`, `mid`, `exitIn`) plus `drift`,
overlapping null wrappers, word ramps, 5-frame opacity, subtle shadows, Inter/SF Pro type, the Apple
palette and 5-9 % zooms are the smooth motions. Generic defaults (power2 fades, back.out pops, big
blurs, crossfades, idle wobble, camera shake) are sloppy goop and are banned here.

Motion helpers live in `motion/smooth.js` (`window.SMOOTH`). Verify with
`npx hyperframes snapshot . --at …` before any full render.
