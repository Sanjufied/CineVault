# Components

Suggested folder: `src/components/` (shared) and `src/features/<area>/` (page-specific).

## Layout
| Component | Responsibility |
|-----------|----------------|
| `AppLayout` | Header, main content, footer |
| `AppHeader` | Logo, search, nav links, `UserMenu` |
| `PageContainer` | Consistent width and padding |

## Search and Browse
| Component | Responsibility |
|-----------|----------------|
| `SearchBar` | Header search with autocomplete for titles and people |
| `SearchTabs` | Titles and People tabs with counts |
| `FilterPanel` | Type, genre, year range, rating, runtime, adult toggle |
| `GenreMultiSelect` | Multi-select chips for genres |
| `RangeSlider` | Year, rating, and runtime ranges |
| `SortSelect` | Sort options, stored in URL |
| `ViewToggle` | Grid and list switch |
| `ResultList` | Renders title or person rows with paging |

## Titles
| Component | Responsibility |
|-----------|----------------|
| `TitleCard` | Poster placeholder, title, year, type, rating (grid view) |
| `TitleRow` | Same content in list view |
| `PosterPlaceholder` | Generated poster with initials and type label |
| `TitleHeader` | Title, year range, type, runtime, genres, rating |
| `RatingBadge` | Rating and vote count (for example `8.4 (1.2M votes)`) |
| `GenreChips` | Clickable genres linking to genre pages |
| `WatchlistButton` | Add or remove from watchlist, shows state |
| `PlotBlock` | Shows plot text when available, hidden otherwise |
| `TitleRow` slider | `HorizontalRow` for Trending and Top Rated rows |

## Cast and Credits
| Component | Responsibility |
|-----------|----------------|
| `CastList` | Top cast with character names |
| `CreditsByRole` | Groups crew by role (directors, writers, and so on) |
| `PersonChip` | Name link to person page with role |
| `FilmographyTable` | Sortable table for a person's titles |

## Series
| Component | Responsibility |
|-----------|----------------|
| `SeasonSelector` | Tabs or dropdown for seasons |
| `EpisodeList` | Episode rows for one season |
| `EpisodeRow` | Number, title, air year, rating, runtime |
| `ParentSeriesLink` | Shown on episode pages |

## Charts and Lists
| Component | Responsibility |
|-----------|----------------|
| `RankedList` | Numbered list for Top Rated |
| `Pagination` | Page numbers, reads and writes `?page=` |

## Feedback and Utilities
| Component | Responsibility |
|-----------|----------------|
| `Skeleton` | Loading placeholders for cards, rows, and headers |
| `EmptyState` | No results for these filters, empty watchlist |
| `ErrorBanner` | Inline error with retry |
| `Toast` | Watchlist added or removed |
| `formatRuntime` (helper) | Turns 125 into `2h 5m` |
| `formatVotes` (helper) | Turns 1234567 into `1.2M` |

## Rules
- `PosterPlaceholder` is used everywhere a poster would go. Never render a broken image.
- `RatingBadge` always shows the vote count, so a 9.0 with 12 votes is not mistaken for a strong signal.
