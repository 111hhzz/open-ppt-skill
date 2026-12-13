# Font system

> **Read this before choosing a font.** The skill ships a *subset* of the official font library. Choosing a font whose data file is not bundled locally will fail to embed in the PPTX and silently fall back to a system font in the exported file. See [Availability](#availability) first.

## Availability

Three tiers. Check the tier **before** you write a `fontFamily` value.

| Tier | Meaning | Safe to use offline |
|---|---|---|
| **A — bundled** | The `.fntdata` font data ships inside `editor/neo-ppt/fonts/fnt/`. Embeds correctly with no network. | ✅ Yes — **default to these** |
| **B — network only** | The font exists in the official library but its data file is **not** bundled. It renders in the browser preview (the OS may substitute a similar face) but **cannot be embedded** into the exported PPTX. | ⚠️ Only if the user accepts a non-embedded font |
| **C — unsupported** | The font is not in the official editor's font list at all. Referencing it makes the editor show an "unsupported font" warning. | ❌ No |

**Rule of thumb: if a Chinese deck needs a Chinese typeface, use `MiSans` (Tier A) unless the design system explicitly requires otherwise.**

## Selection principles

1. Language matching: when the user's query is in Chinese or a Chinese PPT deliverable is requested, both Chinese and English fonts need to be specified; otherwise, only English fonts need to be set
2. Selection approach: it is recommended to prioritize highly readable fonts for body text, and to use stylized fonts plus special treatments (all caps, widened letter spacing, bold, italics, etc.) in titles or special pages to strengthen the style
3. The font combination must support the overall visual style positioning
4. Name consistency: **make sure font names are exactly identical, including capitalization and spaces, so that the model can use them correctly**
5. **Only use Tier A fonts unless the user explicitly accepts a non-embedded font.** A design system that names a Tier B font must fall back to the Tier A equivalent listed in [Fallback map](#fallback-map) below

## Tier A — bundled and safe to use

### English fonts

| Font name | Font type | Style and characteristics | Suitable scenarios | Stylized font |
|---|---|---|---|---|
| Liter | Sans-serif | Modern neo-grotesque style; low contrast, balanced proportions, optimized for screens; clean and rational | Tech, product | No |
| HedvigLettersSans | Sans-serif | A "non-designer perspective" design; slightly irregular with a distinctive personality and strong brand character | Creative design, branding | No |
| Oranienbaum | Serif | Modern high-contrast serif; strongly geometric with elegant lines and a classical temperament | Culture, art, fashion | No |
| QuattrocentoSans | Sans-serif | Classic, elegant sans-serif; gentle, highly readable, clear at small sizes | Academic, corporate, education | No |
| SortsMillGoudy | Serif | Revival of the classical print style of Goudy Old Style; soft serifs, pleasant to read | Literature, humanities | No |
| Unna | Serif | Neoclassical serif with a pronounced vertical rhythm; elegant yet forceful | Literature, publishing, academia | Yes |
| Coda | Sans-serif | Rounded and friendly; soft curves, high openness | Business, friendly brand tone | Yes |
| Jersey15 | Sans-serif (sports style) | Sports jersey style; squared structure with a noticeable grid feel (supports English + digits only) | Sports, tech showcase pages | Yes |
| Jersey20Charted | Pixel font (grid shading) | Sports-number style with a shaded grid that reinforces an athletic texture (supports English + digits only) | Sports, mechanical, decorative showcase pages | Yes |
| LuckiestGuy | Sans-serif (display) | Chunky cartoon display face; strong personality | Titles, playful pages | Yes |
| PressStart2P | Pixel font | Classic 8-bit arcade face; blocky and retro | Game, tech, pixel-art pages | Yes |

### Chinese fonts

| Font name | Font type | Style and characteristics | Suitable scenarios |
|---|---|---|---|
| MiSans | Sans-serif (heiti) | Xiaomi system font; clean and modern, variable weights, excellent on-screen rendering (multilingual support). **The only bundled Chinese typeface — use it for every Chinese deck** | Tech, corporate, product, and the default choice for Chinese text |

## Tier B — in the official library, but not bundled

These render in the browser preview but are **not embedded** into the exported PPTX: the exporter downloads the font data from `neo-design-static/g-font/`, which does not exist in the offline mirror, so the fetch fails and the font is dropped.

**Prefer the Tier A fallback listed for each row.** Only use the original name when the user has confirmed that a non-embedded font is acceptable.

| Font name | Font type | Style and characteristics | Suitable scenarios | Tier A fallback |
|---|---|---|---|---|
| Noto Sans SC | Sans-serif (heiti) | A branch of Source Han Sans; well-regulated structure, neutral style, extremely broad coverage | Report-style | `MiSans` |
| 思源宋体 | Serif (songti) | Source Han Serif; refined songti structure with stroke contrast; elegant reading experience | Literature, design, formal presentations | `Oranienbaum` for Latin titles + `MiSans` for CJK body |
| 得意黑 | Sans-serif (slanted heiti) | Smiley Sans; tall, slanted heiti combining humanist and geometric qualities with a strong modern feel | Creative tech, brand display | `Liter` + `MiSans` |
| LXGW Bright | Serif (fangsong/kaiti) | LXGW WenKai family; combines fangsong and kaiti characteristics; gentle and clear letterforms | Literature, education, humanities | `Liter` + `MiSans` |
| ZCOOL KuaiLe | Handwriting (rounded) | Lively, cute, playful and cartoonish; youthful energy | Anime, children, entertainment | `Coda` |
| 精品点阵体 | Pixel font | 9×9 dot-matrix pixel style; an extremely retro electronic feel | Games, tech, pixel art | `PressStart2P` |
| 站酷文艺体 | Handwriting | Zcool WenYi; clean and fresh with a slight handwritten feel and a strong literary/artistic vibe | Light design, lifestyle | `Liter` + `MiSans` |
| 阿里妈妈刀隶体 | Calligraphy (clerical script) | Alimama DaoLi; clerical-script style with blade-like strokes; strength and archaic simplicity combined | China-chic, culture, art displays | `Oranienbaum` |
| 飞波正点体 | Calligraphy (brush) | Feibo Zhengdian; brush-writing style with heavy strokes, full of power | Film posters, e-commerce, brand display | `Oranienbaum` |
| 程荣光刻楷 | Calligraphy (regular script) | Cheng Rong Guang Ke Kai; pen-script feel with a classical Chinese flavour | Culture, guofeng themes | `Oranienbaum` |
| 站酷庆科黄油体 | Rounded display | Soft, rounded, friendly display face | Brand, lifestyle | `Coda` |
| Long Cang | Handwriting (brush) | Loose, energetic brush-script | Calligraphy, art | `Unna` |

## Tier C — not supported by the editor

These names are **not** in the official editor's font list. Setting them makes the editor report an unsupported font and skip the family entirely.

| Font name | Note |
|---|---|
| 阿里妈妈东方大楷 | Use `Oranienbaum` for the same "formal Chinese" role |
| 阿里妈妈数黑体 | Use `Liter` + `MiSans` |
| 霞鹜新致宋 | Use `Oranienbaum` + `MiSans` |

## Fallback map

Use this when a design system (see `reference/design_system/`) specifies a font that is not in Tier A.

| Design-system intent | Use instead |
|---|---|
| Serif Chinese title (思源宋体 / 霞鹜新致宋 / 阿里妈妈东方大楷) | `{latin: Oranienbaum, ea: MiSans}` |
| Sans Chinese title or body (得意黑 / 阿里妈妈数黑体 / 站酷文艺体) | `{latin: Liter, ea: MiSans}` |
| Rounded friendly face (ZCOOL KuaiLe / 站酷庆科黄油体) | `{latin: Coda, ea: MiSans}` |
| Pixel / retro (精品点阵体) | `{latin: PressStart2P, ea: MiSans}` |
| Brush calligraphy (飞波正点体 / Long Cang / 程荣光刻楷) | `{latin: Unna, ea: MiSans}` |
| Humanist sans (LXGW Bright) | `{latin: Liter, ea: MiSans}` |
| Neutral report sans (Noto Sans SC) | `{latin: Liter, ea: MiSans}` |
| Clerical script (阿里妈妈刀隶体) | `{latin: Oranienbaum, ea: MiSans}` |

Keep the `latin` / `ea` split so the Latin and CJK runs keep their intended character while both remain embeddable.

## Custom fonts (Google Fonts)

Use custom fonts to strengthen expressiveness or to fill font categories the built-in list does not cover (e.g. JetBrains Mono for monospace, Archivo Black for ultra-heavy sans-serif, EB Garamond for classical serif), brought in from Google Fonts via `customFonts`: declare `customFonts` in the `.pptd` entry file (see CustomFont in [pptd.md](./pptd.md)); the `family` name must match Google Fonts exactly, and once declared it can be referenced in `fontFamily`.

> Custom fonts require network access: the exporter downloads the font data from the Google Fonts CSS endpoint. They are unavailable in a fully offline run.

Note: custom fonts follow the same "exactly identical names" requirement
