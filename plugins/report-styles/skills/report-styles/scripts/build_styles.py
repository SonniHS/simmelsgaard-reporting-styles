#!/usr/bin/env python3
"""Build the report styles from their token files: validate, then generate every derived asset.

    python3 -I scripts/build_styles.py            # check, then write the generated files
    python3 -I scripts/build_styles.py --check    # check only; exit 1 when a generated file is stale (CI)

Paths are relative to this skill's directory; run it from anywhere. The sources are
assets/tokens/<id>.json (one per style, validated against assets/tokens/contract.schema.json).
Every guardrail runs on each colour mode (light and dark) separately; contrast is WCAG 2.2
relative luminance. Schema validation needs `jsonschema`
(uv run --with jsonschema python -I scripts/build_styles.py); without it the schema step is
skipped with a note and the guardrails still run.

Generated, never edited by hand:
  assets/react-reference/src/report-styles/tokens.generated.ts      typed tokens for the components
  assets/react-reference/src/report-styles/styles/tokens-<id>.css   --rs-* variables: layout on
      [data-style], colours on [data-style][data-theme], the light set again under @media print
  ../style-<id>/assets/<id>.tokens.json                              DTCG export of the style
  ../style-<id>/assets/DESIGN.md                                     the style as a DESIGN.md (google-labs-code/design.md)
  ../style-<id>/assets/power-bi/<id>-pbi-theme-<mode>[-cvd].json     Power BI report themes
  ../style-<id>/assets/deneb/<id>-<mode>.overrides.json              overrides for ibcs-deneb's sync_tokens.py
Every style gets all four themes and both overrides files, IBCS included, so the Power BI assets are complete here.

Picture themes (an optional layer beside style and theme) come from assets/tokens/backdrops/<id>.json, one file per
picture, against assets/tokens/backdrop.schema.json. They generate, and change nothing else:
  assets/react-reference/src/report-styles/backdrops.generated.ts    the pictures, and the styles that accept one
  assets/react-reference/src/report-styles/styles/backdrops.css      the picture, the window colours per style
  ../style-canvas/assets/power-bi/canvas-<backdrop>-pbi-theme-*.json  Canvas themes with see-through windows
  ../style-canvas/assets/deneb/canvas-<backdrop>-<mode>.overrides.json  when the picture brings its own colours
"""
from __future__ import annotations

import colorsys
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave no __pycache__ inside the plugin
SKILL = Path(__file__).resolve().parent.parent
SKILLS = SKILL.parent
TOKENS = SKILL / "assets" / "tokens"
REACT = SKILL / "assets" / "react-reference" / "src" / "report-styles"
STYLE_IDS = ("ibcs", "showcase", "soft", "graphic", "annual", "wallboard", "contrast", "terminal", "canvas")
MODES = ("light", "dark")
PBI_SCHEMA = "https://raw.githubusercontent.com/microsoft/powerbi-desktop-samples/main/Report%20Theme%20JSON%20Schema/reportThemeSchema-2.157.json"

# Picture themes: how solid a style's windows are over a picture (dark theme only), or why it takes none. Every style
# is in exactly one of the two. The other styles sit a little more solid than Canvas: the picture is not their idea.
BACKDROP_WINDOWS = {"canvas": 0.90, "showcase": 0.92, "soft": 0.92, "graphic": 0.92, "annual": 0.92, "wallboard": 0.92, "terminal": 0.92}
BACKDROP_REFUSED = {
    "ibcs": "It is the style that follows the IBCS Standards, and a decorative picture breaks SI 1.1 and SI 1.2.",
    "contrast": "Its AAA promise does not hold: a white window border on a white part of a picture has 1:1 contrast.",
}
# What any style relaxes on top of its own list while a picture is on (exported with the pictures, and in the skills)
BACKDROP_RELAXES = [
    {"rule": "SI 1.1", "what": "One decorative picture behind the page.", "why": "For showcases and events; it carries no information.",
     "condition": "Only when the app asks for it, in the dark theme on screen, never in print; its credit is on the page, unless the picture is original work."},
    {"rule": "SI 1.2", "what": "Slightly see-through windows under every text, tile and card.", "why": "They keep the text readable on any picture.",
     "condition": "At least 88 % solid; contrast is checked over a pure white and a pure black picture."},
]


def rgb(paint: str, over: tuple[float, float, float] | None = None) -> tuple[float, float, float]:
    """A hex or rgba() paint as 0..1 RGB; rgba is composited over `over`."""
    if paint.startswith("#"):
        return tuple(int(paint[i:i + 2], 16) / 255 for i in (1, 3, 5))  # type: ignore[return-value]
    m = re.fullmatch(r"rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)", paint)
    if not m or over is None:
        raise ValueError(f"cannot resolve paint {paint!r}")
    r, g, b, a = (float(x) for x in m.groups())
    return tuple(a * c / 255 + (1 - a) * o for c, o in zip((r, g, b), over))  # type: ignore[return-value]


def lum(c: tuple[float, float, float]) -> float:
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b) -> float:
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hue(c) -> tuple[float, float]:
    h, _l, s = colorsys.rgb_to_hls(*c)
    return h * 360, s


def in_band(h: float, lo: float, hi: float) -> bool:
    return lo <= h <= hi if lo <= hi else (h >= lo or h <= hi)


HUE = {"good": (70, 165), "cvd.good": (165, 200), "bad": (345, 20), "neutral": (200, 245)}


