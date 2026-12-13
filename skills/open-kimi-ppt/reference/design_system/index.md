# Design system index

The skill ships **60 presets in two libraries**. They are *different designs*, not two versions of the same one: when a preset name exists in both, the two files specify different colour palettes (typically only 0-3 shared hex values) and different layout skeletons.

| Library | Path | Document shape | Use it when |
|---|---|---|---|
| **main** | `main/<category>/<preset>/design.md` | PART A (category baseline) + PART B (signature system): palette, layout skeleton, typography scale, chart language, slide-type table, density baseline | The user names a preset, or you need a concrete, directly implementable spec |
| **extra** | `extra/<category>/<preset>/design.md` | 11-chapter style specification (style positioning, page skeleton, content layout, colour system, fonts, chart language, tables, components, prohibited items, checklist) | The user names a preset that only exists here, or you want the longer design rationale |

## How to pick

1. Read this index first. Never `ls -R` the directory tree.
2. If the named preset exists in **both** libraries it is ambiguous - ask the user which one, or pick **main** and say so. The path makes the choice explicit: `main/consulting/indigo-due-diligence/` vs `extra/strategy/indigo-due-diligence/`.
3. Read exactly **one** preset file. Do not blend two presets - mixing design styles is forbidden.
4. Fonts named by a preset may not be bundled offline - check `reference/fonts.md` and apply its fallback map.

## main library (30)

### consulting - Consulting / Strategy

| Preset | Style | Path |
|---|---|---|
| `apricot-white-brief` | A professional, high-density consulting presentation benchmarked against top-tier strategy firms… | `main/consulting/apricot-white-brief/design.md` |
| `indigo-due-diligence` | A professional, information-dense consulting presentation benchmarked against top-tier strategy … | `main/consulting/indigo-due-diligence/design.md` |
| `marine-blue-research` | Professional, information-dense consulting presentations benchmarked against the style of leadin… | `main/consulting/marine-blue-research/design.md` |
| `moss-green-transformation` | A professional, information-dense consulting presentation benchmarked against leading strategy f… | `main/consulting/moss-green-transformation/design.md` |
| `pine-green-strategy` | A professional, high-density consulting presentation benchmarked against top-tier strategy firms… | `main/consulting/pine-green-strategy/design.md` |
| `red-black-growth` | A professional, information-dense consulting presentation benchmarked against leading strategy f… | `main/consulting/red-black-growth/design.md` |

### finance - Finance

| Preset | Style | Path |
|---|---|---|
| `black-gold-ledger` | Institutional-grade investment research presentations, benchmarked against top-tier fund researc… | `main/finance/black-gold-ledger/design.md` |
| `ebony-ledger` | Institutional-grade investment research presentations, benchmarked against top-tier fund researc… | `main/finance/ebony-ledger/design.md` |
| `honey-orange-memo` | Institutional-grade investment research presentations, benchmarked against top-tier fund researc… | `main/finance/honey-orange-memo/design.md` |
| `lake-blue-memo` | Institutional-grade investment research presentations benchmarked against top-tier fund research… | `main/finance/lake-blue-memo/design.md` |
| `prospect-annual` | Institutional-grade investment research presentations, benchmarked against top-tier fund researc… | `main/finance/prospect-annual/design.md` |
| `rice-paper-annual` | Institutional-grade investment research presentations, benchmarked against top-tier fund researc… | `main/finance/rice-paper-annual/design.md` |

### work - Work report

