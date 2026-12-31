# Director Decision: Agency product montage showing a post become a cake ordering flow
- **Format**: `product_showcase` | **Goal**: `leads` | **Language**: `hi` | **Confidence**: `0.73`
- **Primary Route**: `R16 studio_photo_motion` (score 0.882)
- **Voice**: `hm_omega` (`kokoro-v1.0`, fallback `None`)
- **Render** depends on local CPU speed.

## Beat Plan
- Beat 1 (`hero_hook`): **R16 studio_photo_motion** (score 0.882)
- Beat 2 (`feature_1`): **R16 studio_photo_motion** (score 0.882)
- Beat 3 (`feature_2`): **R16 studio_photo_motion** (score 0.882)
- Beat 4 (`demo_proof`): **R16 studio_photo_motion** (score 0.882)
- Beat 5 (`cta`): **R16 studio_photo_motion** (score 0.882)

## Runners-Up
- **R5 astra_3d** (score 0.872): lower concept fit for product_showcase (0.94 vs 0.99, -0.01 total)
- **R1 code_motion** (score 0.828): lower concept fit for product_showcase (0.75 vs 0.99, -0.054 total)

## What Would Change This Decision
- If the primary route doctor fails, beats fall back to the highest-scoring available route.