def check(style: dict) -> list[str]:
    errs: list[str] = []
    for mode in MODES:
        errs += check_colors(f"{style['meta']['id']}/{mode}", mode, style["color"][mode], style["meta"].get("level", "AA"))
    sid = style["meta"]["id"]
    for role, px in style["typography"]["size"].items():
        if px < 12:
            errs.append(f"{sid}: typography.size.{role} {px} px < 12 px")
    if style["radius"]["mark"] > 4:
        errs.append(f"{sid}: radius.mark {style['radius']['mark']} > 4 px")

    ch = style["chart"]
    overlap = set(ch["banned"]) & (set(ch["allowed"]) | set(ch["onRequest"]))
    if overlap:
        errs.append(f"{sid}: forms both banned and allowed: {sorted(overlap)}")
    for form in ("gauge", "funnel", "radar", "traffic-light"):
        if form not in ch["banned"]:
            errs.append(f"{sid}: {form} must be banned in every style (EX 2.2, EX 2.3, EX 2.5)")
    return errs


def check_colors(sid: str, mode: str, c: dict, level: str = "AA") -> list[str]:
    """Contrast and notation guardrails for one mode. level "AAA" (meta.level) raises text to 7:1 and marks to 4.5:1."""
    errs: list[str] = []
    text_min, mark_min = (7.0, 4.5) if level == "AAA" else (4.5, 3.0)
    page = rgb(c["surface"]["page"])
    grounds = {"page": page}
    if c["surface"]["panel"] != "transparent":
        grounds["panel"] = rgb(c["surface"]["panel"], page)

    def need(name, paint, minimum):
        for gname, g in grounds.items():
            r = contrast(rgb(paint, page), g)
            if r < minimum:
                errs.append(f"{sid}: {name} {paint} on {gname} {r:.2f}:1 < {minimum}:1")

    need("text.primary", c["text"]["primary"], text_min)
    need("text.secondary", c["text"]["secondary"], text_min)
    need("chart.label", c["chart"]["label"], text_min)
    if sid.startswith("canvas/"):  # Canvas writes its window titles in the accent colour, so there the accent is text
        need("accent.primary (window titles)", c["accent"]["primary"], text_min)
    r = contrast(rgb(c["text"]["onAccent"]), rgb(c["accent"]["primary"]))
    if r < text_min:
        errs.append(f"{sid}: text.onAccent on accent.primary {r:.2f}:1 < {text_min}:1")

    imp = c["impact"]
    for key in ("good", "bad", "neutral"):
        need(f"impact.{key}", imp[key], mark_min)
        need(f"impact.cvd.{key}", imp["cvd"][key], mark_min)
    for name, paint in (("good", imp["good"]), ("bad", imp["bad"]), ("neutral", imp["neutral"]),
                        ("cvd.good", imp["cvd"]["good"]), ("cvd.bad", imp["cvd"]["bad"]), ("cvd.neutral", imp["cvd"]["neutral"])):
        band = HUE[name.replace("cvd.", "") if name != "cvd.good" else name]
        h, _s = hue(rgb(paint))
        if not in_band(h, *band):
            errs.append(f"{sid}: impact.{name} {paint} hue {h:.0f}° outside {band}")

    for label, g, b in (("", imp["good"], imp["bad"]), ("cvd ", imp["cvd"]["good"], imp["cvd"]["bad"])):
        lg, lb = lum(rgb(g)), lum(rgb(b))
        if mode == "light" and not lg > lb:
            errs.append(f"{sid}: {label}good must be brighter than bad on a light page ({lg:.3f} ≤ {lb:.3f})")
        if mode == "dark" and abs(lg - lb) < 0.08:
            errs.append(f"{sid}: {label}good/bad luminance gap {abs(lg - lb):.3f} < 0.08 on a dark page")

    # AC clearly stronger than PY against where the marks sit (the panel when there is one)
    ground = grounds.get("panel", page)
    ac, py = contrast(rgb(c["scenario"]["ac"]), ground), contrast(rgb(c["scenario"]["py"]), ground)
    if ac < 1.5 * py:
        errs.append(f"{sid}: AC contrast {ac:.2f} is not ≥ 1.5 × PY contrast {py:.2f}")
    # AC, PL (outline) and FC (hatch stripes) are the marks that carry the notation: non-text contrast 3:1 (WCAG 1.4.11)
    for key in ("ac", "pl", "fc"):
        need(f"scenario.{key}", c["scenario"][key], mark_min)

    for key in ("primary", "highlight"):
        h, s = hue(rgb(c["accent"][key]))
        if s > 0.25 and (in_band(h, *HUE["good"]) or in_band(h, *HUE["bad"])):
            errs.append(f"{sid}: accent.{key} {c['accent'][key]} sits in an impact hue family (green or red)")
    return errs


def composite(paint: str, alpha: float, over: tuple[float, float, float]) -> str:
    """A window colour at `alpha` over a picture colour, as an opaque hex."""
    return "#" + "".join(f"{round((alpha * c + (1 - alpha) * o) * 255):02X}" for c, o in zip(rgb(paint), over))


def check_on_picture(style: dict, alpha: float) -> list[str]:
    """The dark colours on windows of `alpha` over a picture. Pure white and pure black are the brightest and darkest
    a picture can be, so passing both holds for every part of every picture, also one added later. A style at level
    AAA must also tell its window borders from the picture (3:1): its readers rely on them."""
    sid, c, level = style["meta"]["id"], style["color"]["dark"], style["meta"].get("level", "AA")
    errs: list[str] = []
    for name, over in (("white", (1.0, 1.0, 1.0)), ("black", (0.0, 0.0, 0.0))):
        lifted = {k: composite(solid(c["surface"][k], c["surface"]["page"]), alpha, over) for k in ("page", "panel", "tile")}
        for ground in sorted(set(lifted.values())):
            on = c | {"surface": c["surface"] | {"page": ground, "panel": "transparent"}}
            errs += check_colors(f"{sid}/dark on a {name} picture", "dark", on, level)
        if level == "AAA":
            r = contrast(rgb(c["surface"]["edge"]), over)
            if r < 3:
                errs.append(f"{sid}/dark on a {name} picture: window border {c['surface']['edge']} {r:.2f}:1 < 3:1")
    return errs


