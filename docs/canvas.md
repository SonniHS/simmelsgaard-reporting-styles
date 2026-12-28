# Canvas and picture themes

> **Canvas is for show, not for decisions, and it is not IBCS-compliant.** Reports people make decisions from use the
> IBCS style. No picture is ever drawn behind the IBCS style, whatever the app asks for.

Two things that go together but are separate:

- **Canvas** is a style like the others: an even grid of near-solid windows, monospaced labels, light numerals, one
  very large figure. It works without a picture.
- **A picture theme** (`backdrop`) is an optional layer beside `style` and `theme`: one sharp picture behind the page.
  It is off unless the app sets it. Two ship: `night-sky` and `dusk`.

![Canvas over the night sky](previews/canvas-dark-night-sky-1280.jpg)

## In a Microsoft Fabric App (or any React app)

Copy `src/report-styles` into the app as in [web apps](web-apps.md); the pictures come along in `backdrops/`. Then:

```tsx
import "./report-styles/styles/index.css";
import { StyleProvider, TopBar, KeyFiguresPage } from "./report-styles";

<StyleProvider styles={["canvas", "ibcs"]} theme="dark" backdrop="night-sky">
  <TopBar brand="Our stand" />
  <KeyFiguresPage data={page} />
</StyleProvider>
```

- Vite bundles the picture from the CSS, so the page asks no other server for it. A picture is only downloaded when it
  is shown. With another bundler, give `.jpg` a file loader (see `scripts/build-previews.mjs`).
- `styles={["canvas", "ibcs"]}` gives visitors a switch to the exact page. The picture disappears there by itself.
- A page with its own skeleton instead of `ReportPage`: put `<PictureCredit />` where readers see it (it is empty for
  `night-sky`, which is our own picture), give every text a
  window (`background: var(--rs-color-surface-window)`), and keep `StyleProvider`'s default `root`.
- The app's own filters belong outside the report page. A filter window beside the page fits the look: same line, same
  gap, as tall as the page.
- Before you publish: `node check-previews.mjs --site dist --page index.html --styles canvas,ibcs --backdrop night-sky`
  if your entry reads `?backdrop=` as `previews/main.tsx` does. See [testing](testing.md).

## Which styles take a picture

| Style | Picture | Note |
|---|---|---|
| Canvas | yes | built around it; takes the picture theme's colours. Windows 90 % solid |
| Showcase, Soft, Annual, Wallboard, Terminal | yes | keep their own colours and corners. Windows 92 % solid |
| Graphic | yes | works, but gives up its open newspaper page: every figure gets a box |
| Contrast | **no** | its AAA promise does not hold: a white window border on a white part of a picture has 1:1 contrast |
| IBCS | **no** | a decorative picture breaks SI 1.1 (no clutter) and SI 1.2 (no coloured backgrounds), and this is the style that keeps them |

A picture shows in the **dark theme on screen** only. The light theme and print keep the plain page: light windows
over a picture lose the look, and light pictures with hard outlines turn into restless fragments in the gaps.

With a picture on, any style also relaxes SI 1.1 and SI 1.2 (`BACKDROP_RELAXES`). None of the styles is IBCS-compliant
with or without it, except IBCS, which never has it.

## Add a picture theme

1. **The picture**: `react-reference/src/report-styles/backdrops/<id>.jpg`, 2560 px wide, under 600 kB (the build
   fails above that). Strip its metadata.
2. **The data file**: `assets/tokens/backdrops/<id>.json`, checked against `backdrop.schema.json`:

   ```json
   {
     "id": "harbour", "label": "Harbour",
     "picture": {
       "file": "harbour.jpg", "position": "50% 40%",
       "credit": "Painting: …, 1874", "source": "https://…",
       "rights": "Public domain (the painter died in …)."
     }
   }
   ```

   `position` is the part to keep when a window crops the picture. Add `color` (`light` and `dark`, the same roles as
   in a style file) to give Canvas colours of its own for this picture; leave it out to keep Canvas' navy and peach.
   For a picture you made yourself, with nothing of anyone else's in it, write `"original": true` instead of `credit`
   and `source`; the page then shows no credit line. One of the two is required.
3. **An entry in `NOTICE`** (both copies): file name, author, source and terms, or that it is original work.
4. Run `build_styles.py`. It writes the CSS, the types and the Power BI themes, and fails when a text or a mark is too
   weak on a window. It checks against pure white and pure black, the brightest and darkest any picture can be, so you
   need not measure the picture.
5. Run the previews and `npm run check-previews -- --backdrop <id>`, and look at desktop and phone.

## Choose a picture

- **Dark, with depth**: a night sky, a painting at dusk. The windows take its darkest colour.
- **No hard outlines or large light areas.** Only strips of the picture show, between the windows; a print with
  contours or a bright sky becomes fragments.
- **Sharp**, not blurred: it is the one decorative thing on the page.
- **Works cropped**: a wide screen shows its middle band, a phone a narrow upright slice.
- **No people, logos, trademarks or readable text**, and nothing that says something about the numbers.

## Check its rights

A picture found online is not free to use because it can be downloaded. Before it goes in:

1. Find the **original source**, not the wallpaper site: the museum, the agency, the photographer.
2. Read the terms there. Good: public domain, CC0, or a licence that allows changes and commercial use with credit.
   Not good: "free for personal use", non-commercial, no-derivatives, or nothing stated.
3. **Paintings**: the painter must have died more than 70 years ago (EU). Check the photograph of the painting as well.
4. **Public agencies**: "free to use" often covers only the agency's own pictures. One made with partners, or processed
   by named people, may need their permission too. Never use the agency's logo or suggest that it endorses the page.
5. Write down the source, the terms and the date you read them, put the terms in `rights` and the credit in `credit`.
6. **Still unclear? Do not use it.** A picture you make yourself has none of these questions.

`night-sky` is original work made for this repository, generated by code from random numbers, and needs no credit. The
`dusk` painting is **not** under this repository's MIT and CC BY-SA licences; its credit stands in the page footer
whenever it shows. Do not remove it. See [NOTICE](../NOTICE).
