// Example scene file (scenes/s01_lighthouse.js). Copy patterns, not content.
// The narrator (cast narr) uses the seed sprites shipped with the engine; everything else is code-drawn (sets, props, text).
// Narration (example): "In 1903, a lighthouse on Grell Point moved forty metres inland. Nobody saw it happen."
import { script } from '../engine.js';

script(`
cast narr
title THE LIGHTHOUSE THAT WALKED

> In 1903, a lighthouse on Grell Point
set beach
lighthouse CR s=1.1
narr CL pose=pointR e=smug
text "1903" 30,80 c=yellow size=56
@lighthouse label 67,82 text="Grell Point" c=yellow

> moved forty metres inland.
set field
lighthouse 72 s=1
arrow 38,45 len=220
narr L pose=pointL e=shock
@inland text "40 METRES" 55,78 c=red size=52

> Nobody saw it happen.
set night
narr C size=XL e=worried
`);
