# UI and UX Guidelines

## Visual direction
- Cinematic and dark by default: near-black background, high-contrast text, a single accent colour (gold) for ratings and primary actions.
- Light theme available, following the system setting.
- Posters (or placeholders) are the main visual element. Keep their aspect ratio fixed at 2:3.

## Layout
- Home: full-width rows with horizontal scrolling. Each row has a title and a "See all" link.
- Browse: filter panel on the left (about 260px) and results on the right. Mobile uses a bottom sheet for filters.
- Title page: poster on the left and details on the right on desktop. Stacked on mobile.
- Breakpoints: mobile below 768px, tablet 768 to 1024px, desktop above 1024px. Poster grid columns scale with width (2 on mobile, up to 6 on wide screens).

## Ratings and numbers
- Ratings show one decimal place (8.4) and the vote count in short form (1.2M votes).
- Titles with very few votes show a "Not enough votes yet" note instead of a rating.
- Runtime shown as `2h 22m`. Episodes show `45m`.

## Series
- Season tabs stay visible on the Episodes page.
- Episode rows show the episode number in a fixed-width column so lists line up.

## Loading, empty, and error states
- **Loading:** skeleton posters and text lines shaped like the real card.
- **Empty filters:** "No titles match these filters" with the active filters listed and a Clear all button.
- **Empty watchlist:** short message and link to Browse.
- **Missing poster:** placeholder (never a broken image or a blank box).
- **Error:** inline message with retry. Keep the page structure visible.

## Forms and filters
- Filters apply after a short pause (about 300 ms) or on an Apply button on mobile.
- Year and rating ranges use sliders with number inputs next to them, so users can type exact values.
- Filter state is always visible as chips above the results so it is clear what is applied.

## Accessibility
- Poster placeholders have alt text with the title and year.
- Star or rating values are announced with text ("8.4 out of 10").
- Horizontal rows can be scrolled with keyboard arrow keys and have visible focus.
- Sliders are real range inputs with labels.
- Colour contrast meets WCAG AA in both themes. Gold on dark must be checked.

## Performance
- Poster grids use lazy loading and placeholders until an image is ready.
- Route-level code splitting for the Episodes page and Top Rated charts.
- Avoid rendering more than one page of cards at a time (24 cards).

## Content rules
- Show attribution in the footer: "Data from IMDb Non-Commercial Datasets."
- Do not show an image or plot that the backend did not provide.
- Adult titles stay hidden unless the user opts in.
