"""Idempotent, resumable stages. runs/<client>/<date>/slot<N>/state.json."""
import datetime, pathlib
from .util import ROOT, read_json, write_json, log, redact


class Run:
    def __init__(self, client, date, slot=0):
        self.client, self.date, self.slot = client, date, slot
        self.dir = ROOT / "runs" / client / date / f"slot{slot}"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.path = self.dir / "state.json"
        self.state = read_json(self.path, {"client": client, "date": date, "slot": slot, "stages": {}})

    def save(self):
        write_json(self.path, self.state)

    def stage(self, name, fn, outputs=(), force=False):
        """Run fn() unless a previous run completed this stage and its outputs still exist. Returns fn's JSON-able result."""
        st = self.state["stages"].get(name, {})
        if not force and st.get("status") == "ok" and all((self.dir / o).exists() for o in outputs):
            log(self.client, "stage_skipped", stage=name, reason="already done")
            return st.get("result")
        log(self.client, "stage_start", stage=name)
        try:
            res = fn()
        except Exception as e:
            self.state["stages"][name] = {"status": "failed", "error": redact(f"{type(e).__name__}: {e}"), "at": datetime.datetime.now().isoformat(timespec="seconds")}
            self.save(); log(self.client, "stage_failed", stage=name, error=str(e)); raise
        self.state["stages"][name] = {"status": "ok", "result": res, "at": datetime.datetime.now().isoformat(timespec="seconds")}
        self.save(); log(self.client, "stage_ok", stage=name)
        return res

    def invalidate_from(self, name, order):
        """Force re-run of `name` and everything after it (used by Redo)."""
        for s in order[order.index(name):]:
            self.state["stages"].pop(s, None)
        self.save()
