# Antibody design system

How Antibody looks and sounds. Read this file before writing any UI, component, chart, landing section, PR template or product copy. If something is not covered here, decide from the principles section instead of inventing a new pattern, then write the decision down in this file.

## The idea behind the look

Antibody treats a recurring review comment as an infection and the rule that stops it as an antibody. The interface is a quiet, dark lab: almost everything is bone on black, and color is rare. Red is the infection and the brand accent. Stone blue is immunity. Nothing else gets a color.

## Principles

1. **Color is rare.** Inside the product, a colored element tells the user "this is a problem" or "this is resolved", and anything else is bone or muted. Outside it, red is the brand accent and may fill a landing footer, a card background or a small mark that should catch the eye.
2. **Red means problem in the product, and accent everywhere else.** In the dashboard, PR text and charts it marks recurring comments, failing groups, budget alerts and errors. On the landing it is the accent for the footer, card backgrounds and small things that must stand out. It is never the primary button, which stays bone.
3. **Typography creates hierarchy, not boxes.** Try a size or weight change before adding a border or a background.
4. **One surface per screen.** The background is flat `void`. A card never sits inside another card.
5. **Evidence over claims.** Every number links to where it came from: a PR, a comment, a run. No metric is shown without its source.
6. **Minimal and geometric.** No gradients, no glow, no shadows, no glassmorphism, no illustrations of robots or cells, no icons inside colored tiles.
7. **One primary action per screen.**
8. **Never use the em dash character.** Separate ideas with a period or a comma.

## Palette

Dark is the default. Five base colors, plus derived tokens for text and lines.

```css
:root {
	--color-void: #08080a;
	--color-surface: #121215;
	--color-bone: #e8e4dc;
	--color-bone-bright: #f3efe8;
	--color-muted: #8e8b85;
	--color-line: rgba(232, 228, 220, 0.1);
	--color-line-strong: rgba(232, 228, 220, 0.18);

	--color-infection: #d7261e;
	--color-infection-bright: #e0261e;
	--color-infection-deep: #c0141c;
	--color-infection-text: #f0483d;

	--color-immune: #6e87a8;
	--color-immune-text: #8ba3c2;
}
```

| token                    | role                                                                                               |
| ------------------------ | -------------------------------------------------------------------------------------------------- |
| `--color-void`           | page background                                                                                    |
| `--color-surface`        | the only secondary surface: a panel, a code block, a selected row                                  |
| `--color-bone`           | body text                                                                                          |
| `--color-bone-bright`    | headings, the wordmark, the primary button background                                              |
| `--color-muted`          | metadata, timestamps, secondary labels (5.9:1 on void)                                             |
| `--color-line`           | borders and dividers, always subtle                                                                |
| `--color-infection`      | marks that signal a problem: dots, chart lines, bars, the logo fragment                            |
| `--color-infection-deep` | background of an infection tag, with bone text (5.5:1)                                             |
| `--color-infection-text` | red text at small sizes (5.4:1 on void). Plain `--color-infection` text only at 18px and up        |
| `--color-immune`         | marks that signal immunity: resolved groups, falling recurrence, merged antibodies (5.4:1 on void) |
| `--color-immune-text`    | stone text when it must read at small sizes (7.7:1 on void)                                        |

Light variant, for the README in light mode, printed reports and social images on a light background:

```css
[data-theme="light"] {
	--color-void: #f3efe8;
	--color-surface: #e8e4dc;
	--color-bone: #08080a;
	--color-bone-bright: #08080a;
	--color-muted: #5c5a56;
	--color-line: rgba(8, 8, 10, 0.12);
	--color-infection-text: #c0141c;
	--color-immune-text: #4a6385;
}
```

The surface and the two light-variant text tones were derived from the base palette. Check them visually before locking them.

## Typography

Decided on 2026-11-21: Mona Sans for display, Inter for text, Geist Mono for evidence. Three roles:

- **Display (hero and brand phrases):** Mona Sans, light to medium weight, the wordmark at width 125. Never below 24px.
- **Text and interface:** Inter. Section titles, body, labels.
- **Evidence:** Geist Mono for anything a developer would copy or compare: file paths, rule names, commands, counts, costs, PR numbers.

Avoid the pairing Instrument Serif plus Geist: it is the most common startup combination of 2026. Paid fonts (GT Canon, Edgar, Die Grotesk, Berkeley Mono) wait until there is traction.