def with_colours(canvas: dict, backdrop: dict) -> dict:
    """Canvas in a picture theme's colours (its own when the theme brings none)."""
    return canvas | {"color": backdrop.get("color", canvas["color"])}


def check_backdrops(styles: dict, backdrops: dict) -> list[str]:
    errs: list[str] = []
    if "ibcs" in BACKDROP_WINDOWS:
        errs.append("backdrops: the IBCS style never takes a picture (SI 1.1, SI 1.2)")
    if sorted([*BACKDROP_WINDOWS, *BACKDROP_REFUSED]) != sorted(styles):
        errs.append("backdrops: every style belongs in exactly one of BACKDROP_WINDOWS and BACKDROP_REFUSED")
    for sid, alpha in BACKDROP_WINDOWS.items():
        if not 0.88 <= alpha <= 0.97:
            errs.append(f"backdrops: {sid} windows {alpha} outside 0.88 to 0.97")
        errs += check_on_picture(styles[sid], alpha)
    for bid, b in backdrops.items():
        if b["id"] != bid:
            errs.append(f"backdrops/{bid}: id is {b['id']!r}")
        if bool(b["picture"].get("credit")) == (b["picture"].get("original") is True):
            errs.append(f"backdrops/{bid}: a picture needs either a credit or original: true")
        pic = REACT / "backdrops" / b["picture"]["file"]
        if not pic.is_file():
            errs.append(f"backdrops/{bid}: no picture {b['picture']['file']}")
        elif pic.stat().st_size > 600_000:
            errs.append(f"backdrops/{bid}: {b['picture']['file']} is {pic.stat().st_size / 1000:.0f} kB > 600 kB")
        if "color" in b:
            own = with_colours(styles["canvas"], b)
            errs += [f"backdrops/{bid}: {e}" for e in [*check(own), *check_on_picture(own, BACKDROP_WINDOWS["canvas"])]]
    return errs


def css_backdrops(styles: dict, backdrops: dict) -> str:
    """The picture layer: only under [data-backdrop], only on screen, so nothing changes for a page without one and
    print keeps the plain light page."""
    def rgba(paint, alpha):
        return "rgba(" + ", ".join(str(round(x * 255)) for x in rgb(paint)) + f", {alpha})"

    def colours(node, path=("color",)):
        for k, v in node.items():
            name = [*path, re.sub(r"(?<!^)(?=[A-Z])", "-", k).lower()]
            yield from colours(v, name) if isinstance(v, dict) else [f"  --rs-{'-'.join(name)}: {v};"]

    def windows(sid, c, more=""):
        page = c["surface"]["page"]
        return (f'[data-style="{sid}"][data-theme="dark"][data-backdrop{more}] {{\n'
                + "".join(f"  --rs-color-surface-{k}: {rgba(solid(c['surface'][s], page), BACKDROP_WINDOWS[sid])};\n"
                          for k, s in (("window", "page"), ("panel", "panel"), ("tile", "tile"))) + "}\n")

    out = ["/* Generated by scripts/build_styles.py from assets/tokens/backdrops/<id>.json; do not edit. */\n@media screen {\n"]
    for bid, b in backdrops.items():
        p = b["picture"]
        out.append(f'[data-theme="dark"][data-backdrop="{bid}"] body::before {{ background-image: url("../backdrops/{p["file"]}"); background-position: {p["position"]}; }}\n')
    out += [windows(sid, styles[sid]["color"]["dark"]) for sid in BACKDROP_WINDOWS]
    for bid, b in backdrops.items():
        for mode in MODES if "color" in b else ():
            out.append(f'[data-style="canvas"][data-theme="{mode}"][data-backdrop="{bid}"] {{\n' + "\n".join(colours(b["color"][mode])) + "\n}\n")
        if "color" in b:
            out.append(windows("canvas", b["color"]["dark"], f'="{bid}"'))
    return "".join(out) + "}\n"


def ts_backdrops(backdrops: dict) -> str:
    public = {bid: {"label": b["label"], "credit": b["picture"].get("credit"), "source": b["picture"].get("source")} for bid, b in backdrops.items()}
    return ("// Generated by scripts/build_styles.py from assets/tokens/backdrops/<id>.json; do not edit.\n"
            f"export const BACKDROPS = {json.dumps(public, indent=2, ensure_ascii=False)} as const;\n\n"
            "export type BackdropId = keyof typeof BACKDROPS;\n"
            f"/** The styles that accept a picture. IBCS and Contrast never do (BACKDROP_REFUSED in the build script says why). */\n"
            f"export const BACKDROP_STYLES: readonly string[] = {json.dumps(list(BACKDROP_WINDOWS))};\n"
            "/** The IBCS rules a style relaxes on top of its own list while a picture is on. */\n"
            f"export const BACKDROP_RELAXES = {json.dumps(BACKDROP_RELAXES, indent=2, ensure_ascii=False)} as const;\n")


