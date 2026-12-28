---
version: alpha
name: "Canvas · for Showcases and events"
description: "For show, not for decisions: an even grid of near-solid windows with 1 px lines and square corners, monospaced labels, light numerals and one very large figure, optionally over one sharp picture; dark-first."
colors:
  primary: "#4A4FB0"
  secondary: "#555D8A"
  tertiary: "#4A4FB0"
  neutral: "#F3F4FA"
  surface: "#FFFFFF"
  surface-tile: "#FFFFFF"
  on-surface: "#1B2140"
  on-primary: "#FFFFFF"
  outline: "#C5CAE4"
  error: "#C2331F"
  scenario-ac: "#3F449E"
  scenario-py: "#A6ABDA"
  scenario-pl: "#3F449E"
  scenario-fc: "#3F449E"
  impact-good: "#1D7A3A"
  impact-bad: "#C2331F"
  impact-neutral: "#1E62C8"
  impact-good-cvd: "#0B7686"
  chart-axis: "#8A90B8"
  chart-grid: "#E3E6F2"
  chart-label: "#1B2140"
  dark-primary: "#979CEC"
  dark-secondary: "#97A3D6"
  dark-tertiary: "#979CEC"
  dark-neutral: "#060B1E"
  dark-surface: "#060B1E"
  dark-surface-tile: "#060B1E"
  dark-on-surface: "#FFCEAD"
  dark-on-primary: "#060B1E"
  dark-outline: "#34406F"
  dark-error: "#F0805A"
  dark-scenario-ac: "#FFCEAD"
  dark-scenario-py: "#7D82D9"
  dark-scenario-pl: "#FFCEAD"
  dark-scenario-fc: "#FFCEAD"
  dark-impact-good: "#8CC79A"
  dark-impact-bad: "#F0805A"
  dark-impact-neutral: "#7FB0FF"
  dark-impact-good-cvd: "#6CCBD6"
  dark-chart-axis: "#34406F"
  dark-chart-grid: "#252E56"
  dark-chart-label: "#FFCEAD"
typography:
  headline-display:
    fontFamily: "JetBrains Mono"
    fontSize: 112px
    fontWeight: 300
    lineHeight: 1.15
  headline-md:
    fontFamily: "JetBrains Mono"
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.3
  title-md:
    fontFamily: "JetBrains Mono"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.3
  body-md:
    fontFamily: "JetBrains Mono"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 1.5
  label-md:
    fontFamily: "JetBrains Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.35
  label-sm:
    fontFamily: "JetBrains Mono"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.35
  figure-lg:
    fontFamily: "Source Sans 3"
    fontSize: 42px
    fontWeight: 300
    lineHeight: 1.1
  figure-md:
    fontFamily: "Source Sans 3"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.35
rounded:
  hero: 0px
  panel: 0px
  tile: 0px
  control: 0px
  mark: 0px
spacing:
  gap: 16px
  pad: 18px
  tiles-per-row: 4
  max-visuals: 3
