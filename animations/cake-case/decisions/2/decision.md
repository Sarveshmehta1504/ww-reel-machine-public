# Director Decision: 3D comedy skit revealing an accidental noindex directive in a bakery
- **Format**: `dialogue_comedy` | **Goal**: `leads` | **Language**: `hi` | **Confidence**: `0.78`
- **Primary Route**: `R15 toy_bakery_3d` (score 0.917)
- **Voice**: `hm_omega` (`kokoro-v1.0`, fallback `None`)
- **Render** depends on local CPU speed.

## Beat Plan
- Beat 1 (`hook_setup`): **R15 toy_bakery_3d** (score 0.917)
- Beat 2 (`escalation_1`): **R15 toy_bakery_3d** (score 0.917)
- Beat 3 (`escalation_2`): **R15 toy_bakery_3d** (score 0.917)
- Beat 4 (`twist_payoff`): **R15 toy_bakery_3d** (score 0.917)
- Beat 5 (`cta`): **R15 toy_bakery_3d** (score 0.917)

## Runners-Up
- **R2 toon_2d** (score 0.875): lower concept fit for dialogue_comedy (0.88 vs 0.99, -0.042 total)
- **R3 town_3d** (score 0.863): lower concept fit for dialogue_comedy (0.91 vs 0.99, -0.054 total)

## What Would Change This Decision
- If the primary route doctor fails, beats fall back to the highest-scoring available route.