def css_vars(style: dict) -> str:
    """Flatten the token tree into --rs-* custom properties: layout on [data-style=<id>], colours on
    [data-style=<id>][data-theme=<mode>], and the light colours again under @media print (print is always light)."""
    lines: list[str] = []

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, path + [re.sub(r"(?<!^)(?=[A-Z])", "-", k).lower()])
        elif isinstance(node, (str, int, float)) and not isinstance(node, bool):
            unit = "px" if path[0] in ("radius",) or path[:2] == ["typography", "size"] or path[:2] in (["density", "gap"], ["density", "pad"]) else ""
            lines.append(f"  --rs-{'-'.join(path)}: {node}{unit};")

    def block(selector, groups):
        lines.clear()
        for node, path in groups:
            walk(node, path)
        return f"{selector} {{\n" + "\n".join(lines) + "\n}\n"

    sid = style["meta"]["id"]
    m = style["motion"]
    layout = block(f'[data-style="{sid}"]', [(style[g], [g]) for g in ("typography", "radius", "density")])
    layout = layout.replace("\n}\n", f"\n  --rs-motion-duration: {m['durationMs'] if m['enabled'] else 0}ms;\n  --rs-motion-easing: {m['easing']};\n}}\n")
    out = [f"/* Generated by scripts/build_styles.py from assets/tokens/{sid}.json; do not edit. */\n", layout]
    for mode in MODES:
        out.append(block(f'[data-style="{sid}"][data-theme="{mode}"]', [(style["color"][mode], ["color"])]))
    out.append("@media print {\n" + block(f'[data-style="{sid}"][data-theme]', [(style["color"]["light"], ["color"])]) + "}\n")
    return "".join(out)


def grey_like(paint: str) -> str:
    """A neutral grey with the same relative luminance as `paint` (fallback series must not carry hue)."""
    y = lum(rgb(paint))
    v = 12.92 * y if y <= 0.0031308 else 1.055 * y ** (1 / 2.4) - 0.055
    h = f"{round(v * 255):02X}"
    return f"#{h}{h}{h}"


def solid(paint: str, page: str) -> str:
    """A paint as an opaque hex (transparent → the page), for tools that take no alpha."""
    return page if paint == "transparent" else paint


def dtcg(style: dict) -> dict:
    """The style as DTCG tokens ($value/$type), colour sets per mode, plus the chart grammar as an extension."""
    def tree(node, typ):
        if isinstance(node, dict):
            return {k: tree(v, typ) for k, v in node.items()}
        return {"$value": node, "$type": typ}

    sid = style["meta"]["id"]
    out = {
        "$description": f"{style['meta']['label']} · {style['meta']['persona']}: {style['meta']['summary']} "
                        f"Generated from report-styles/assets/tokens/{sid}.json; do not edit.",
        "color": {m: tree(style["color"][m], "color") for m in MODES},
        "typography": {
            "family": tree(style["typography"]["family"], "fontFamily"),
            "weight": tree(style["typography"]["weight"], "fontWeight"),
            "size": {k: {"$value": f"{v}px", "$type": "dimension"} for k, v in style["typography"]["size"].items()},
        },
        "radius": {k: {"$value": f"{v}px", "$type": "dimension"} for k, v in style["radius"].items()},
        "density": {k: {"$value": f"{v}px" if k in ("gap", "pad") else v, "$type": "dimension" if k in ("gap", "pad") else "number"}
                    for k, v in style["density"].items()},
        "motion": {"duration": {"$value": f"{style['motion']['durationMs'] if style['motion']['enabled'] else 0}ms", "$type": "duration"},
                   "easing": {"$value": style["motion"]["easing"], "$type": "cubicBezier" if style["motion"]["easing"].startswith("cubic") else "string"}},
        "$extensions": {"report-styles": {"meta": style["meta"], "chart": style["chart"]}},
    }
    return out


# Power BI has no web fonts in themes: each style maps to installed faces
PBI_FONTS = {
    "ibcs": {"text": "Segoe UI", "title": "Segoe UI Semibold", "figure": "Segoe UI Semibold"},
    "showcase": {"text": "Segoe UI", "title": "Segoe UI Semibold", "figure": "Segoe UI Semibold"},
    "soft": {"text": "Segoe UI", "title": "Segoe UI Semibold", "figure": "Segoe UI Bold"},
    "graphic": {"text": "Segoe UI", "title": "Georgia", "figure": "Segoe UI Semibold"},
    "annual": {"text": "Segoe UI", "title": "Segoe UI Semibold", "figure": "Segoe UI Light"},
    "wallboard": {"text": "Segoe UI Semibold", "title": "Segoe UI Bold", "figure": "Segoe UI Black"},
    "contrast": {"text": "Segoe UI", "title": "Segoe UI Bold", "figure": "Segoe UI Bold"},
    "terminal": {"text": "Consolas", "title": "Consolas", "figure": "Consolas"},
    "canvas": {"text": "Consolas", "title": "Consolas", "figure": "Segoe UI Light"},
}