components:
  kpi-tile:
    backgroundColor: "{colors.surface-tile}"
    textColor: "{colors.on-surface}"
    typography: "{typography.figure-lg}"
    rounded: "{rounded.tile}"
    padding: "18px"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.title-md}"
    rounded: "{rounded.panel}"
    padding: "18px"
  key-message:
    textColor: "{colors.on-surface}"
    typography: "{typography.headline-md}"
    rounded: "{rounded.hero}"
  switch:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.on-surface}"
    typography: "{typography.label-md}"
    rounded: "{rounded.control}"
  switch-selected:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
  mark-ac:
    backgroundColor: "{colors.scenario-ac}"
    rounded: "{rounded.mark}"
  mark-py:
    backgroundColor: "{colors.scenario-py}"
    rounded: "{rounded.mark}"
  variance-good:
    textColor: "{colors.impact-good}"
    typography: "{typography.figure-md}"
  variance-bad:
    textColor: "{colors.impact-bad}"
    typography: "{typography.figure-md}"
  variance-neutral:
    textColor: "{colors.impact-neutral}"
    typography: "{typography.figure-md}"
  variance-good-cvd:
    textColor: "{colors.impact-good-cvd}"
    typography: "{typography.figure-md}"
  variance-bad-cvd:
    textColor: "{colors.error}"
    typography: "{typography.figure-md}"
  page:
    backgroundColor: "{colors.neutral}"
    textColor: "{colors.on-surface}"
    typography: "{typography.body-md}"
  card-subtitle:
    textColor: "{colors.secondary}"
    typography: "{typography.label-sm}"
  divider:
    backgroundColor: "{colors.outline}"
    height: "1px"
  highlight:
    backgroundColor: "{colors.tertiary}"
    width: "3px"
  mark-pl:
    backgroundColor: "{colors.scenario-pl}"
    rounded: "{rounded.mark}"
  mark-fc:
    backgroundColor: "{colors.scenario-fc}"
    rounded: "{rounded.mark}"
  chart-axis:
    backgroundColor: "{colors.chart-axis}"
    height: "1px"
  chart-grid:
    backgroundColor: "{colors.chart-grid}"
    height: "1px"
  chart-label:
    textColor: "{colors.chart-label}"
    typography: "{typography.label-md}"
  kpi-tile-dark:
    backgroundColor: "{colors.dark-surface-tile}"
    textColor: "{colors.dark-on-surface}"
  card-dark:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-on-surface}"
  key-message-dark:
    textColor: "{colors.dark-on-surface}"
  switch-dark:
    backgroundColor: "{colors.dark-surface}"
    textColor: "{colors.dark-on-surface}"
  switch-selected-dark:
    backgroundColor: "{colors.dark-primary}"
    textColor: "{colors.dark-on-primary}"
  mark-ac-dark:
    backgroundColor: "{colors.dark-scenario-ac}"
  mark-py-dark:
    backgroundColor: "{colors.dark-scenario-py}"
  variance-good-dark:
    textColor: "{colors.dark-impact-good}"
  variance-bad-dark:
    textColor: "{colors.dark-impact-bad}"
  variance-neutral-dark:
    textColor: "{colors.dark-impact-neutral}"
  variance-good-cvd-dark:
    textColor: "{colors.dark-impact-good-cvd}"
  variance-bad-cvd-dark:
    textColor: "{colors.dark-error}"
  page-dark:
    backgroundColor: "{colors.dark-neutral}"
    textColor: "{colors.dark-on-surface}"
  card-subtitle-dark:
    textColor: "{colors.dark-secondary}"
  divider-dark:
    backgroundColor: "{colors.dark-outline}"
  highlight-dark:
    backgroundColor: "{colors.dark-tertiary}"
  mark-pl-dark:
    backgroundColor: "{colors.dark-scenario-pl}"
  mark-fc-dark:
    backgroundColor: "{colors.dark-scenario-fc}"
  chart-axis-dark:
    backgroundColor: "{colors.dark-chart-axis}"
  chart-grid-dark:
    backgroundColor: "{colors.dark-chart-grid}"
  chart-label-dark:
    textColor: "{colors.dark-chart-label}"
---

# Canvas · for Showcases and events

<!-- Generated by report-styles/scripts/build_styles.py from assets/tokens/canvas.json; do not edit. -->

## Overview

For show, not for decisions: an even grid of near-solid windows with 1 px lines and square corners, monospaced labels, light numerals and one very large figure, optionally over one sharp picture; dark-first.

**Not IBCS-compliant.** It keeps a core of the IBCS® notation (scenarios, variances with impact colours, N/A, same unit same scale) and relaxes the rules listed under Do's and Don'ts. Where IBCS compliance is required, use the IBCS style.

Every style draws the same report page: a key message, four KPI tiles, a time card and a structure card, in the same order and the same columns. Only the look changes; the numbers, their positions and the notation rules do not.

## Colors

Tokens without a prefix are the light theme (the default for print and documents); `dark-*` is the dark theme. Text reaches WCAG AA on every surface it sits on, checked by the build.

