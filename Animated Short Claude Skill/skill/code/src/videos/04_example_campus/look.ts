// 04 dantzig (look copied from 03 v12): interiors (classroom, apartment, office) are practical-lit; night via MOOD (0 day .. 1 blue night).
// Look settings start from video 2's final v9 (references/09_AFTER_V6.md); measure again before changing any.
import type {Tod} from '../../engine/look/look';
import {shotAt} from '../../engine/core/clock';
import {SHOT_REAL} from './timeline';
const IN = ['hook', 'weird', 'nights', 'wife', 'cracks', 'drop', 'leave', 'weeks', 'yousee', 'famous', 'nobody'];
export const TOD: [number, Tod][] = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]).map(([n, t]) => [t, IN.includes(n) ? 'workshop' : n === 'ending' ? 'golden' : 'day'] as [number, Tod]);
export const INTERIOR = {shots: IN, centre: [0, -50] as [number, number], pool: [-0.2, 0, -50.4] as [number, number, number],
  lamp: [0.2, 2.7, -49.6] as [number, number, number], lampPt: [-2.1, 1.3, -52.0] as [number, number, number], cool: [2.6, 1.0, -48.2] as [number, number, number], warm: [0, 2.5, -50] as [number, number, number]};
const NIGHT: Record<string, number> = {nights: 0.5, wife: 0.5, cracks: 0.45};
/** night mood 0..1 (0 = none) */
export const MOOD = (f: number) => NIGHT[shotAt(f).name] ?? 0;
/** v2 (measured): Neutral tone map off -> highlight area 2.8 -> 5.9 % (Rick's Clips 7.6 %), brightness 38.9 -> 43.9 (RC 47.3) on the same 10 frames */
export const TONE = false;
/** v3 (measured): wider, longer-reaching world ink + lines on concave joins; ink lines 0.5 -> 0.7 % on 10 full-HD frames (RC 1.4); the rest is set detail (set.tsx v3 dressing) */
export const INK = {widthNear: 6, widthFar: 4.6, concaveGain: 0.6, farOpacity: 0.85, fadeNear: 18, fadeFar: 30};
/** v4 (measured): depth-of-field blur was erasing background lines in close-ups; blur 0.47 -> 0.1: ink 0.35 -> ~0.75 % on the hotel close-ups */
export const DOF = 0.1;
/** v5 (measured): the grade's vignette dimmed line contrast at the frame edges (ink 0.87 -> 1.03 % median on 6 test frames with it off);
 *  slightly deeper low-mids (SH) keep brightness/shadow where they were. */
export const VIG = 0;
export const SH = 0.86;   // v9: the S-curve + black point do the darkening now
/** v6 (measured on the 20 moments): our darks were lifted (luma p5-p30 0.12-0.32 vs RC 0.08-0.26). Darker low-mids (SH) + darker
 *  mid-darks (MD): shadow 36.6 -> ~43 % (sh .9/md .18: 40.6, sh .8/md .26: 46.3) without adding highlights or much contrast. */
export const MD = 0;   // v7: reverted - it darkened the characters' clothing (0.40 -> 0.32) and turned their soft shading into dark smears
/** v7 (user: "shadows under body and objects look unnatural"): the AO pass reached 0.9 m and painted wide smoky smears under bodies and
 *  props (most of v6's extra shadow area came from them). Tight contact shadows only: radius 0.9 -> 0.35 m, strength 1 -> 0.6.
 *  World lights x0.6 (cut-out characters are unlit, so only the set darkens; clothing stays at its v5 colour). */
export const AO = 0.6;
export const AOR = 0.35;
export const WORLD = 0.6;
/** v8 (user: "colours look off / less saturated than RC"): 9 of 14 shots used the kit's 'workshop' preset, built for a dim moody
 *  workshop - mid saturation 1.05 (day 1.4), warm hues -42 %, blue shadow tint - under amber #ffcf8a lamps: one muddy warm family.
 *  Near-white lamps + interior saturation/vibrance (20 moments: sat p90 63.7 -> 73.1, RC 75.9). */
export const LAMP = '#fff0dc';
export const GRADE_V8 = {workshop: {sat: [1.0, 1.25, 0.95], tintS: [0.0, 0.0], tintM: [0.004, -0.01], tintH: [0.0, -0.01]}};
/** v9 (user: "RC blacks feel pitch black, reds feel red"; measured 20 moments vs RC: luma p1 10.9 vs 8.4, contrast 21.3 vs 23.7,
 *  bright-area chroma 33 vs 11 with a warm cast Cr 6.7 vs 2.4). Pure black point, an S-curve (deeper low-mids, brighter upper-mids),
 *  denser mids, cleaner neutral highlights (warm cast pulled out of the brights). */
const S9 = {ky: [0.0, 0.075, 0.245, 0.55, 0.85, 0.96, 1], sat: [1.0, 1.18, 0.72], tintS: [0.006, 0.0], tintM: [0.012, -0.026], tintH: [0.012, -0.03]};
export const GRADE = {workshop: S9, day: {...S9, ky: [0.0, 0.075, 0.23, 0.52, 0.81, 0.945, 1]}, golden: {...S9, sat: [1.05, 1.3, 0.9], tintH: [0.0, -0.004]}};
export const BLACK: [number, number, number] = [0.0, 0.0, 0.006];
export const COLOUR = {workshop: {vib: [0.2, 0.08, 0.3, 0.5], hue: [0.6, -0.15, 0.05, -0.3], hue2: [0.0, 0.85]}};
