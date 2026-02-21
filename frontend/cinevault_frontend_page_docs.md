# CineVault — Frontend Page & UI Specification

- **Design System Reference:** `Runway` (`design-md/runway/DESIGN.md`)
- **Visual Direction:** Editorial film-festival aesthetic — obsidian dark hero banners for featured cinema, crisp paper-white reading bands for cast/credits and episode tables, high-contrast serif display headings paired with clean sans-serif metadata.
- **Tech Stack:** React 19 + TypeScript, React Router, TanStack Query, Tailwind CSS

---

## Route Map Overview

| Route | Page Name | Purpose |
| :--- | :--- | :--- |
| `/` | **Editorial Home & Top Charts** | Dark cinema hero banner, Top-Rated Movies & TV carousels, genre quick-filters |
| `/explore` | **Catalog Search & Filter** | Multi-facet search across 10.2M titles with year, rating, type, and genre controls |
| `/titles/:tconst` | **Title Detail & Credits** | Full metadata, IMDb score badge, top-billed cast grid, and season/episode browser |
| `/people/:nconst` | **Person & Filmography** | Actor/director biography, professions, and sortable filmography table |
| `/watchlist` | **My Watchlist** | Personal watch status tabs (`WANT_TO_WATCH`, `WATCHING`, `COMPLETED`) and 1–10 ratings |

---

## Page 1: Editorial Home & Top Charts (`/`)

### Data Sources
- `GET /api/v1/titles/top-rated?type=movie&minVotes=25000`
- `GET /api/v1/titles/top-rated?type=tvSeries&minVotes=25000`

### Layout & Component Hierarchy
- **Top Navigation Bar:** `CineVault` editorial serif logo, global search bar (navigates to `/explore?q=...`), and **Watchlist** link with saved counter badge.
- **Obsidian Hero Showcase:** Highlights the #1 top-rated title with release year, runtime, genre pills, IMDb rating (`8.8 / 10`), and quick **+ Watchlist** CTA.
- **Paper-White Chart Bands:**
  - *Critically Acclaimed Movies* horizontal/grid shelf (`TitlePosterCard`).
  - *Top Television Series* shelf (`TitlePosterCard`).
  - *Browse by Genre* pill strip (`Drama`, `Sci-Fi`, `Thriller`, `Action`, `Comedy`, `Documentary`) linking to `/explore?genre=...`.

---

## Page 2: Catalog Search & Filter (`/explore`)

### Data Source
- `GET /api/v1/titles/search`

### Layout & Component Hierarchy
- **Filter Control Bar:**
  - Keyword search input (`q`) with 300ms debounce.
  - Title Type segmented control (`All`, `Movie`, `TV Series`, `Mini-Series`, `Short`).
  - Genre dropdown (`Drama`, `Sci-Fi`, etc.).
  - Minimum Rating slider (`0.0` to `9.5`).
  - Release Year dual range inputs (`yearFrom`, `yearTo`).
- **Results Grid:**
  - Responsive 4-column grid of `TitlePosterCard` components showing `primaryTitle`, `startYear`, `runtimeMinutes`, genre tags, `averageRating` star badge, formatted `numVotes`, and quick watchlist toggle.
  - `PaginationFooter` capped at `size <= 50`.

---

## Page 3: Title Detail & Credits (`/titles/:tconst`)

### Data Sources
- `GET /api/v1/titles/{tconst}`
- `GET /api/v1/titles/{tconst}/seasons/{seasonNumber}` (when `titleType === 'tvSeries'`)
- `POST /api/v1/users/{userId}/watchlist`

### Layout & Component Hierarchy
- **Dark Title Header Band:**
  - Primary & Original Title, Release Year, Runtime (`148 min`), Genre chips.
  - **Rating Callout Box:** `averageRating` (`8.8`) + `numVotes` (`2.58M votes`).
  - **Watchlist Action Control:** Status dropdown (`Want to Watch`, `Watching`, `Completed`) triggering `POST` or `PATCH /api/v1/users/{userId}/watchlist`.
- **Series Episode Explorer (Conditional on `tvSeries`):**
  - Season selector tabs (`Season 1`, `Season 2`, ...).
  - `EpisodeTable`: Episode `#`, Episode Title, Runtime, and Episode IMDb Rating.
- **Top-Billed Cast & Crew Grid:**
  - Loops over `credits[]` sorted by `ordering`.
  - Each `CreditCard` displays `primaryName` (links to `/people/{nconst}`), role `category` (`actor`, `director`, `writer`), and `characters[]` badge.

---

## Page 4: Person & Filmography (`/people/:nconst`)

### Data Source
- `GET /api/v1/people/{nconst}`

### Layout & Component Hierarchy
- **Profile Header:** `primaryName`, lifespan (`1970 – Present` or `birthYear – deathYear`), and `primaryProfessions[]` pills.
- **Filmography Table:**
  - Client-side sort toggle (*By Rating* vs. *By Release Year*).
  - Rows link to `/titles/{tconst}` with title name, year, credited `category`, and `averageRating`.

---

## Page 5: My Watchlist (`/watchlist`)

### Data Sources
- `GET /api/v1/users/{userId}/watchlist`
- `PATCH /api/v1/users/{userId}/watchlist/{tconst}`
- `DELETE /api/v1/users/{userId}/watchlist/{tconst}`

### Layout & Component Hierarchy
- **Status Filter Tabs:** `All`, `Want to Watch`, `Watching`, `Completed`.
- **Watchlist Item Rows:**
  - Title link (`/titles/{tconst}`), IMDb score, inline status `<select>` (`PATCH`), interactive 1–10 `UserScoreSelector` (`PATCH`), and **Remove** icon button (`DELETE`).