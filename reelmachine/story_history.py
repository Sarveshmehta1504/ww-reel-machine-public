"""Permanent, client-specific story checks before generation. No posting or network."""
import json
import re
from pathlib import Path

from .novelty import _tokens, _jaccard
from .util import ROOT


def story_text(script):
    # A common brand sign-off is expected across campaigns.
    beats = [str(b.get("vo") or b.get("cap") or "") for b in script.get("beats", [])
             if b.get("vis") not in ("end", "cta", "cta_v2")]
    return " ".join(str(x) for x in [script.get("title", ""), script.get("concept", ""), *beats] if x)


def conflicts(client, script, run_dir, root=ROOT):
    folder = root / "clients" / client
    registry = folder / "story_history.json"
    if not registry.exists():
        return []
    current = Path(run_dir).resolve()
    text = story_text(script)
    hits = []
    for record in json.loads(registry.read_text(encoding="utf8")):
        if record.get("run") and (root / record["run"]).resolve() == current:
            continue
        if (record["id"] == script.get("concept_id") or
                any(re.search(pattern, text, re.I) for pattern in record.get("patterns", []))):
            hits.append(f"{record['id']} ({record['sources']})")
    paths = set((root / "runs" / client).rglob("script.json"))
    if client == "krishna-jewellers":
        paths.update((root / "runs").glob("krishna_viral_*/script.json"))
    tokens = _tokens(text)
    hook = _tokens((script.get("beats") or [{}])[0].get("vo", ""))
    for path in sorted(paths):
        if path.parent.resolve() == current:
            continue
        old = json.loads(path.read_text(encoding="utf8"))
        old_hook = _tokens((old.get("beats") or [{}])[0].get("vo", ""))
        if ((script.get("concept_id") and old.get("concept_id") == script["concept_id"]) or
                (len(hook) >= 4 and _jaccard(hook, old_hook) >= .75) or
                (len(tokens) >= 5 and _jaccard(tokens, _tokens(story_text(old))) >= .68)):
            hits.append(str(path.relative_to(root)))
    return hits


def require_fresh(client, script, run_dir):
    matches = conflicts(client, script, run_dir)
    if matches:
        raise ValueError("Previously used story. Choose a new premise. Matches " + ", ".join(matches))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client")
    parser.add_argument("script", type=Path)
    args = parser.parse_args()
    require_fresh(args.client, json.loads(args.script.read_text(encoding="utf8")), args.script.parent)
    print("No registered story or script similarity match.")