```css
--font-display: "Mona Sans", ui-sans-serif, system-ui, sans-serif;
--font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
--font-mono: "Geist Mono", ui-monospace, monospace;
```

| role                          | font    | size       | weight | tracking |
| ----------------------------- | ------- | ---------- | ------ | -------- |
| hero title                    | display | 48 to 72px | 400    | -0.02em  |
| page title                    | sans    | 28 to 32px | 600    | -0.02em  |
| section title                 | sans    | 18 to 20px | 600    | -0.01em  |
| key number (recurrence, cost) | mono    | 32 to 48px | 500    | 0        |
| body                          | sans    | 15 to 16px | 400    | 0        |
| label, metadata               | sans    | 13px       | 500    | 0        |
| path, command, code           | mono    | 13 to 14px | 400    | 0        |

The product UI (dashboard) uses sans and mono only. The display face belongs to the landing page, the README banner and talks.

Sentence case everywhere. No all-caps labels or eyebrows above titles. Equivalent peers share size and weight.

## Spacing and shape

8px scale, nothing in between:

```css
--space-1: 4px;
--space-2: 8px;
--space-3: 12px;
--space-4: 16px;
--space-6: 24px;
--space-8: 32px;
--space-12: 48px;
--space-16: 64px;
```

- Radius: 8px for buttons, inputs and tags, 12px for panels. Never more than two radius values on one screen.
- Borders: `1px solid var(--color-line)`. No shadows to fake depth.
- Generous negative space. Dense tables are fine, dense decoration is not.

## Components

- **Primary button:** `--color-bone-bright` background, `--color-void` text, 8px radius, no shadow. There is only one per screen.
- **Secondary button:** transparent, `1px solid var(--color-line-strong)`, bone text.
- **Infection tag** ("Recurring", "5 PRs"): `--color-infection-deep` background, bone text, 999px radius.
- **Immune tag** ("Resolved", "Merged"): transparent, `1px solid var(--color-immune)`, `--color-immune-text` text, 999px radius.
- **Pending or neutral tag:** transparent, `1px solid var(--color-line-strong)`, muted text.
- **Group row** (a recurring problem): a 6px dot in infection red or immune stone, the group name in bone, counts in mono muted, the sources as plain text, and a link to the evidence. No card around it, just a divider.
- **Code and diffs:** `--color-surface` background, mono, added lines marked with stone, removed lines with infection red at low opacity. Never green. The one exception is a landing card that reproduces real GitHub UI (a review thread, a pull request, its diff): it keeps GitHub's own dark colors, green included, because it is product evidence.
- **Charts:** recurrence lines in infection red, immunity in stone, axes and grid in `--color-line`, labels in muted mono. One series highlighted at a time. No area fills, no gradients, no 3D.
- **Empty states:** one sentence that says what will happen next ("No recurring comments yet. The next run is in 2 days."). No illustration.

## Motion

Motion explains state changes and never decorates.

- Easing `cubic-bezier(0.16, 1, 0.3, 1)`. Durations: 150ms feedback, 250ms state change, 400ms layout.
- Moves allowed: fade with a 8px rise for entering content, and a crossfade when a group changes from infection to immune (red dot to stone dot). That color change is the product's signature moment.
- Respect `prefers-reduced-motion`: keep opacity and color, drop movement.

### Landing sections (decided on 2026-11-23)

- Order after the hero: problem (one GitHub pull request with three reviewer comments), demo, how it works (the wall image in a rounded frame with an interactive steps card), proof, closing footer. No features grid. No FAQ and no navbar after the hero: the navbar is absolute and scrolls away with the hero.
- Hero: `portal.webp` full bleed, headline in two lines, one muted description that fades out toward its last line, one bone button. No secondary link.
- Headings use `TextAnimate` (`packages/ui/src/textanimate.tsx`, adapted from Magic UI): words blur in and rise one by one, 1.2s, ease-out, once. Blocks use `Reveal`: opacity, 10px blur and a 16px rise over 1.2s, staggered 140ms, once. No scroll-linked transforms. Both rest fully visible under `prefers-reduced-motion`.
- The demo is a tablist of four steps (collect, group, fix, open) that autoplays only while in view, pauses on hover and has a visible pause control. It never autoplays under `prefers-reduced-motion`.
- Images: `wall.webp` sits full width behind the how it works heading, `footer.webp` is the footer. Never two images stacked back to back. All go through `next/image` at quality 100 (`qualities` in `next.config.ts`), from 100% quality WebP sources.
- The footer keeps the whole image (moon and cliff visible), with its content vertically centered in the left 56% of the image and never over the cliff. No copyright bar.
- Proof numbers stay labeled as private beta figures with their source line until real numbers exist.