- **Primary (#4A4FB0):** the accent for the selected switch and focus; never a data colour.
- **Neutral (#F3F4FA) and Surface (#FFFFFF):** the page and the cards.
- **Scenario AC (#3F449E) and PY (#A6ABDA):** actuals solid and strong, previous year lighter. PL is outlined and FC hatched in the same ink; scenarios are told apart by pattern, not hue.
- **Impact good (#1D7A3A), bad (#C2331F), neutral (#1E62C8):** the tone of a variance only. `impact-good-cvd` (#0B7686) replaces green in the colour-vision mode.
- **Dark:** page #060B1E, AC #FFCEAD, PY #7D82D9.

## Typography

Text in JetBrains Mono, headings in JetBrains Mono, figures in Source Sans 3 with tabular numerals, so columns of numbers align. The key message is 15 px; KPI values 42 px; chart labels 12 px.

## Layout

4 KPI tiles per row, then the time card and the structure card side by side from 1024 px and stacked below it (time first). Gap 16 px, card padding 18 px, at most 3 visuals on a page. No horizontal scroll at any width.

## Elevation & Depth

Flat. Hierarchy comes from the page and card tones and from type weight, not from shadows.

## Shapes

Corner radii: key message 0 px, cards 0 px, tiles 0 px, controls 0 px, chart marks 0 px.

## Components

- **kpi-tile:** label, AC value, PY, ΔPY and ΔPY%. The value shrinks to fit its tile and is never cut.
- **card:** a title, a subtitle naming unit and scenarios, then the chart.
- **mark-ac / mark-py:** columns and bars; all marks of one unit share one scale across the page.
- **variance-*:** a ΔPY or ΔPY% figure in its impact tone.
- **switch / switch-selected:** style and theme switches; the selection is shown by fill, not weight.
- **mark-pl / mark-fc:** plan outlined, forecast hatched, in the scenario ink.
- **chart-axis / chart-grid / chart-label:** the chart furniture; gridlines only where the style allows them.
- **…-dark:** every component again with the dark theme's colours.

## Do's and Don'ts

- Do write a relative variance against the signed reference; show N/A when the reference is zero, negative or rounds to less than half a unit.
- Do let polarity choose the tone only: a variance shown as zero has no colour and no sign.
- Do draw the same unit at the same scale everywhere on the page.
- Do keep every number on the page equal to the view model; every style shows the same set.
- Don't use these chart types: pie, ring/donut, gauge, funnel, radar, traffic light, 3-D, waffle, pictogram, area-scaled-icons, truncated-axis.
- Don't use the accent or a second hue to tell series apart.

Where this style departs from the IBCS rules:

- **SI 1.1:** One decorative picture behind the page, showing in the gaps between the windows (picture themes; off unless the app asks for one). The picture is what a showcase or an event page is remembered by; it carries no information. Condition: Dark theme on screen only, never in print; every text sits on a window that is at least 90 % solid; the picture's credit is on the page, unless the picture is original work.
- **SI 1.2:** A dark coloured page and coloured windows (light theme: a tinted page with white windows). The windows take the picture's darkest colour so page and picture read as one. Condition: Text keeps 4.5:1 on a window over a pure white and a pure black picture, checked by the build; print is always light.
- **SI 2.1:** 1 px lines around every window, an accent line around the main one, square corners. The line separates a window from the picture; chrome only, no shadow, glow or blur.
- **SI 2.2:** AC and the window titles in the theme's own colours instead of neutral greys. Few colours, taken from the picture. Condition: Never green or red; impact colours keep their meaning.
- **SI 2.3:** Monospaced labels (JetBrains Mono) and light-weight numerals. The look of a tiled desktop; figures stay tabular.
- **SI 3.1:** Faint horizontal gridlines on the line chart, values only at the line end and in the Δ% row. A smooth line reads against levels. Condition: Gridlines or full data labels on a visual, never both.
- **CO 1.1:** One very large figure (up to 112 px) in the main window, repeating the first KPI; KPI values 42 px. Read from a stand or a stage; one thing to remember. Condition: It repeats a number of the shared set, never adds one.
- **CO 1.3:** At most 3 visuals a page. The page is looked at, not studied; detail lives in the IBCS page.
- **UN 3.2:** Scenarios by hue and line (AC a solid line, PY dotted; in the ranking PY a tick on the AC bar) instead of fill pattern. The page compares AC with one reference only. Condition: Hue separates AC from ONE reference; any further scenario keeps its IBCS fill; both scenarios are named in the subtitle.
- **CH 4.1:** The line chart keeps its own value scale instead of one px per unit across the page. A line is read against its labelled gridlines, not by comparing lengths with the ranking's bars. Condition: Gridlines start at zero and are labelled; bars and columns of one unit still share one scale.