def pbi_theme(style: dict, mode: str, cvd: bool, backdrop: str = "", window: float = 1) -> dict:
    """A Power BI report theme: page and visual chrome, text classes, data colours, impact colours. `backdrop` names the
    picture theme it is for and `window` how solid the visuals are; the report's author adds the picture itself."""
    sid = style["meta"]["id"]
    c = style["color"][mode]
    page = c["surface"]["page"]
    panel = solid(c["surface"]["panel"], page)
    imp = c["impact"]["cvd"] if cvd else c["impact"]
    fonts = PBI_FONTS[sid]
    sc = lambda color: {"solid": {"color": color}}  # noqa: E731
    boxed = c["surface"]["panel"] != "transparent"
    radius = style["radius"]["panel"]
    text = lambda face, size, color: {"fontFace": face, "fontSize": size, "color": color}  # noqa: E731
    pt = lambda px: round(px * 0.75)  # noqa: E731  (CSS px → Power BI pt)
    t = style["typography"]["size"]
    name = f"{sid}{'-' + backdrop if backdrop else ''}-pbi-theme-{mode}{'-cvd' if cvd else ''}"
    visual = {
        "background": [{"show": boxed, "color": sc(panel), "transparency": round((1 - window) * 100)}],
        "border": [{"show": sid in ("showcase", "canvas"), "color": sc(solid(c["surface"]["edge"], page)), "radius": radius}],
        "dropShadow": [{"show": sid == "soft" and mode == "light"}],
        "visualHeader": [{"show": False}],
        "title": [{"show": True, "fontFamily": fonts["title"], "fontSize": pt(t["title"]), "fontColor": sc(c["text"]["primary"]),
                   "bold": False, "alignment": "left"}],
        "subTitle": [{"show": True, "fontFamily": fonts["text"], "fontSize": pt(t["label"]), "fontColor": sc(c["text"]["secondary"])}],
        "labels": [{"show": True, "fontFamily": fonts["text"], "fontSize": pt(t["label"]), "color": sc(c["chart"]["label"])}],
        "categoryAxis": [{"show": True, "gridlineShow": False, "showAxisTitle": False, "fontFamily": fonts["text"],
                          "fontSize": pt(t["label"]), "labelColor": sc(c["text"]["secondary"])}],
        "valueAxis": [{"show": style["chart"]["gridlines"] == "faint", "gridlineShow": style["chart"]["gridlines"] == "faint",
                       "gridlineColor": sc(solid(c["chart"]["grid"], page)), "showAxisTitle": False,
                       "fontFamily": fonts["text"], "fontSize": pt(t["label"]), "labelColor": sc(c["text"]["secondary"])}],
        "legend": [{"show": False, "fontFamily": fonts["text"], "fontSize": pt(t["label"])}],
    }
    return {
        "$schema": PBI_SCHEMA,
        "name": name,
        # AC first, PY second; further series fall back to quiet greys of the mode, never impact colours
        "dataColors": [c["scenario"]["ac"], c["scenario"]["py"], grey_like(c["text"]["secondary"]), grey_like(solid(c["surface"]["edge"], page))],
        "good": imp["good"], "bad": imp["bad"], "neutral": imp["neutral"],
        "maximum": c["scenario"]["ac"], "center": c["scenario"]["py"], "minimum": panel,
        "foreground": c["text"]["primary"], "foregroundNeutralSecondary": c["text"]["secondary"],
        "background": panel, "backgroundLight": panel, "secondaryBackground": page,
        "tableAccent": c["scenario"]["ac"], "hyperlink": c["accent"]["highlight"], "visitedHyperlink": c["accent"]["highlight"],
        "textClasses": {
            "callout": text(fonts["figure"], pt(t["figure"]), c["text"]["primary"]),
            "title": text(fonts["title"], pt(t["title"]), c["text"]["primary"]),
            "header": text(fonts["title"], pt(t["label"]), c["text"]["primary"]),
            "label": text(fonts["text"], pt(t["label"]), c["text"]["primary"]),
            "largeTitle": text(fonts["title"], pt(t["message"]), c["text"]["primary"]),
        },
        "visualStyles": {
            "*": {"*": visual},
            "page": {"*": {"background": [{"color": sc(page), "transparency": 0}], "outspace": [{"color": sc(page), "transparency": 0}]}},
        },
    }


def deneb_overrides(style: dict, mode: str) -> dict:
    """Overrides for the ibcs-deneb plugin's tokens (ibcs-tokens.json paths, DTCG $value leaves).
    Use: sync_tokens.py --overrides <this file> --out ./deneb-<style>-<mode> (add --variant cvd for the CVD set)."""
    c = style["color"][mode]
    page = c["surface"]["page"]
    ground = solid(c["surface"]["panel"], page)  # a Deneb visual sits on the visual background
    v = lambda x: {"$value": x}  # noqa: E731
    on_ac = "#FFFFFF" if contrast(rgb("#FFFFFF"), rgb(c["scenario"]["ac"])) >= contrast(rgb(ground), rgb(c["scenario"]["ac"])) else ground
    out = {
        "$description": f"report-styles: {style['meta']['label']} ({mode}) for the ibcs-deneb templates. Generated; do not edit.",
        "color": {
            "scenario": {
                "ac": v(c["scenario"]["ac"]), "py": v(c["scenario"]["py"]),
                "pl": {"fill": v(ground), "stroke": v(c["scenario"]["pl"])},
                "fc": {"ground": v(ground), "stripe": v(c["scenario"]["fc"]), "stroke": v(c["scenario"]["fc"])},
            },
            "variance": {"good": v(c["impact"]["good"]), "bad": v(c["impact"]["bad"]), "neutral": v(c["impact"]["neutral"]),
                         "cvd": {k: v(x) for k, x in c["impact"]["cvd"].items()}},
            "text": {"primary": v(c["text"]["primary"]), "secondary": v(c["text"]["secondary"]), "onDark": v(on_ac)},
            "background": {"page": v(ground)},
            "axis": {"category": v(c["chart"]["axis"] if c["chart"]["axis"].startswith("#") else c["text"]["secondary"]),
                     "pyReference": v(c["scenario"]["py"]), "plReference": v(c["scenario"]["pl"])},
            "marker": {"highlight": v(c["accent"]["highlight"]), "annotationRef": v(c["accent"]["highlight"])},
        },
        "typography": {"family": {"powerbi": v([PBI_FONTS[style["meta"]["id"]]["text"], PBI_FONTS[style["meta"]["id"]]["title"]])}},
    }
    if c["chart"]["grid"] != "transparent":
        out["color"]["axis"]["grid"] = v(c["chart"]["grid"])
    return out