| Preset | Style | Path |
|---|---|---|
| `blue-flame-brand` | Conclusion-first business reporting, benchmarked against top-tier business reviews and project p… | `main/work/blue-flame-brand/design.md` |
| `electric-violet-business` | A conclusion-first business review benchmarked against top-tier operating reviews and project pr… | `main/work/electric-violet-business/design.md` |
| `moon-white-imagery` | A conclusion-first business performance report benchmarked against top-tier operating review mee… | `main/work/moon-white-imagery/design.md` |
| `sky-blue-wayfinding` | A conclusion-first business performance report benchmarked against top-tier operating review mee… | `main/work/sky-blue-wayfinding/design.md` |
| `warm-clay-works` | **Master-crafted**: every page is polished to the standard of a master charging a six-figure fee… | `main/work/warm-clay-works/design.md` |
| `warm-jade-annual-report` | Lead with the conclusion in an operational performance report benchmarked against top-tier busin… | `main/work/warm-jade-annual-report/design.md` |

### promotion - Brand & campaign

| Preset | Style | Path |
|---|---|---|
| `aqua-charity-report` | An emotion-led yet fully auditable brand presentation, benchmarked against top-tier agency annua… | `main/promotion/aqua-charity-report/design.md` |
| `cream-collage` | A brand presentation that leads with emotion while keeping every piece of evidence auditable, be… | `main/promotion/cream-collage/design.md` |
| `pine-soot-pictorial` | An emotion-led yet fully auditable brand presentation, benchmarked against annual reviews from t… | `main/promotion/pine-soot-pictorial/design.md` |
| `silk-yellow-magazine` | An emotion-led, audit-ready brand presentation benchmarked against top-tier agency annual report… | `main/promotion/silk-yellow-magazine/design.md` |
| `silver-gray-luxury-magazine` | A brand presentation that leads with emotion while keeping its evidence auditable, benchmarked a… | `main/promotion/silver-gray-luxury-magazine/design.md` |
| `travel-green-handbook` | A brand presentation that leads with emotion while keeping every piece of evidence auditable, be… | `main/promotion/travel-green-handbook/design.md` |

### academic - Academic

