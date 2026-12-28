# Testing

What proves that a styled page can be trusted, and how to run it — for this repository and for your own app.

## Numbers that can be trusted

| Question | Check | Where |
|---|---|---|
| Do the parts add up to their totals? | `totals` in the input; mismatches in `vm.checks`, shown on the page | view model |
| Does every view show the same numbers? | the reconcile test: every `data-k` text in every style, desktop and phone, equals the view model | `reconcile.test.tsx` |
| Does every style show the whole shared set? | every KPI's AC, PY, ΔPY, ΔPY%; every item's AC and ΔPY%; every time point's ΔPY% that fits, and always the largest, the smallest and the last | `reconcile.test.tsx`, `check-previews.mjs` |
| Is the same unit drawn at the same scale? | the drawn length per unit of every value mark, per unit, across charts (±2 %) | `scale.test.tsx`, `check-previews.mjs` |

## In this repository

```sh
S=plugins/report-styles/skills/report-styles
uv run --with jsonschema python -I $S/scripts/build_styles.py --check   # tokens: schema, guardrails, generated files current
cd $S/assets/react-reference
npm ci && npm run typecheck && npm test                                 # components (vitest)
npm run previews                                                        # build the preview app
NODE_PATH=<node_modules with playwright> npm run check-previews         # the sample in Chrome
npm run check-previews -- --data people                                 # quarters, inverse polarity
npm run check-previews -- --data service                                # large counts, negative variances, a score
npm run check-previews -- --data stress                                 # long names, six-digit values, 24 months
npm run check-previews -- --backdrop night-sky                          # with a picture theme; the same for dusk
cd - && python3 -m pytest -q tests                                      # repository: manifests, links, assets, leak scan
for f in plugins/report-styles/skills/style-*/assets/DESIGN.md; do      # Google's DESIGN.md linter: no errors, no warnings
  npx -y @google/design.md@0.4.0 lint "$f" | jq -c '.summary'; done
```

`tests/test_repo.py` also runs the consumer tests when a checkout of simmelsgaard-reporting-skills is next to this
repository (or `IBCS_SKILLS_REPO` points at one): every Deneb overrides file through the real sync script, every
Power BI theme through the IBCS linter.

## The browser check on your own app

`check-previews.mjs` serves a static build on 127.0.0.1, opens it in Chrome (Playwright) in every offered style and
both themes at 1280, 820 and 390 px (`--widths`), saves screenshots, and closes everything when done:

```sh
node <report-styles>/assets/react-reference/scripts/check-previews.mjs \
  --site dist --page index.html --styles soft,ibcs --theme-default dark --out shots
```

Your entry must expose what the page should show, as the preview app does:

```ts
const vm = buildKeyFigures(page);
(window as any).__REPORT_STYLES__ = {
  expected: expectedTexts(vm), headline: vm.message.flatMap((p) => (p.k ? [p.k] : [])),
  shared: { desktop: sharedKeys(vm, false), phone: sharedKeys(vm, true) }, tokens: STYLE_TOKENS,
};
```

It fails on: a number that differs from the view model; a missing shared number or key-message number; a page that
leaves the shared layout or places tiles and cards differently across styles; a chart label that overlaps another
or leaves its card; charts of one unit at different scales; horizontal scroll; a console error; any request to
another host; a style font that did not load; the wrong default theme; print not light; the CVD toggle; the
keyboard on the switches.

With `--backdrop <id>` it also fails when: a style that accepts pictures shows none in the dark theme; IBCS, Contrast,
the light theme or print shows one, or even downloads it; the credit is missing, or shown for an original picture; a text sits on the picture instead of
a window that is at least 88 % solid. Your entry must read `?backdrop=`
and add `pictures: BACKDROPS` to the object above, as `previews/main.tsx` does.

## The playground

[The playground](playground.md) runs the same checks live while you change the style, width and every number.

## CI

`.github/workflows/ci.yml`: repository tests (with the consumer tests against simmelsgaard-reporting-skills), the
components (typecheck, tests, previews, the browser check on all four pages at three widths, and with each picture theme), the DESIGN.md lint
(`@google/design.md` 0.4.0 on every style; any error or warning fails the job), and `claude plugin validate --strict`
for the marketplace and the plugin.
