# CineVault Frontend Docs

CineVault is a Movie & TV Catalog (IMDb-style). Users browse and search titles, look up cast and crew, and open title and person pages. The data comes from the IMDb Non-Commercial Datasets (10.2M+ titles, 13M cast and crew records, 58.9M credits).

## Stack
- React + Vite (JavaScript, `src/`)
- Spring Boot REST API at `http://localhost:8080/api`
- Dev server: `http://localhost:5173`
- Package manager: pnpm

## Recommended additions (not installed yet)
- `react-router-dom` for routing
- TanStack Query for search and paged lists
- A poster image strategy (see note below)

## Important data note
The IMDb non-commercial dumps contain **no posters, images, or plot summaries**. The frontend must work without them:
- Use a styled placeholder poster (title initials and type label) when no image is available.
- Do not show empty image boxes.
- Any image source added later must be shown with attribution.

## Goals
1. Search across millions of titles in under a second on the page.
2. Title pages are the core. They must show rating, cast, and credits clearly.
3. Series (episodes and seasons) are a first-class view, not an afterthought.
4. Browse and filter by genre, year, rating, and runtime.

## Documents in this folder
| File | Contents |
|------|----------|
| [01-pages-and-routes.md](./01-pages-and-routes.md) | Every screen, its URL, and what it shows |
| [02-components.md](./02-components.md) | Reusable UI building blocks |
| [03-api-and-state.md](./03-api-and-state.md) | Backend endpoints, data shapes, state |
| [04-ui-and-ux.md](./04-ui-and-ux.md) | Layout, styling, states, accessibility rules |
