"""Publish book redirects for consolidated chapters and labs.

Run after the HTML build and before local-link validation. Check every
destination and preserve existing fragments for links into the old pages.
"""
from html import escape
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "_build" / "html"
BASE = os.environ.get("BASE_URL", "/Introduction-to-Neuromorphic-Embodied-AI").rstrip("/")
SPATIAL = "chapters/spatial-cells/"
LIF = "notebooks/lif-neuron/"
PLACE = "notebooks/place-cells/"
HEBBIAN = "notebooks/hebbian-learning/"
LAB_MAP = "chapters/course-reading-map/#eight-executable-laboratories"
ANCHORS = {
    "learning-objectives": "place-cell-models",
    "id-1-read-the-source-models-before-choosing-parameters": "grid-model-sources",
    "id-2-a-complete-hexagonal-grid-formula": "grid-cosine-model",
    "id-2-1-why-this-frequency-gives-the-requested-spacing": "grid-spacing-geometry",
    "id-2-2-phase-is-a-translation-not-a-change-in-grid-size": "grid-phase-model",
    "id-3-what-each-parameter-changes": "grid-model-parameters",
    "id-4-from-multiple-grid-inputs-to-a-place-like-output": "grid-place-readout",
    "id-4-1-the-exact-readout-in-the-interactive-experiment": "grid-place-readout",
    "id-4-2-why-diversity-and-threshold-matter": "grid-place-readout",
    "id-5-interactive-experiment": "grid-place-live-example",
    "grid-place-live-example": "grid-place-live-example",
    "grid-place-playground": "grid-place-playground",
    "id-6-editable-python-example": "place-model-notebooks",
    "id-7-from-a-fixed-readout-to-learned-mapping": "learned-place-models",
    "exercises": "spatial-exercises",
    "references": "references",
    "additional-reading-materials": "additional-reading-materials",
    "grid-ref-1": "spatial-ref-20",
    "grid-ref-2": "spatial-ref-21",
    "grid-ref-3": "spatial-ref-19",
}


def publish_redirect(source: str, title: str, landing: str, destinations: dict[str, str]) -> None:
    rendered = {}
    for target in (landing, *destinations.values()):
        route, _, fragment = target.partition("#")
        if route not in rendered:
            rendered[route] = (SITE / route / "index.html").read_text(encoding="utf-8")
        html = rendered[route]
        if fragment and f'id="{fragment}"' not in html and f"id='{fragment}'" not in html:
            raise ValueError(f"Missing redirect target for {source}: {target}")

    fallback = f"{BASE}/{landing}"
    url_by_fragment = {anchor: f"{BASE}/{target}" for anchor, target in destinations.items()}
    old_ids = "\n".join(f'<span id="{escape(anchor)}"></span>' for anchor in destinations)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="book-route-alias" content="true">
<title>{escape(title)}</title>
<link rel="canonical" href="{escape(fallback)}">
<script>
(() => {{
  const targets = {json.dumps(url_by_fragment, ensure_ascii=True)};
  let old = window.location.hash.slice(1);
  try {{ old = decodeURIComponent(old); }} catch (error) {{ old = ""; }}
  const next = Object.prototype.hasOwnProperty.call(targets, old)
    ? targets[old] : {json.dumps(fallback)};
  window.location.replace(next);
}})();
</script>
<meta http-equiv="refresh" content="1;url={escape(fallback)}">
</head><body>
<h1>{escape(title)}</h1>
<p>Continue to <a href="{escape(fallback)}">{escape(title)}</a>.</p>
{old_ids}
</body></html>'''
    route = SITE / source / "index.html"
    route.parent.mkdir(parents=True, exist_ok=True)
    route.write_text(page, encoding="utf-8")
    print(f"Published {source} redirect with {len(destinations)} checked anchors.")


def publish() -> None:
    reading_map = "chapters/course-reading-map/"
    reading_anchors = ("reference-book-reading-map", "book-references",
                       "reading-ref-1", "reading-ref-2", "reading-ref-3", "reading-ref-4", "reading-ref-5")
    publish_redirect("chapters/roadmap", "How to use this book", reading_map,
                     {anchor: reading_map + "#" + anchor for anchor in reading_anchors})
    publish_redirect("chapters/grid-to-place", "Grid Cells and Grid-to-Place Mapping - Chapter 4",
                     SPATIAL + "#grid-place-readout",
                     {anchor: SPATIAL + "#" + target for anchor, target in ANCHORS.items()})
    lif_anchors = (
        "l1-1-what-will-we-model", "l1-2-define-the-lif-experiment",
        "l1-4-check-the-result-before-interpreting-it", "l1-5-exercises-and-next-laboratory",
        "l1-6-read-from-mechanism-to-computation", "references",
        "neuron-lab-ref-1", "neuron-lab-ref-2", "neuron-lab-ref-3",
    )
    publish_redirect("chapters/computational-neuron-models-lab", "Lab 1 — Leaky Integrate-and-Fire Neuron",
                     LIF, {
                         **{anchor: LIF + "#" + anchor for anchor in lif_anchors},
                         "l1-3-run-the-notebook": LIF + "#id-1-model-and-plotting-helpers",
                         "l15-exercises-and-next-laboratory": LIF + "#l1-5-exercises-and-next-laboratory",
                     })
    place_anchors = (
        "l2-1-prepare-the-experiment", "l2-3-reconstruct-and-compare",
        "l2-4-extend-the-model", "exercises",
    )
    publish_redirect("chapters/place-cells", "Lab 6 — Spatial Cell Models: Place Cells", PLACE, {
        **{anchor: PLACE + "#" + anchor for anchor in place_anchors},
        "place-cell-laboratory-guide": PLACE,
        "objectives": PLACE + "#l2-1-prepare-the-experiment",
        "l2-2-run-and-inspect": PLACE + "#id-2-generate-one-fixed-underlying-exploration-trajectory",
    })
    conditioning_anchors = (
        "id-1-lif-readout-pa-mv-pf-ns-ms", "id-2-bounded-coactivity-learning-and-frozen-probes",
        "id-3-paired-unpaired-and-frozen-learning-controls", "id-4-separate-voltage-event-and-motor-panels",
        "references",
    )
    publish_redirect("notebooks/conditioning", "Lab 5 — Paired-Cue Conditioning",
                     HEBBIAN + "#paired-cue-conditioning",
                     {anchor: HEBBIAN + "#" + anchor for anchor in conditioning_anchors})
    publish_redirect("notebooks/sensory-encoding", "Visual, LiDAR, and Vibration Labs", LAB_MAP, {
        "id-1-physical-unit-lif-helper": "notebooks/visual-perception/#id-1-lif-model",
        "id-2-feature-definitions-and-validity-masks": LAB_MAP,
        "id-3-synthetic-color-patches": "notebooks/visual-perception/#id-3-compare-feature-values-and-spikes",
        "id-4-causal-vibration-detection": "notebooks/vibration-encoding/#id-2-detect-a-vibration-interval",
        "id-5-thirty-six-lidar-sectors": "notebooks/lidar-encoding/#lab-3-one-beam",
        "references": "chapters/course-reading-map/#topic-crosswalk",
    })


if __name__ == "__main__":
    publish()