CHART_TYPES = {"pie": "pie", "ring": "ring/donut", "gauge": "gauge", "funnel": "funnel", "radar": "radar",
               "traffic-light": "traffic light", "pseudo-3d": "3-D", "waffle": "waffle", "pictogram": "pictogram"}


def design_md(style: dict) -> str:
    """The style as a DESIGN.md (google-labs-code/design.md, version alpha): tokens in the front matter, prose below."""
    m, t, r, d, ch = style["meta"], style["typography"], style["radius"], style["density"], style["chart"]
    ibcs = m["id"] == "ibcs"
    q = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731  JSON strings are valid YAML scalars
    first = lambda stack: stack.split(",")[0].strip().strip('"')  # noqa: E731

    colors: dict[str, str] = {}
    for mode in MODES:
        c, pre = style["color"][mode], "" if mode == "light" else "dark-"
        opaque = lambda v: c["surface"]["page"] if v == "transparent" else v  # noqa: E731
        for name, v in (("primary", c["accent"]["primary"]), ("secondary", c["text"]["secondary"]),
                        ("tertiary", c["accent"]["highlight"]), ("neutral", c["surface"]["page"]),
                        # a transparent card or tile shows the page, so that is the colour its text sits on
                        ("surface", opaque(c["surface"]["panel"])), ("surface-tile", opaque(c["surface"]["tile"])),
                        ("on-surface", c["text"]["primary"]), ("on-primary", c["text"]["onAccent"]),
                        ("outline", c["surface"]["edge"]), ("error", c["impact"]["bad"]),
                        ("scenario-ac", c["scenario"]["ac"]), ("scenario-py", c["scenario"]["py"]),
                        ("scenario-pl", c["scenario"]["pl"]), ("scenario-fc", c["scenario"]["fc"]),
                        ("impact-good", c["impact"]["good"]), ("impact-bad", c["impact"]["bad"]),
                        ("impact-neutral", c["impact"]["neutral"]), ("impact-good-cvd", c["impact"]["cvd"]["good"]),
                        ("chart-axis", c["chart"]["axis"]), ("chart-grid", c["chart"]["grid"]), ("chart-label", c["chart"]["label"])):
            if v != "none":
                colors[pre + name] = v
    w, s = t["weight"], t["size"]
    typo = {"headline-display": ("display", s["hero"], w["display"], 1.15), "headline-md": ("display", s["message"], w["emphasis"], 1.3),
            "title-md": ("display", s["title"], w["emphasis"], 1.3), "body-md": ("text", s["body"], w["regular"], 1.5),
            "label-md": ("text", s["label"], w["regular"], 1.35), "label-sm": ("text", s["footnote"], w["regular"], 1.35),
            "figure-lg": ("figures", s["figure"], w["display"], 1.1), "figure-md": ("figures", s["label"], w["regular"], 1.35)}
    comps = {
        "kpi-tile": {"backgroundColor": "{colors.surface-tile}", "textColor": "{colors.on-surface}", "typography": "{typography.figure-lg}",
                     "rounded": "{rounded.tile}", "padding": f"{d['pad']}px"},
        "card": {"backgroundColor": "{colors.surface}", "textColor": "{colors.on-surface}", "typography": "{typography.title-md}",
                 "rounded": "{rounded.panel}", "padding": f"{d['pad']}px"},
        "key-message": {"textColor": "{colors.on-surface}", "typography": "{typography.headline-md}", "rounded": "{rounded.hero}"},
        "switch": {"backgroundColor": "{colors.surface}", "textColor": "{colors.on-surface}", "typography": "{typography.label-md}", "rounded": "{rounded.control}"},
        "switch-selected": {"backgroundColor": "{colors.primary}", "textColor": "{colors.on-primary}"},
        "mark-ac": {"backgroundColor": "{colors.scenario-ac}", "rounded": "{rounded.mark}"},
        "mark-py": {"backgroundColor": "{colors.scenario-py}", "rounded": "{rounded.mark}"},
        "variance-good": {"textColor": "{colors.impact-good}", "typography": "{typography.figure-md}"},
        "variance-bad": {"textColor": "{colors.impact-bad}", "typography": "{typography.figure-md}"},
        "variance-neutral": {"textColor": "{colors.impact-neutral}", "typography": "{typography.figure-md}"},
        "variance-good-cvd": {"textColor": "{colors.impact-good-cvd}", "typography": "{typography.figure-md}"},
        "variance-bad-cvd": {"textColor": "{colors.error}", "typography": "{typography.figure-md}"},
        "page": {"backgroundColor": "{colors.neutral}", "textColor": "{colors.on-surface}", "typography": "{typography.body-md}"},
        "card-subtitle": {"textColor": "{colors.secondary}", "typography": "{typography.label-sm}"},
        "divider": {"backgroundColor": "{colors.outline}", "height": "1px"},
        "highlight": {"backgroundColor": "{colors.tertiary}", "width": "3px"},  # a mark beside a row, never behind text
        "mark-pl": {"backgroundColor": "{colors.scenario-pl}", "rounded": "{rounded.mark}"},
        "mark-fc": {"backgroundColor": "{colors.scenario-fc}", "rounded": "{rounded.mark}"},
        "chart-axis": {"backgroundColor": "{colors.chart-axis}", "height": "1px"},
        "chart-grid": {"backgroundColor": "{colors.chart-grid}", "height": "1px"},
        "chart-label": {"textColor": "{colors.chart-label}", "typography": "{typography.label-md}"},
    }
    # the dark theme as a variant of every component (the format's way to give one component several states)
    comps |= {f"{k}-dark": {p: v.replace("{colors.", "{colors.dark-") for p, v in props.items() if v.startswith("{colors.")}
              for k, props in list(comps.items()) if any(v.startswith("{colors.") for v in props.values())}

    y = ["---", "version: alpha", f"name: {q(m['label'] + ' · ' + m['persona'])}", f"description: {q(m['summary'])}", "colors:"]
    y += [f"  {k}: {q(v)}" for k, v in colors.items()]
    y.append("typography:")
    for k, (fam, size, weight, lh) in typo.items():
        y += [f"  {k}:", f"    fontFamily: {q(first(t['family'][fam]))}", f"    fontSize: {size}px", f"    fontWeight: {weight}", f"    lineHeight: {lh}"]
    y.append("rounded:")
    y += [f"  {k}: {v}px" for k, v in r.items()]
    y += ["spacing:", f"  gap: {d['gap']}px", f"  pad: {d['pad']}px", f"  tiles-per-row: {d['tilesPerRow']}", f"  max-visuals: {d['maxVisuals']}"]
    y.append("components:")
    for k, props in comps.items():
        y.append(f"  {k}:")
        y += [f"    {p}: {q(v)}" for p, v in props.items()]
    y.append("---")

    lc, dc = style["color"]["light"], style["color"]["dark"]
    banned = ", ".join(CHART_TYPES.get(b, b) for b in ch["banned"])
    body = [
        f"# {m['label']} · {m['persona']}", "",
        f"<!-- Generated by report-styles/scripts/build_styles.py from assets/tokens/{m['id']}.json; do not edit. -->", "",
        "## Overview", "", m["summary"], "",
        ("**The only report style that follows the IBCS® Standards.** Every other style reconciles to it."
         if ibcs else
         "**Not IBCS-compliant.** It keeps a core of the IBCS® notation (scenarios, variances with impact colours, N/A, "
         "same unit same scale) and relaxes the rules listed under Do's and Don'ts. Where IBCS compliance is required, use the IBCS style."), "",
        "Every style draws the same report page: a key message, four KPI tiles, a time card and a structure card, "
        "in the same order and the same columns. Only the look changes; the numbers, their positions and the notation rules do not.", "",
        "## Colors", "",
        f"Tokens without a prefix are the light theme (the default for print and documents); `dark-*` is the dark theme. "
        f"Text reaches WCAG {m.get('level', 'AA')} on every surface it sits on, checked by the build.", "",
        f"- **Primary ({lc['accent']['primary']}):** the accent for the selected switch and focus; never a data colour.",
        f"- **Neutral ({lc['surface']['page']}) and Surface ({lc['surface']['panel']}):** the page and the cards.",
        f"- **Scenario AC ({lc['scenario']['ac']}) and PY ({lc['scenario']['py']}):** actuals solid and strong, previous year lighter. "
        "PL is outlined and FC hatched in the same ink; scenarios are told apart by pattern, not hue.",
        f"- **Impact good ({lc['impact']['good']}), bad ({lc['impact']['bad']}), neutral ({lc['impact']['neutral']}):** "
        f"the tone of a variance only. `impact-good-cvd` ({lc['impact']['cvd']['good']}) replaces green in the colour-vision mode.",
        f"- **Dark:** page {dc['surface']['page']}, AC {dc['scenario']['ac']}, PY {dc['scenario']['py']}.", "",
        "## Typography", "",
        f"Text in {first(t['family']['text'])}, headings in {first(t['family']['display'])}, figures in "
        f"{first(t['family']['figures'])} with tabular numerals, so columns of numbers align. The key message is "
        f"{s['message']} px; KPI values {s['figure']} px; chart labels {s['label']} px.", "",
        "## Layout", "",
        f"{d['tilesPerRow']} KPI tiles per row, then the time card and the structure card side by side from 1024 px and stacked below it "
        f"(time first). Gap {d['gap']} px, card padding {d['pad']} px, at most {d['maxVisuals']} visuals on a page. "
        "No horizontal scroll at any width.", "",
        "## Elevation & Depth", "",
        ("Cards and tiles lift off the page with one soft shadow in the light theme; the dark theme uses a border "
         "instead. There is no further elevation: charts and tables stay flat."
         if any("shadow" in x["what"] for x in ch.get("relaxes", [])) else
         "Flat. Hierarchy comes from the page and card tones and from type weight, not from shadows."), "",
        "## Shapes", "",
        f"Corner radii: key message {r['hero']} px, cards {r['panel']} px, tiles {r['tile']} px, controls {r['control']} px, "
        f"chart marks {r['mark']} px.", "",
        "## Components", "",
        "- **kpi-tile:** label, AC value, PY, ΔPY and ΔPY%. The value shrinks to fit its tile and is never cut.",
        "- **card:** a title, a subtitle naming unit and scenarios, then the chart.",
        "- **mark-ac / mark-py:** columns and bars; all marks of one unit share one scale across the page.",
        "- **variance-*:** a ΔPY or ΔPY% figure in its impact tone.",
        "- **switch / switch-selected:** style and theme switches; the selection is shown by fill, not weight.",
        "- **mark-pl / mark-fc:** plan outlined, forecast hatched, in the scenario ink.",
        "- **chart-axis / chart-grid / chart-label:** the chart furniture; gridlines only where the style allows them.",
        "- **…-dark:** every component again with the dark theme's colours.", "",
        "## Do's and Don'ts", "",
        "- Do write a relative variance against the signed reference; show N/A when the reference is zero, negative or "
        "rounds to less than half a unit.",
        "- Do let polarity choose the tone only: a variance shown as zero has no colour and no sign.",
        "- Do draw the same unit at the same scale everywhere on the page.",
        "- Do keep every number on the page equal to the view model; every style shows the same set.",
        f"- Don't use these chart types: {banned}.",
        "- Don't use the accent or a second hue to tell series apart.",
    ]
    if ch.get("relaxes"):
        body += ["", ("Where the app around the report departs from the IBCS rules (the notation itself does not):"
                      if ibcs else "Where this style departs from the IBCS rules:"), ""]
        body += [f"- **{x['rule']}:** {x['what']} {x['why']}" + (f" Condition: {x['condition']}" if x.get("condition") else "") for x in ch["relaxes"]]
    return "\n".join(y + [""] + body) + "\n"


