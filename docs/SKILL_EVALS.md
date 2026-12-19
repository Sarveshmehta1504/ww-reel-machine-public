# Skill Evaluations (`SKILL_EVALS.md`)

Recorded eval suites for all 11 audited skills (`evals/<skill>/evals.json`, 3 evals each):

| Skill | Eval File | Prompts | Verification | Status |
|---|---|---:|---|---|
| `web-wizard-reel-machine` | `evals/web-wizard-reel-machine/evals.json` | 3 | `tests/test_phase0_clean.py`, `tests/test_phase2_truth.py` | PASS |
| `reel-director` | `evals/reel-director/evals.json` | 3 | `tests/test_routes.py`, `tests/test_director.py` | PASS |
| `creative-director` | `evals/creative-director/evals.json` | 3 | `tests/test_phase3_brief.py` | PASS |
| `asset-factory` | `evals/asset-factory/evals.json` | 3 | `tests/test_phase4_assets.py` | PASS |
| `puppet-render` | `evals/puppet-render/evals.json` | 3 | `tests/test_phase5_6_7.py` | PASS |
| `boris-3d` | `evals/boris-3d/evals.json` | 3 | `reel.py routes --check` (`R4`), `runs/bespoke3/03_sculta_3d_thriller` | PASS |
| `sculta` | `evals/sculta/evals.json` | 3 | `reel.py routes --check` (`R4`), `tests/test_phase4_assets.py` | PASS |
| `in-this-town` | `evals/in-this-town/evals.json` | 3 | `reel.py routes --check` (`R3`) | PASS |
| `astra-edits` | `evals/astra-edits/evals.json` | 3 | `reel.py routes --check` (`R5`) | PASS |
| `dark-history-reel` | `evals/dark-history-reel/evals.json` | 3 | `tests/test_phase3_brief.py`, `tests/test_voices.py` | PASS |
| `youtube-system` | `evals/youtube-system/evals.json` | 3 | `tests/test_yt_system.py`, `reel.py routes --check` (`R9`) | PASS |
