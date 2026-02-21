# Pages and Routes

| Route | Page | Purpose |
|-------|------|---------|
| `/` | Home | Search, trending, top rated, new releases |
| `/search?q=` | Search Results | Matching titles and people |
| `/browse?type=&genre=&yearFrom=&yearTo=&minRating=&runtime=&sort=&page=` | Browse | Filtered list of titles |
| `/title/:tconst` | Title Detail | Movie, series, or episode page |
| `/title/:tconst/episodes/:season?` | Episodes | Season and episode list for a series |
| `/name/:nconst` | Person Detail | Bio basics and filmography |
| `/charts/top-rated` | Top Rated | Ranked list of the highest rated titles with enough votes |
| `/genres` | Genres | All genres with counts |
| `/genres/:genre` | Genre Page | Browse filtered to one genre |
| `/watchlist` | Watchlist | Titles the user saved (login required) |
| `/login` | Login | Sign in |
| `/register` | Register | Create an account |
| `*` | Not Found | 404 page |

IDs follow IMDb format: titles use `tt` plus digits (for example `tt0111161`), people use `nm` plus digits.

## Page Details

### Home (`/`)
- Large search bar with autocomplete for titles and people
- Rows (horizontal scroll): **Trending**, **Top Rated Movies**, **Top Rated Series**, **New Releases**
- Genre chips that link to genre pages

### Search Results (`/search`)
- Tabs: **Titles** and **People**, with counts
- Each title row: poster placeholder, title, year, type, runtime, rating, top three genres
- Each person row: name, known-for titles, birth year
- Filters work the same as Browse

### Browse (`/browse`)
- Left filter panel: type (Movie, TV Series, TV Episode, Short, Video), genre (multi-select), year range, minimum rating, runtime range, adult content toggle (off by default)
- Sort: Relevance, Rating, Votes, Year (newest and oldest), Title A to Z
- Results in a grid or list (toggle)
- Pagination with page number in the URL

### Title Detail (`/title/:tconst`)
- Header: poster placeholder, title, original title, year range (for series), type, runtime, genres, rating and votes
- **Watchlist** button (login required)
- Plot section only when the backend provides a plot text (the dataset may not)
- Top cast (first 10) with characters, **Full cast and crew** link
- Credits by role: directors, writers, producers, cinematographers, composers
- For series: link to **Episodes**, plus the number of seasons and episodes
- For episodes: link back to the parent series, with season and episode number
- Similar titles from shared genres

### Episodes (`/title/:tconst/episodes/:season`)
- Season selector (dropdown or tabs)
- Episode list: number, title, air year, rating, votes, runtime
- Episode rows link to their own Title Detail page

### Person Detail (`/name/:nconst`)
- Header: name, birth year, death year (if known), primary professions
- Filmography grouped by role: Actor, Actress, Director, Writer, Producer, and so on
- Each entry: title, year, character (for actors), rating
- Filter by role and sort by year or rating

### Top Rated (`/charts/top-rated`)
- Ranked list with rank number, title, year, rating, votes
- Filter by type (movies or series) and minimum votes

### Genres (`/genres`, `/genres/:genre`)
- Genre grid with counts; genre page reuses the Browse layout with the genre preset

### Watchlist (`/watchlist`)
- List of saved titles with remove button and sort options (date added, rating, year)

## Shared Layout
- **Header:** logo, search bar, Browse link, Genres link, Top Rated link, user menu
- **Footer:** links to about, help, and data attribution (IMDb non-commercial data)