def ts_module(styles: dict) -> str:
    body = json.dumps(styles, indent=2, ensure_ascii=False)
    return ("// Generated by scripts/build_styles.py from assets/tokens/<id>.json; do not edit.\n"
            f"export const STYLE_TOKENS = {body} as const;\n\n"
            "export type StyleId = keyof typeof STYLE_TOKENS;\n"
            f"export const STYLE_IDS = {json.dumps(list(styles))} as const satisfies readonly StyleId[];\n")


def outputs(styles: dict, backdrops: dict) -> dict[Path, str]:
    dump = lambda obj: json.dumps(obj, indent=2, ensure_ascii=False) + "\n"  # noqa: E731
    out: dict[Path, str] = {REACT / "tokens.generated.ts": ts_module(styles), REACT / "backdrops.generated.ts": ts_backdrops(backdrops),
                            REACT / "styles" / "backdrops.css": css_backdrops(styles, backdrops)}
    for sid, s in styles.items():
        out[REACT / "styles" / f"tokens-{sid}.css"] = css_vars(s)
        assets = SKILLS / f"style-{sid}" / "assets"
        out[assets / f"{sid}.tokens.json"] = dump(dtcg(s))
        out[assets / "DESIGN.md"] = design_md(s)
        for mode in MODES:
            for cvd in (False, True):
                out[assets / "power-bi" / f"{sid}-pbi-theme-{mode}{'-cvd' if cvd else ''}.json"] = dump(pbi_theme(s, mode, cvd))
            out[assets / "deneb" / f"{sid}-{mode}.overrides.json"] = dump(deneb_overrides(s, mode))
    # Canvas in each picture theme: dark with see-through windows; light and Deneb only where the colours are its own
    assets = SKILLS / "style-canvas" / "assets"
    for bid, b in backdrops.items():
        own = with_colours(styles["canvas"], b)
        for mode in MODES:
            for cvd in (False, True) if mode == "dark" or "color" in b else ():
                theme = pbi_theme(own, mode, cvd, bid, BACKDROP_WINDOWS["canvas"] if mode == "dark" else 1)
                out[assets / "power-bi" / f"{theme['name']}.json"] = dump(theme)
            if "color" in b:
                out[assets / "deneb" / f"canvas-{bid}-{mode}.overrides.json"] = dump(deneb_overrides(own, mode))
    return out


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    styles = {sid: json.loads((TOKENS / f"{sid}.json").read_text(encoding="utf-8")) for sid in STYLE_IDS}
    backdrops = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((TOKENS / "backdrops").glob("*.json"))}
    errs: list[str] = []
    try:
        import jsonschema  # type: ignore
        from referencing import Registry, Resource  # type: ignore  (a dependency of jsonschema)
    except ImportError:
        print("note: jsonschema not installed, schema step skipped (uv run --with jsonschema …)")
    else:
        schema = json.loads((TOKENS / "contract.schema.json").read_text(encoding="utf-8"))
        for sid, s in styles.items():
            for e in jsonschema.Draft202012Validator(schema).iter_errors(s):
                errs.append(f"{sid}: schema: {'/'.join(map(str, e.absolute_path))}: {e.message}")
            if s["meta"]["id"] != sid:
                errs.append(f"{sid}: meta.id is {s['meta']['id']!r}")
        pictures = json.loads((TOKENS / "backdrop.schema.json").read_text(encoding="utf-8"))
        registry = Registry().with_resource(schema["$id"], Resource.from_contents(schema))
        for bid, b in backdrops.items():
            for e in jsonschema.Draft202012Validator(pictures, registry=registry).iter_errors(b):
                errs.append(f"backdrops/{bid}: schema: {'/'.join(map(str, e.absolute_path))}: {e.message}")
    for s in styles.values():
        errs += check(s)
    errs += check_backdrops(styles, backdrops)

    files = outputs(styles, backdrops)
    stale = [str(f.relative_to(SKILLS)) for f, text in files.items() if not f.exists() or f.read_text(encoding="utf-8") != text]
    if check_only and stale:
        errs.append(f"generated files are stale: {stale} (run python3 -I scripts/build_styles.py)")
    for e in errs:
        print("FAIL", e)
    if errs:
        return 1
    if not check_only:
        for f, text in files.items():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
    print(f"ok: {len(styles)} styles and {len(backdrops)} picture themes checked" + ("" if check_only else f", wrote {len(files)} files"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