## Logo

- **Chosen on 2026-11-18: the antibody Y.** A red antibody Y with two short lines at its sides. It replaces the chevron chosen on 2026-11-16. It stays geometric, flat and readable at 16px. The red is the infection being captured, so it is the one decorative use of red allowed.
- `branding/` has three folders. `logo/` holds the mark exported from the Figma source on 2026-11-19: `white.svg` (bone `#f3efe8`, for dark backgrounds and the default in the product), `black.svg` (`#08080a`, for light backgrounds), `accent.svg` (red `#d7261e`, the infection captured, for accents and social), `mono.svg` (`currentColor`) and `favicon.svg` (bone mark on a rounded void square, readable at 16px). `images/` holds the eight cinematic images. `banner/` holds the README banner, a 1920x640 crop of `images/field.webp`. The Figma file is the source of truth: re-export instead of editing the paths by hand.
- Images are WebP at 1920px, and the web app serves the same 1920px files from `apps/web/public/branding/` without recompressing them (`unoptimized`). The recurring character is a dark, hooded figure, Antibody as a person: black sky, red ground, cold stone. Use them for the landing, social images and talks, never inside the product UI.

  | file                            | shows                                                                                     | use                                      |
  | ------------------------------- | ----------------------------------------------------------------------------------------- | ---------------------------------------- |
  | `images/monolith.webp`          | the figure facing the monolith carved with the Y                                          | landing hero                             |
  | `images/field.webp`             | a giant Y over a field of Ys                                                              | README banner (cropped), landing, launch |
  | `images/fork.webp`              | a stone path forking into a Y across the red field                                        | how it works                             |
  | `images/gate.webp`              | the figure at the foot of the monolith                                                    | setup                                    |
  | `images/path.webp`              | a path between Ys toward the figure                                                       | landing, social images                   |
  | `images/cliff.webp`             | the figure on a cliff over carved stones                                                  | secondary sections                       |
  | `images/impact.webp`            | the monolith landing in a cloud of dust                                                   | announcements                            |
  | `images/watcher.webp`           | the figure from behind, square                                                            | avatar, OpenGraph                        |
  | `images/footer.png` and `.webp` | the figure on a cliff of ancient columns above a red sea, red monochrome with a pale moon | landing footer                           |
- Whatever draws the mark must stay geometric, flat, two colors at most (bone plus red) and readable at 16px.
- Wordmark: `antibody`, lowercase, in the text font at weight 600 with tight tracking. Outline it before print use.
- Never use a literal antibody molecule illustration, a virus, a shield or a robot.

## Voice and tone

Product copy is in English, because Antibody is open source and global. Short sentences, active verbs, numbers instead of adjectives, a calm and precise tone.

Taglines:

- Every review comment, only once.
- Build immunity.

| do                                                   | don't                                                |
| ---------------------------------------------------- | ---------------------------------------------------- |
| "This comment appeared in 5 PRs in 3 weeks."         | "AI-powered insights to supercharge your workflow!"  |
| "Added one rule to `.claude/rules/api.md`."          | "We optimized your harness for maximum performance." |
| "No new comments since the last run. Nothing to do." | "Great news! Everything looks amazing!"              |
| "This run cost USD 0.04."                            | "Affordable, cost-effective AI."                     |

- Say what changed, why, and where the evidence is. In that order.
- No exclamation marks, no emojis in product copy, no "magic", "supercharge", "seamless" or "revolutionary".
- Name files, rules and PRs exactly. Developers trust precision.

## Pull request style

The PR is the screen most people see, so it follows the same rules in Markdown:

```text
Antibody: avoid any in packages/api

Appeared in 5 PRs in 3 weeks: CodeRabbit (3), human reviewers (2)

Changes
  .claude/rules/api.md   +4 lines   new rule, scoped to packages/api/**
  .antibody/memory.md    +1 line    learned convention

Evidence: #212 #219 #224 #230 #233
Cost: USD 0.04   Reply /antibody ignore to dismiss
```

- Title: `Antibody: <what the rule prevents>`, sentence case, under 60 characters.
- First line: the recurrence, with counts and sources.
- A short table or aligned list of changed files with line counts.
- Evidence as PR links, then cost and the dismiss command.
- No images, no badges, no external URLs other than github.com.
