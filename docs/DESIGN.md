# Design and frontend audit

## Direction

RIPPLE is black, white and gold, styled after usm.edu so it feels at home for Southern Miss student leaders. Gold is `#FFD046`, the value in usm.edu's own stylesheet. (Southern Miss Athletics lists `#FFCC00`; the main university site is the closer match for a campus tool.)

- **Black frames the page.** The header, the event band (title, plan facts and tabs), the demo bar and toasts are black.
- **White is where the work happens.** The assistant, the answer, panels and dialogs are white with hairline borders.
- **Gold marks what you can act on.** Primary buttons, the current tab, selected activities, "Do next", the current demo step, and published policy (evidence level 1).

### Borrowed from usm.edu

These are patterns only. RIPPLE uses its own wave mark and name, never the Southern Miss logo, seal or wordmark, and it does not present itself as an official university page.

| On usm.edu | In RIPPLE |
|---|---|
| A gold logo block beside the black navigation bar | A gold block holds RIPPLE's mark beside the black header |
| The current nav item in gold | The current tab label is gold, with a gold bar on the black/white edge |
| Square corners | Corners of 2–6px everywhere; only avatars, status dots, demo step markers and radio buttons are round |
| Uppercase bold gold buttons ("JOIN US ON EAGLE HUB!") | Primary buttons are uppercase, bold and letter-spaced |
| Slab-serif headings (Adelle) on department pages | Headings use [Bitter](https://fonts.google.com/specimen/Bitter), an open slab serif; body text stays Geist |
| The gold left bar on the "Contact Us" block | Callouts ("Do this", "Still need", handover, read-only notice) are white with a gold left bar |
| The gold stripe on top of notices | Dialogs carry a gold top stripe |
| Solid gold blocks for key links | Selected activities are solid gold with black text |

Adelle and Proxima Nova are licensed Adobe fonts, so RIPPLE ships open alternatives locally (Bitter and Geist) and needs no network font request. USM's teal body links are not used, to keep the palette to black, white and gold.

Bright gold is unreadable as text on white (1.5:1). So on white, gold appears as fills, bars and underlines with black text. Links are black with a gold underline. The few gold words, such as "Re-check last year's answer", use a deep gold ink (`#805D00`, 6:1 on white). Black on gold is 14.4:1.

Each status color has one meaning everywhere:

| Color | Meaning |
|---|---|
| Gold | Your move: "Do next", money that needs approval, published policy |
| Red | Not allowed with university money, or late |
| Blue | Ask first, or an office answer (level 2) |
| Green | Answered, approval recorded, vendor instructions ignored |

A text label accompanies every status, so meaning never depends on color alone.

Tints and borders come from [Radix Colors](https://www.radix-ui.com/colors): light scales for the page, and dark gray and amber for the black sections. Each black section re-declares the same design tokens against the dark scales, so one component looks right in either place.

Radix's step-11 text colors are tuned for its own (APCA) contrast model, and on their own tints some fall below WCAG 2's 4.5:1. RIPPLE therefore uses its own inks:

| Ink | Color | On white | On its tint |
|---|---|---|---|
| Red | `#B4232A` | 6.5:1 | 5.7:1 |
| Blue | `#0B5CAD` | 6.7:1 | 6.0:1 |
| Green | `#1A6B47` | 6.5:1 | 5.8:1 |
| Gold | `#805D00` | 6.0:1 | 5.6:1 |
| Secondary gray | `#666666` | 5.7:1 | |

The focus ring is black on white areas and gold on black areas. Text on black is pure white.

Body type is [Geist](https://vercel.com/font) and headings use Bitter, both bundled locally through Fontsource, so there is no network font request. Money and dates use tabular numerals so columns line up. Dates use a non-breaking space, so "Nov 3" never splits across lines.

## References

- **Vercel's [Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines).** The audit checklist for focus, forms, motion, typography, dark mode and copy.
- **Linear's [UI redesign](https://linear.app/now/how-we-redesigned-the-linear-ui).** Dark-first surfaces, less color, and contrast tuned per surface.
- **Ramp's policy agent.** The closest product analog: it reads a company's written spending policy and applies it inside the existing workflow, not in a separate chat window. RIPPLE answers the same way, with a verdict, money, and three short lists instead of a chat transcript.

## Interaction model

- **One question.** The Assistant tab opens on "What are you planning?" The voice button and "Check my plan" sit inside the input box, as in current AI tools.
- **Like any assistant.** A sent message moves into the answer as a quoted "You" line, and the box clears for the next message. A follow-up changes only what it mentions: "About 150 people" keeps the date, venue and activities. Activities add up ("We'll also have a DJ" keeps the food), and "no bounce house" takes one out. This also removes a trap where the box still said "Nov 15" after the plan moved to Dec 1.
- **The answer.** A verdict with an icon, one gold action (for example "Move to Dec 1"), the money as three large figures, and three lists: Do next, Not with university money, and Ask first. Every row opens its source.
- **Tabs.** Proper ARIA tabs: arrow keys, Home and End move between them. The open tab is kept in the URL (`?tab=details`), so a reload or a shared link lands in the same place.
- **Demo controls.** The five-step walkthrough is a solid black bar floating at the bottom of the screen, apart from the product UI. Its button never moves during a pitch. The person switcher lives in the header, where an account menu would be.
- **Naming.** A new event takes its name from the description ("Mugs and Movies inside the RHA center…" becomes "Mugs and Movies") while it is still called "New event". The pencil beside the title renames it at any time.
- **Quote total.** It counts only what's planned. Gratuity and sales tax accept 0. While something is missing, the line under the total says exactly what to add.
- **Delete event.** "Delete event" appears only on an event with no records: no uploaded documents, recorded answers, recorded approvals or next-year plan. That covers an event created by mistake. Deleting asks for confirmation and leaves an audit line. Events with records stay, because future officers depend on them.
- **The black band.** The header shares the page grid: RIPPLE's mark lines up with the event title, and the gold block runs to the left edge as on usm.edu. The event's actions sit together on the right, and a faint gold ripple watermark gives the black some depth.
- **Feedback.** A two-pixel gold progress line shows while a request runs. The answer dims while it is recomputed. Toasts appear above the demo bar.

## Audit changes

| Issue found | Change |
|---|---|
| 4,226 lines of accumulated CSS, much of it for removed features | Rewritten as a token-based stylesheet: Radix scales, five radii, two motion speeds |
| Details tab clipped the plan form and the requirement list inside fixed-height panes | Plan beside "What it takes", graph below, tasks full width; nothing scrolls inside a pane |
| Re-checking the plan with stale text could move the date back | The message moves into the answer; follow-ups merge |
| Graph nodes were `div`s with click handlers | Each node is a real `<button>` |
| Disabled gold buttons looked muddy | Disabled primary buttons turn neutral gray |
| Raw ISO dates ("Due 2026-11-03", "re-check by 2027-07-01") | All dates use `Intl.DateTimeFormat` |
| Decorative icons were exposed to screen readers | Every decorative icon is `aria-hidden` |
| The answer title was not a heading, so column headings skipped a level | The verdict is an `h2`; column titles are `h3` |
| The logo link (22px) and the "Where these came from" toggle (20px) were under 24px | Both are at least 28px tall |
| Several controls had no hover state | Hover feedback on every control except the already-selected graph view |
| Moving to white: bright gold text measured 1.5:1 | Gold became fills, bars and underlines; the few gold words use a 6:1 ink |
| Moving to white: Radix step-11 inks fell below 4.5:1 on their own tints | Custom red, blue, green and gold inks, each at least 5.5:1 on its tint |
| The see-through header looked gray over the white page | The header is solid black and joins the event band without a seam |
| The see-through demo bar dropped its gray labels to 4.19:1 over white | The demo bar is solid black (5.9:1) |
| Dialog text faded in, so contrast checks caught it part-transparent | Dialogs enter with movement only; the backdrop still fades |
| The wider gold brand block pushed the person switcher 6px past a 390px screen | The switcher keeps its size and the organization name truncates instead |

## Verification scope

Playwright and axe check WCAG 2 A/AA and 2.1 AA on these screens:

- the assistant, details, knowledge and history views
- every dialog
- 390px, 768px and 1024px widths

The suite also covers keyboard focus trapping and restoration, graph dragging, the five-step demo offline, and backend-outage recovery.

A separate UI audit script, `frontend/scripts/ui-audit.mjs`, checks every visible control on every tab for the items below. Run it only against a disposable stack, because it resets the demo data:

- a hit target of at least 24px, at 1440px and 390px
- a hover change
- a visible keyboard focus ring that isn't hidden under the header or demo bar

It also checks for sideways overflow, that Geist and tabular numerals load, and that reduced-motion is honored.

Automated checks are not a complete accessibility certification or a replacement for testing with assistive-technology users.

The graph keeps the React Flow attribution. No private event data is written to localStorage or a service worker; the selected event ID is the only persisted browser preference.
