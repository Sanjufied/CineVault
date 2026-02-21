# API and State

## Base URL
- Backend: `http://localhost:8080/api`
- Set `VITE_API_BASE_URL` in an env file and read it with `import.meta.env`.
- Allow CORS from `http://localhost:5173` on the backend.

## Endpoints the frontend expects
These are planned names. Confirm them with the backend controllers when they are written.

### Titles
| Method | Path | Used by |
|--------|------|---------|
| GET | `/titles?type=&genre=&yearFrom=&yearTo=&minRating=&minVotes=&runtimeMin=&runtimeMax=&includeAdult=&sort=&page=&size=` | Browse, genre pages |
| GET | `/titles/{tconst}` | Title detail |
| GET | `/titles/{tconst}/credits` | Cast and crew |
| GET | `/titles/{tconst}/episodes?season=` | Episodes page |
| GET | `/titles/{tconst}/similar` | Similar titles |
| GET | `/titles/trending` | Home trending row |
| GET | `/charts/top-rated?type=&minVotes=&page=` | Top Rated |

### People
| Method | Path | Used by |
|--------|------|---------|
| GET | `/people/{nconst}` | Person header |
| GET | `/people/{nconst}/filmography?role=&sort=&page=` | Filmography |

### Search and browse
| Method | Path | Used by |
|--------|------|---------|
| GET | `/search?q=&type=titles or people&page=` | Search results |
| GET | `/suggest?q=` | Search autocomplete |
| GET | `/genres` | Genre list and filter options |

### Watchlist and auth
| Method | Path | Used by |
|--------|------|---------|
| GET | `/me/watchlist?sort=&page=` | Watchlist page |
| PUT | `/me/watchlist/{tconst}` | Add to watchlist |
| DELETE | `/me/watchlist/{tconst}` | Remove from watchlist |
| POST | `/auth/register` | Register |
| POST | `/auth/login` | Login |
| POST | `/auth/logout` | User menu |
| GET | `/auth/me` | Startup check |

## Data shapes

Title list item:
```json
{
  "tconst": "tt0111161",
  "type": "movie",
  "title": "The Shawshank Redemption",
  "originalTitle": "The Shawshank Redemption",
  "startYear": 1994,
  "endYear": null,
  "runtimeMinutes": 142,
  "genres": ["Drama"],
  "rating": { "average": 9.3, "votes": 3100000 },
  "isAdult": false,
  "poster": null
}
```

Credits response is grouped by role on the server to keep the page simple:
```json
{
  "cast": [{ "nconst": "nm0000209", "name": "Tim Robbins", "characters": ["Andy Dufresne"] }],
  "directors": [],
  "writers": [],
  "producers": [],
  "cinematographers": [],
  "composers": []
}
```

## Pagination and performance rules
- All lists are server-paged. Default `size` is 24, maximum 100.
- Search suggestions are capped at 8 items and debounced.
- Credits are loaded on demand (after the title header renders), not blocked by the title request.
- Use stable query keys in the cache so going back does not refetch.

## State management
| State | Where it lives |
|-------|----------------|
| Current user | Auth context from `/auth/me` |
| Server data (titles, people, lists) | Query cache |
| Filters, sort, page, view mode | URL query string |
| Watchlist membership | Query cache, updated optimistically |
| Theme and view preference | `localStorage` |

## Error handling
- 404 on `/titles/{tconst}`: show "Title not found" with search suggestions.
- 401 on watchlist: redirect to `/login?next=...`.
- Empty filter results: show which filters are active and offer to clear them.
- Network error: keep the filter panel state so the user does not have to re-enter it.

## Security
- Adult titles are hidden by default. The toggle is only shown when the user is logged in and has confirmed their age in settings (optional for later).
