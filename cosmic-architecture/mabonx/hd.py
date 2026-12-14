"""Human Design from Astronomy Engine longitudes plus free-human-design.

The Node helper maps gates and derives the bodygraph with the MIT package on
its default astronomia backend. Strategy, signature, not-self theme, and the
incarnation-cross angle are the standard pairings for the type and profile
the package returns. Nothing here calls Swiss Ephemeris.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "hd_bodygraph.js"

TYPE_META = {
    "Manifestor": {"strategy": "To inform", "signature": "Peace", "notself": "Anger"},
    "Generator": {"strategy": "To respond", "signature": "Satisfaction", "notself": "Frustration"},
    "Manifesting Generator": {"strategy": "To respond, then inform", "signature": "Satisfaction", "notself": "Frustration"},
    "Projector": {"strategy": "Wait for the invitation", "signature": "Success", "notself": "Bitterness"},
    "Reflector": {"strategy": "Wait a lunar cycle", "signature": "Surprise", "notself": "Disappointment"},
}

ANGLE = {
    "1/3": "Right Angle", "1/4": "Right Angle", "2/4": "Right Angle", "2/5": "Right Angle",
    "3/5": "Right Angle", "3/6": "Right Angle", "4/6": "Right Angle", "4/1": "Juxtaposition",
    "5/1": "Left Angle", "5/2": "Left Angle", "6/2": "Left Angle", "6/3": "Left Angle",
}

CENTER_ORDER = ["head", "ajna", "throat", "g", "heart", "solarplexus", "sacral", "spleen", "root"]


class EngineError(RuntimeError):
    pass


def _authority_key(raw: str) -> str:
    text = (raw or "").lower()
    if "emotional" in text:
        return "Emotional"
    if "sacral" in text:
        return "Sacral"
    if "splenic" in text:
        return "Splenic"
    if "ego" in text or "heart" in text:
        return "Ego"
    if "self" in text:
        return "Self-projected"
    if "mental" in text:
        return "Mental / environmental"
    if "lunar" in text:
        return "Lunar"
    return raw or "Unknown"


def _definition_key(raw: str) -> str:
    return {
        "none": "None",
        "single": "Single",
        "split": "Split",
        "triple split": "Triple split",
        "quadruple split": "Quadruple split",
    }.get((raw or "").lower(), raw or "None")


def _activations(rows: list[dict]) -> dict:
    out = {}
    for row in rows:
        out[row["label"]] = {
            "lon": row["longitude"],
            "gate": row["gate"],
            "line": row["line"],
            "color": row["color"],
        }
    return out


def _normalize(payload: dict) -> dict:
    bg = payload["bodygraph"]
    personality = _activations(payload["personality"])
    design = _activations(payload["design"])
    p_sun, d_sun = personality["Sun"], design["Sun"]
    p_earth, d_earth = personality["Earth"], design["Earth"]
    profile = bg.get("profile") or f"{p_sun['line']}/{d_sun['line']}"
    type_name = bg["type"]
    meta = TYPE_META[type_name]
    defined = [c for c in CENTER_ORDER if c in set(bg.get("definedCenters") or [])]
    open_centers = [c for c in CENTER_ORDER if c not in set(defined)]
    channels = [{"gates": list(ch["gates"]), "centers": list(ch["centers"])} for ch in bg.get("definedChannels") or []]
    return {
        "type": type_name,
        "strategy": meta["strategy"],
        "authority": _authority_key(bg.get("authority")),
        "authority_raw": bg.get("authority"),
        "profile": profile,
        "definition": _definition_key(bg.get("definition")),
        "signature": meta["signature"],
        "notself": meta["notself"],
        "centers_defined": defined,
        "centers_open": open_centers,
        "gates": list(bg.get("activatedGates") or []),
        "channels": channels,
        "cross": {"p": [p_sun["gate"], p_earth["gate"]], "d": [d_sun["gate"], d_earth["gate"]]},
        "angle": ANGLE.get(profile, ""),
        "personality": personality,
        "design": design,
    }


def _run(charts: dict) -> dict:
    env = os.environ.copy()
    env.pop("EPHE_BACKEND", None)
    env.pop("EPHE_PATH", None)
    try:
        proc = subprocess.run(
            ["node", str(SCRIPT)],
            input=json.dumps({"charts": charts}).encode(),
            capture_output=True,
            timeout=30,
            cwd=str(ROOT),
            env=env,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise EngineError("human design engine unavailable") from exc
    if proc.returncode != 0:
        raise EngineError("human design engine unavailable")
    try:
        data = json.loads(proc.stdout.decode())
    except json.JSONDecodeError as exc:
        raise EngineError("human design engine unavailable") from exc
    if data.get("backend") != "astronomia":
        raise EngineError("human design engine unavailable")
    return {key: _normalize(value) for key, value in data["charts"].items()}


def from_moments(moments: dict[str, dict]) -> dict[str, dict]:
    """moments[name] = {personality: {Body: lon}, design: {Body: lon}}."""
    return _run(moments)


def _unique(values):
    out = []
    for value in values:
        if value not in out:
            out.append(value)
    return out


def combine(charts: list[dict], *, time_known: bool) -> dict:
    """One Human Design result. Without a birth time, fields that change are not guessed."""
    if not charts:
        raise EngineError("human design engine unavailable")
    if time_known or len(charts) == 1:
        result = dict(charts[0])
        result["time_known"] = time_known
        result["uncertain"] = not time_known
        result["variants"] = {}
        return result

    def field(key):
        values = _unique([c[key] for c in charts])
        return (values[0] if len(values) == 1 else None), values

    base = dict(charts[len(charts) // 2])
    variants = {}
    uncertain = True
    for key in ("type", "strategy", "authority", "profile", "definition", "signature", "notself", "angle"):
        value, values = field(key)
        variants[key] = values
        base[key] = value
    center_sets = _unique([tuple(c["centers_defined"]) for c in charts])
    if len(center_sets) == 1:
        base["centers_defined"] = list(center_sets[0])
        base["centers_open"] = [c for c in CENTER_ORDER if c not in set(base["centers_defined"])]
    else:
        base["centers_defined"] = None
        base["centers_open"] = None
    variants["centers_defined"] = [list(s) for s in center_sets]
    crosses = _unique([
        (tuple(c["cross"]["p"]), tuple(c["cross"]["d"]), c["angle"])
        for c in charts
    ])
    if len(crosses) == 1:
        p, d, _ = crosses[0]
        base["cross"] = {"p": list(p), "d": list(d)}
    else:
        base["cross"] = None
    variants["cross"] = [{"p": list(p), "d": list(d), "angle": angle} for p, d, angle in crosses]
    base["time_known"] = False
    base["uncertain"] = uncertain
    base["variants"] = variants
    return base