| Preset | Style | Path |
|---|---|---|
| `blue-line-courseware` | A rigorous, formally typeset academic presentation benchmarked against top-tier research talks a… | `main/academic/blue-line-courseware/design.md` |
| `deep-blue-atlas` | Academic presentations benchmarked against top-tier research talks and thesis defenses (NeurIPS/… | `main/academic/deep-blue-atlas/design.md` |
| `paper-white-courseware` | Create rigorous, formally typeset academic presentations at the standard of top-tier research ta… | `main/academic/paper-white-courseware/design.md` |
| `pastel-derivation` | A rigorous, formally typeset academic presentation benchmarked against top-tier research talks a… | `main/academic/pastel-derivation/design.md` |
| `teal-green-academic-defense` | Create a rigorous, formally typeset academic presentation benchmarked against top-tier research … | `main/academic/teal-green-academic-defense/design.md` |
| `wine-red-data` | A rigorous, formally typeset academic presentation benchmarked against top-tier research talks a… | `main/academic/wine-red-data/design.md` |

## extra library (30)

Complementary to `main`; the same preset names exist in both, so a user may name either.

### strategy - Strategy

| Preset | Style | Path |
|---|---|---|
| `dusk-violet-consulting` | A consulting thought-leadership report-style PPT for executives, strategy teams, and research re… | `extra/strategy/dusk-violet-consulting/design.md` |
| `indigo-due-diligence` | For high-information-density scenarios such as commercial due diligence, market research, strate… | `extra/strategy/indigo-due-diligence/design.md` |
| `map-strategy` | For internationalization, regional expansion, business portfolios, ecosystem layout, resource al… | `extra/strategy/map-strategy/design.md` |
| `moss-green-transformation` | For consulting-firm data packs, functional transformation assessments, AI/technology impact quan… | `extra/strategy/moss-green-transformation/design.md` |
| `pine-green-strategy` | For consulting-firm presentations to CEOs, executives, and business leaders covering trend insig… | `extra/strategy/pine-green-strategy/design.md` |
| `red-black-business` | For management reporting on strategic consulting, cost optimization, operational diagnosis, effi… | `extra/strategy/red-black-business/design.md` |

### business - Business

| Preset | Style | Path |
|---|---|---|
| `honey-orange-memo` | A private equity / investment banking memo-type, high-density report style, suitable for syndica… | `extra/business/honey-orange-memo/design.md` |
| `ink-green-market-trends` | A dark, data-driven PPT design system for quarterly crypto-industry research reports, aimed at p… | `extra/business/ink-green-market-trends/design.md` |
| `lake-blue-memo` | A high-density professional PPT style for private-equity investment committees, deal approvals, … | `extra/business/lake-blue-memo/design.md` |
| `lead-gray-quarterly` | Reverse-engineered from: the real visual evidence of a 36-page portrait (US Letter 612×792) in… | `extra/business/lead-gray-quarterly/design.md` |
| `orange-tech` | Suited to formal business reports such as annual performance reviews, business insights, busines… | `extra/business/orange-tech/design.md` |
| `xuan-paper-annual` | An editorial annual-research-publication PPT style: warm rice-white paper, ultra-heavy black opi… | `extra/business/xuan-paper-annual/design.md` |

### work - Work report

| Preset | Style | Path |
|---|---|---|
| `color-stripes-documentary` | Suited to long-form, externally communicated PPTs such as listed-company impact summaries, respo… | `extra/work/color-stripes-documentary/design.md` |
| `mist-blue-travelogue` | An editorial-style research-report PPT aimed at readers in travel, hospitality, destinations, an… | `extra/work/mist-blue-travelogue/design.md` |
| `moon-white-imagery` | Suited for corporate impact reports, ESG/sustainability summaries, and technology-product-and-en… | `extra/work/moon-white-imagery/design.md` |
| `red-white-business` | A landscape PPT aimed at consulting-firm employer branding, talent attraction, corporate culture… | `extra/work/red-white-business/design.md` |
| `sky-blue-wayfinding` | Suitable for quarterly reviews, public-service operations, project progress updates, cross-depar… | `extra/work/sky-blue-wayfinding/design.md` |
| `warm-jade-annual-report` | A landscape report-style PPT for listed-company annual reports, investor relations, ESG and gove… | `extra/work/warm-jade-annual-report/design.md` |

### promotion - Brand & campaign

| Preset | Style | Path |
|---|---|---|
| `cream-collage` | Suitable for culture festivals, city events, brand collaborations, exhibition recruitment, commu… | `extra/promotion/cream-collage/design.md` |
| `fresh-brand` | Suited for brand-style annual impact reports, ESG/DEI/social-responsibility disclosures, and cor… | `extra/promotion/fresh-brand/design.md` |
| `gold-orange-type-journal` | Suitable for type-trend reports, design-research releases, creative case collections, and brand/… | `extra/promotion/gold-orange-type-journal/design.md` |
| `pine-soot-pictorial` | Suitable for commercial-film trend reports, creative-asset library introductions, ad-film direct… | `extra/promotion/pine-soot-pictorial/design.md` |
| `silk-yellow-magazine` | A landscape magazine-style PPT / PDF design system for creative-industry trend reports, award in… | `extra/promotion/silk-yellow-magazine/design.md` |
| `silver-gray-luxury-magazine` | Aimed at listed-company investor communication, luxury-group corporate introductions, and financ… | `extra/promotion/silver-gray-luxury-magazine/design.md` |

### academic - Academic

| Preset | Style | Path |
|---|---|---|
| `blue-line-courseware` | This system is reverse-engineered from a complete experiment-and-measurement-methodology coursew… | `extra/academic/blue-line-courseware/design.md` |
| `dark-themed-data` | A dark, data-driven PPT design system for quarterly crypto-industry research reports, aimed at p… | `extra/academic/dark-themed-data/design.md` |
| `paper-white-courseware` | This system is abstracted from a complete source deck of corporate brand and growth-methodology … | `extra/academic/paper-white-courseware/design.md` |
| `pastel-derivation` | A brand-free design system for math/ML-style deep-dive tutorials: pastel-gradient section covers… | `extra/academic/pastel-derivation/design.md` |
| `pink-purple-diagnosis` | This document is reverse-engineered from a 32-page technical talk source deck, retaining only th… | `extra/academic/pink-purple-diagnosis/design.md` |
| `teal-green-academic-defense` | Applicable scenarios: long academic thesis defenses / research presentations / paper talks (10… | `extra/academic/teal-green-academic-defense/design.md` |

## Name collisions (16)

The same preset name exists in both libraries with **different palettes and layouts**. Treat them as unrelated designs; never assume one is a rewrite of the other.

| Preset | main path | extra path | Shared hex values |
|---|---|---|---|
| `blue-line-courseware` | `main/academic/blue-line-courseware/` | `extra/academic/blue-line-courseware/` | 0 of 9 |
| `cream-collage` | `main/promotion/cream-collage/` | `extra/promotion/cream-collage/` | 3 of 6 |
| `honey-orange-memo` | `main/finance/honey-orange-memo/` | `extra/business/honey-orange-memo/` | 0 of 14 |
| `indigo-due-diligence` | `main/consulting/indigo-due-diligence/` | `extra/strategy/indigo-due-diligence/` | 2 of 12 |
| `lake-blue-memo` | `main/finance/lake-blue-memo/` | `extra/business/lake-blue-memo/` | 1 of 13 |
| `moon-white-imagery` | `main/work/moon-white-imagery/` | `extra/work/moon-white-imagery/` | 0 of 15 |
| `moss-green-transformation` | `main/consulting/moss-green-transformation/` | `extra/strategy/moss-green-transformation/` | 3 of 9 |
| `paper-white-courseware` | `main/academic/paper-white-courseware/` | `extra/academic/paper-white-courseware/` | 0 of 6 |
| `pastel-derivation` | `main/academic/pastel-derivation/` | `extra/academic/pastel-derivation/` | 0 of 14 |
| `pine-green-strategy` | `main/consulting/pine-green-strategy/` | `extra/strategy/pine-green-strategy/` | 1 of 14 |
| `pine-soot-pictorial` | `main/promotion/pine-soot-pictorial/` | `extra/promotion/pine-soot-pictorial/` | 2 of 5 |
| `silk-yellow-magazine` | `main/promotion/silk-yellow-magazine/` | `extra/promotion/silk-yellow-magazine/` | 1 of 9 |
| `silver-gray-luxury-magazine` | `main/promotion/silver-gray-luxury-magazine/` | `extra/promotion/silver-gray-luxury-magazine/` | 1 of 10 |
| `sky-blue-wayfinding` | `main/work/sky-blue-wayfinding/` | `extra/work/sky-blue-wayfinding/` | 0 of 7 |
| `teal-green-academic-defense` | `main/academic/teal-green-academic-defense/` | `extra/academic/teal-green-academic-defense/` | 1 of 12 |
| `warm-jade-annual-report` | `main/work/warm-jade-annual-report/` | `extra/work/warm-jade-annual-report/` | 0 of 7 |

## Category cross-reference

Three different taxonomies coexist. Use this table to move from what the user asked for to a concrete preset.

| `reference/slides_categories.md` scenario (reader task) | main categories | extra categories |
|---|---|---|
| Analysis & decision | `consulting`, `finance` | `strategy`, `business` |
| Business proposal | `finance` | `business`, `promotion` |
| Management reporting | `work` | `work`, `business` |
| Academic research | `academic` | `academic` |
| Education & training | `academic` | `academic` |
| Tech & engineering | `consulting`, `work` | `strategy`, `business` |
| Brand / creative showcase | `promotion` | `promotion` |

`slides_categories` is organised by **reader task**; `main` and `extra` by **domain**. When the user names a scenario rather than a preset, read the scenario document first (`reference/slides_categories/<scenario>.md`), then pick a preset from the matching domain above.

