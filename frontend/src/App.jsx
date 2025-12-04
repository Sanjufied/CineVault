import { useEffect, useState } from 'react'
import { BrowserRouter, Link, NavLink, Route, Routes, useParams, useSearchParams } from 'react-router-dom'
import { GENRES, api, getUserId, setUserId } from './api'
import './App.css'

const TYPE_LABELS = {
  movie: 'Movie',
  tvSeries: 'TV series',
  tvMiniSeries: 'Mini-series',
  tvEpisode: 'Episode',
  tvMovie: 'TV movie',
  tvShort: 'TV short',
  tvSpecial: 'Special',
  short: 'Short',
  video: 'Video',
  videoGame: 'Video game',
}

function typeLabel(type) {
  return TYPE_LABELS[type] ?? type
}

function useUserId() {
  const [userId, setCurrent] = useState(getUserId)
  useEffect(() => {
    const sync = () => setCurrent(getUserId())
    window.addEventListener('cinevault-user', sync)
    window.addEventListener('storage', sync)
    return () => {
      window.removeEventListener('cinevault-user', sync)
      window.removeEventListener('storage', sync)
    }
  }, [])
  return userId
}

function useApi(path) {
  const [attempt, setAttempt] = useState(0)
  const request = path ? `${attempt}\n${path}` : ''
  const [state, setState] = useState({
    request,
    data: null,
    error: null,
    loading: Boolean(path),
  })
  const current = state.request === request
    ? state
    : { request, data: null, error: null, loading: Boolean(path) }
  if (state.request !== request) {
    setState(current)
  }
  useEffect(() => {
    if (!path) {
      return undefined
    }
    let cancelled = false
    const active = request
    api(path).then(
      (data) => {
        if (!cancelled) setState({ request: active, data, error: null, loading: false })
      },
      (error) => {
        if (!cancelled) setState({ request: active, data: null, error, loading: false })
      },
    )
    return () => {
      cancelled = true
    }
  }, [path, request])
  return { ...current, retry: () => setAttempt((value) => value + 1) }
}

function pageNumber(value) {
  const page = Number(value ?? '0')
  return Number.isInteger(page) && page > 0 ? page : 0
}

function integerParam(value) {
  return /^-?\d+$/.test(value) ? value : null
}

function decimalParam(value) {
  if (!/^(\d+(\.\d*)?|\.\d+)$/.test(value)) return null
  return Number.isFinite(Number(value)) ? value : null
}

function compactVotes(votes) {
  if (votes == null) return null
  if (votes >= 1000000) {
    return `${(votes / 1000000).toFixed(1).replace(/\.0$/, '')}M votes`
  }
  if (votes >= 1000) {
    return `${(votes / 1000).toFixed(1).replace(/\.0$/, '')}K votes`
  }
  return `${votes.toLocaleString()} votes`
}

function formatRuntime(minutes) {
  if (minutes == null) return null
  if (minutes < 60) return `${minutes}m`
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  return rest ? `${hours}h ${rest}m` : `${hours}h`
}

function scrollReel(event) {
  if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') return
  event.preventDefault()
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'
  event.currentTarget.scrollBy({ left: event.key === 'ArrowRight' ? 220 : -220, behavior: motion })
}

function Layout({ children }) {
  const [searchParams] = useSearchParams()
  const [menuOpen, setMenuOpen] = useState(false)
  const userId = useUserId()
  return (
    <div className="app">
      <header className="site-header">
        <Link to="/" className="logo">CineVault</Link>
        <form className="search" action="/search" role="search">
          <input
            key={searchParams.get('q') ?? ''}
            name="q"
            placeholder="Search titles"
            aria-label="Search titles"
            defaultValue={searchParams.get('q') ?? ''}
          />
          <button type="submit">Search</button>
        </form>
        <button
          type="button"
          className="menu-toggle"
          aria-expanded={menuOpen}
          aria-controls="site-nav"
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? 'Close' : 'Menu'}
        </button>
        <nav id="site-nav" className={menuOpen ? 'site-nav open' : 'site-nav'} onClick={() => setMenuOpen(false)}>
          <NavLink to="/browse">Browse</NavLink>
          <NavLink to="/genres">Genres</NavLink>
          <NavLink to="/charts/top-rated">Top Rated</NavLink>
          <NavLink to="/watchlist">Watchlist</NavLink>
          <NavLink to="/login"><span className="nav-id">{userId}</span></NavLink>
        </nav>
      </header>
      <main className="content">{children}</main>
      <footer className="site-footer">
        <div>
          <p className="eyebrow">CineVault</p>
          <p>Data from IMDb Non-Commercial Datasets.</p>
        </div>
        <nav aria-label="Footer">
          <Link to="/browse">Browse</Link>
          <Link to="/genres">Genres</Link>
          <Link to="/charts/top-rated">Top rated</Link>
        </nav>
      </footer>
    </div>
  )
}

function Page({ kicker, title, children }) {
  return (
    <section className="page">
      {kicker && <p className="eyebrow">{kicker}</p>}
      {title && <h1>{title}</h1>}
      {children}
    </section>
  )
}

function Status({ loading, error, empty, onRetry, skeleton = 'grid' }) {
  if (loading) {
    return (
      <>
        <p className="sr-only">Loading</p>
        {skeleton === 'reel' ? <SkeletonReel /> : skeleton === 'detail' ? <SkeletonDetail /> : <SkeletonGrid />}
      </>
    )
  }
  if (error) {
    return (
      <div className="alert" role="alert">
        <p>{error.message}</p>
        {onRetry && <button type="button" onClick={onRetry}>Retry</button>}
      </div>
    )
  }
  if (empty) return <p className="muted">{empty}</p>
  return null
}

function SkeletonGrid() {
  return (
    <div className="cards" aria-hidden="true">
      {Array.from({ length: 6 }, (_, index) => (
        <div className="card skeleton" key={index}>
          <div className="poster" />
          <div className="bone" />
          <div className="bone short" />
        </div>
      ))}
    </div>
  )
}

function SkeletonDetail() {
  return (
    <div className="title-layout skeleton" aria-hidden="true">
      <div className="poster" />
      <div className="card-copy">
        <div className="bone" />
        <div className="bone short" />
      </div>
    </div>
  )
}

function SkeletonReel() {
  return (
    <div className="reel" aria-hidden="true">
      {Array.from({ length: 6 }, (_, index) => (
        <div className="card skeleton" key={index}>
          <div className="poster" />
          <div className="bone" />
        </div>
      ))}
    </div>
  )
}

function Pager({ page, totalPages, onPage }) {
  return (
    <div className="pager">
      <button type="button" disabled={page <= 0} onClick={() => onPage(page - 1)}>Previous</button>
      <span>Page {page + 1} of {Math.max(totalPages, 1)}</span>
      <button type="button" disabled={page + 1 >= totalPages} onClick={() => onPage(page + 1)}>Next</button>
    </div>
  )
}

function RatingLine({ rating, votes }) {
  if (rating == null) return <span className="meta">Not rated</span>
  const shown = Number(rating).toFixed(1)
  const compact = compactVotes(votes)
  return (
    <span className="meta">
      <span aria-hidden="true">{shown}{compact ? ` · ${compact}` : ''}</span>
      <span className="sr-only">
        {shown} out of 10{votes != null ? `, ${votes.toLocaleString()} votes` : ''}
      </span>
    </span>
  )
}

function TitleCard({ title }) {
  const runtime = formatRuntime(title.runtimeMinutes)
  const facts = [title.startYear ?? '—', typeLabel(title.titleType), runtime].filter(Boolean)
  return (
    <Link to={`/title/${title.tconst}`} className="card">
      <span className="poster">
        {title.rank != null && <span className="poster-rank">{String(title.rank).padStart(2, '0')}</span>}
        <strong>{title.primaryTitle}</strong>
      </span>
      <span className="meta">{facts.join(' · ')}</span>
      <RatingLine rating={title.averageRating ?? title.rating?.averageRating} votes={title.numVotes ?? title.rating?.numVotes} />
    </Link>
  )
}

function TitleCards({ titles }) {
  if (!titles?.length) return <p className="muted">No titles found.</p>
  return (
    <div className="cards">
      {titles.map((title) => <TitleCard key={title.tconst} title={title} />)}
    </div>
  )
}

function Reel({ title, href, state }) {
  const titles = Array.isArray(state.data) ? state.data : state.data?.content
  return (
    <section className="reel-block">
      <div className="section-head">
        <h2>{title}</h2>
        <Link to={href}>See all</Link>
      </div>
      <Status loading={state.loading} error={state.error} onRetry={state.retry} skeleton="reel" />
      {titles?.length > 0 && (
        <div className="reel" tabIndex={0} aria-label={title} onKeyDown={scrollReel}>
          {titles.map((item) => <TitleCard key={item.tconst} title={item} />)}
        </div>
      )}
      {titles && titles.length === 0 && <p className="muted">No titles found.</p>}
    </section>
  )
}

function Home() {
  const movies = useApi('/titles/top-rated?type=movie&minVotes=25000')
  const series = useApi('/titles/top-rated?type=tvSeries&minVotes=25000')
  const recent = useApi('/titles/search?yearFrom=2010&size=8')
  return (
    <>
      <section className="hero">
        <p className="eyebrow">Catalog</p>
        <h1>Find your next watch</h1>
        <p className="lede">Movies and series, ranked and kept. Search the catalog, then save a private list.</p>
        <form className="hero-search" action="/search" role="search">
          <input name="q" placeholder="Search titles" aria-label="Search titles" />
          <button type="submit">Search</button>
        </form>
      </section>
      <section className="section">
        <p className="eyebrow">Genres</p>
        <div className="chips">
          {GENRES.slice(0, 8).map((genre) => (
            <Link key={genre} to={`/genres/${encodeURIComponent(genre)}`} className="chip">{genre}</Link>
          ))}
        </div>
        <Reel title="Top rated movies" href="/charts/top-rated?type=movie&minVotes=25000" state={movies} />
        <Reel title="Top rated series" href="/charts/top-rated?type=tvSeries&minVotes=25000" state={series} />
        <Reel title="Highest rated since 2010" href="/browse?yearFrom=2010" state={recent} />
      </section>
    </>
  )
}

function Search() {
  const [searchParams, setSearchParams] = useSearchParams()
  const q = searchParams.get('q') ?? ''
  const page = pageNumber(searchParams.get('page'))
  const path = q.trim()
    ? `/titles/search?q=${encodeURIComponent(q.trim())}&size=20&page=${page}`
    : ''
  const result = useApi(path)

  function goToPage(next) {
    const updated = new URLSearchParams(searchParams)
    if (next > 0) updated.set('page', String(next))
    else updated.delete('page')
    setSearchParams(updated)
  }

  return (
    <Page kicker="Search" title={q.trim() ? q.trim() : 'Search titles'}>
      <p className="muted">{q.trim() ? 'Matches from the catalog.' : 'Enter a title.'}</p>
      {path && <Status loading={result.loading} error={result.error} onRetry={result.retry} />}
      {result.data && (
        <>
          <p className="meta">{result.data.totalElements} titles</p>
          <TitleCards titles={result.data.content} />
          <Pager page={result.data.number} totalPages={result.data.totalPages} onPage={goToPage} />
        </>
      )}
    </Page>
  )
}

function Browse() {
  const [params, setParams] = useSearchParams()
  const [filtersOpen, setFiltersOpen] = useState(false)
  const type = params.get('type') ?? ''
  const genre = params.get('genre') ?? ''
  const yearFrom = params.get('yearFrom') ?? ''
  const yearTo = params.get('yearTo') ?? ''
  const minRating = params.get('minRating') ?? ''
  const page = pageNumber(params.get('page'))
  const yearFromParam = integerParam(yearFrom)
  const yearToParam = integerParam(yearTo)
  const minRatingParam = decimalParam(minRating)
  const query = new URLSearchParams()
  if (type) query.set('type', type)
  if (genre) query.set('genre', genre)
  if (yearFromParam) query.set('yearFrom', yearFromParam)
  if (yearToParam) query.set('yearTo', yearToParam)
  if (minRatingParam) query.set('minRating', minRatingParam)
  query.set('page', String(page))
  query.set('size', '20')
  const result = useApi(`/titles/search?${query}`)
  const applied = [
    type && `Type ${TYPE_LABELS[type] ?? type}`,
    genre && `Genre ${genre}`,
    (yearFromParam || yearToParam) && `Years ${yearFromParam || '…'}–${yearToParam || '…'}`,
    minRatingParam && `Rating ${minRatingParam}+`,
  ].filter(Boolean)

  function update(next) {
    const merged = { type, genre, yearFrom, yearTo, minRating, page: '0', ...next }
    const cleaned = new URLSearchParams()
    Object.entries(merged).forEach(([key, value]) => {
      if (value !== '' && value != null && !(key === 'page' && value === '0')) cleaned.set(key, value)
    })
    setParams(cleaned)
  }

  return (
    <Page kicker="Catalog" title="Browse">
      <div className="layout-split">
        <aside className={filtersOpen ? 'filters open' : 'filters'}>
          <button type="button" className="filters-toggle" onClick={() => setFiltersOpen((open) => !open)}>
            {filtersOpen ? 'Hide filters' : 'Filters'}
          </button>
          <div className="filters-body">
            <label>Type
              <select value={type} onChange={(event) => update({ type: event.target.value })}>
                <option value="">Any</option>
                <option value="movie">Movie</option>
                <option value="tvSeries">TV series</option>
                <option value="tvMiniSeries">Mini-series</option>
                <option value="short">Short</option>
              </select>
            </label>
            <label>Genre
              <select value={genre} onChange={(event) => update({ genre: event.target.value })}>
                <option value="">Any</option>
                {GENRES.map((item) => <option key={item} value={item}>{item}</option>)}
              </select>
            </label>
            <label>Year from
              <input value={yearFrom} inputMode="numeric" onChange={(event) => update({ yearFrom: event.target.value })} />
            </label>
            <label>Year to
              <input value={yearTo} inputMode="numeric" onChange={(event) => update({ yearTo: event.target.value })} />
            </label>
            <label>Minimum rating
              <input value={minRating} inputMode="decimal" onChange={(event) => update({ minRating: event.target.value })} />
            </label>
          </div>
        </aside>
        <div className="results">
          {applied.length > 0 && (
            <div className="chips">
              {applied.map((item) => <span key={item} className="chip">{item}</span>)}
              <button type="button" className="chip" onClick={() => setParams({})}>Clear all</button>
            </div>
          )}
          <Status loading={result.loading} error={result.error} onRetry={result.retry} />
          {result.data && result.data.content.length === 0 && (
            <div className="alert">
              <p>No titles match these filters.</p>
              {applied.length > 0 && <button type="button" onClick={() => setParams({})}>Clear all</button>}
            </div>
          )}
          {result.data && result.data.content.length > 0 && (
            <>
              <p className="meta">{result.data.totalElements} titles</p>
              <TitleCards titles={result.data.content} />
              <Pager
                page={result.data.number}
                totalPages={result.data.totalPages}
                onPage={(next) => update({ page: String(next) })}
              />
            </>
          )}
        </div>
      </div>
    </Page>
  )
}

function TitleDetail() {
  const { tconst } = useParams()
  const userId = useUserId()
  const result = useApi(`/titles/${tconst}`)
  const [notice, setNotice] = useState('')
  const [pending, setPending] = useState(false)
  const title = result.data

  async function save(status) {
    setPending(true)
    setNotice('')
    try {
      await api(`/users/${encodeURIComponent(userId)}/watchlist`, {
        method: 'POST',
        body: JSON.stringify({ tconst, status }),
      })
      setNotice(`Saved as ${status.replaceAll('_', ' ').toLowerCase()} for ${userId}.`)
    } catch (error) {
      setNotice(error.message)
    } finally {
      setPending(false)
    }
  }

  const runtime = formatRuntime(title?.runtimeMinutes)
  return (
    <Page kicker="Title">
      <Status loading={result.loading} error={result.error} onRetry={result.retry} skeleton="detail" />
      {title && (
        <>
          <div className="title-layout">
            <span className="poster" aria-hidden="true">
              <span className="poster-rank">{typeLabel(title.titleType)}</span>
              <strong>{title.primaryTitle}</strong>
            </span>
            <div className="title-copy">
              <h1>{title.primaryTitle}</h1>
              {title.originalTitle !== title.primaryTitle && <p className="meta">{title.originalTitle}</p>}
              <p className="meta">
                {title.startYear ?? '—'}{title.endYear ? `–${title.endYear}` : ''}
                {runtime ? ` · ${runtime}` : ''}
                {title.isAdult ? ' · Adult' : ''}
              </p>
              <RatingLine rating={title.rating?.averageRating} votes={title.rating?.numVotes} />
              <div className="chips">
                {(title.genres ?? []).map((genre) => (
                  <Link key={genre} className="chip" to={`/genres/${encodeURIComponent(genre)}`}>{genre}</Link>
                ))}
              </div>
              <div className="actions">
                <button type="button" disabled={pending} onClick={() => save('WANT_TO_WATCH')}>Want to watch</button>
                <button type="button" disabled={pending} onClick={() => save('WATCHING')}>Watching</button>
                <button type="button" disabled={pending} onClick={() => save('COMPLETED')}>Completed</button>
              </div>
              {notice && <p className="meta">{notice}</p>}
              {(title.titleType === 'tvSeries' || title.titleType === 'tvMiniSeries') && (
                <Link className="text-link" to={`/title/${tconst}/episodes/1`}>Episodes</Link>
              )}
            </div>
          </div>
          <h2>Cast and crew</h2>
          {title.credits.length === 0 && <p className="muted">No principal credits.</p>}
          <div className="list">
            {title.credits.map((credit) => (
              <div key={`${credit.nconst}-${credit.ordering}`} className="row-item">
                <Link to={`/name/${credit.nconst}`}>{credit.primaryName ?? credit.nconst}</Link>
                <span className="meta">
                  {credit.category}{credit.characters.length ? ` · ${credit.characters.join(', ')}` : ''}
                </span>
              </div>
            ))}
          </div>
        </>
      )}
    </Page>
  )
}

function Episodes() {
  const { tconst, season } = useParams()
  const selected = season || '1'
  const series = useApi(`/titles/${tconst}`)
  const episodes = useApi(`/titles/${tconst}/seasons/${selected}`)
  return (
    <Page kicker="Episodes" title={series.data?.primaryTitle ?? tconst}>
      <div className="chips">
        {[1, 2, 3, 4, 5].map((number) => (
          <Link key={number} to={`/title/${tconst}/episodes/${number}`} className={String(number) === selected ? 'chip active' : 'chip'}>
            Season {number}
          </Link>
        ))}
      </div>
      <Status loading={episodes.loading} error={episodes.error} onRetry={episodes.retry} skeleton="detail" />
      {episodes.data && episodes.data.length === 0 && <p className="muted">No episodes in this season.</p>}
      <div className="list">
        {(episodes.data ?? []).map((episode) => (
          <Link key={episode.tconst} to={`/title/${episode.tconst}`} className="row-item">
            <span>
              <span className="episode-no">{episode.episodeNumber ?? '—'}</span>
              {episode.primaryTitle}
            </span>
            <span className="meta">
              {[episode.startYear ?? '—', episode.averageRating != null ? Number(episode.averageRating).toFixed(1) : 'NR', formatRuntime(episode.runtimeMinutes) ?? '—'].join(' · ')}
            </span>
          </Link>
        ))}
      </div>
    </Page>
  )
}

function PersonDetail() {
  const { nconst } = useParams()
  const [params, setParams] = useSearchParams()
  const sort = params.get('sort') === 'year' ? 'year' : 'rating'
  const result = useApi(`/people/${nconst}?sort=${sort}`)
  const person = result.data
  return (
    <Page kicker="Person" title={person?.primaryName ?? nconst}>
      <Status loading={result.loading} error={result.error} onRetry={result.retry} />
      {person && (
        <>
          <p className="meta">
            {person.birthYear ?? 'Unknown'}{person.deathYear ? ` – ${person.deathYear}` : ''}
            {' · '}{(person.primaryProfessions ?? []).join(', ') || 'No professions listed'}
          </p>
          <div className="chips">
            <button type="button" className={sort === 'rating' ? 'chip active' : 'chip'} onClick={() => setParams({ sort: 'rating' })}>Rating</button>
            <button type="button" className={sort === 'year' ? 'chip active' : 'chip'} onClick={() => setParams({ sort: 'year' })}>Year</button>
          </div>
          <h2>Filmography</h2>
          <div className="list">
            {person.filmography.map((credit, index) => (
              <Link key={`${credit.tconst}-${credit.category}-${index}`} to={`/title/${credit.tconst}`} className="row-item">
                <span>{credit.primaryTitle} ({credit.startYear ?? '—'})</span>
                <span className="meta">
                  {credit.category}{(credit.characters ?? []).length ? ` · ${credit.characters.join(', ')}` : ''}
                  {' · '}{credit.averageRating != null ? Number(credit.averageRating).toFixed(1) : 'NR'}
                </span>
              </Link>
            ))}
          </div>
        </>
      )}
    </Page>
  )
}

function TopRated() {
  const [params, setParams] = useSearchParams()
  const type = params.get('type') === 'tvSeries' ? 'tvSeries' : 'movie'
  const rawMinVotes = params.get('minVotes')
  const minVotes = rawMinVotes != null && /^\d+$/.test(rawMinVotes) ? rawMinVotes : '25000'
  const result = useApi(`/titles/top-rated?type=${type}&minVotes=${encodeURIComponent(minVotes)}`)
  return (
    <Page kicker="Charts" title="Top rated">
      <div className="chips">
        <button type="button" className={type === 'movie' ? 'chip active' : 'chip'} onClick={() => setParams({ type: 'movie', minVotes })}>Movies</button>
        <button type="button" className={type === 'tvSeries' ? 'chip active' : 'chip'} onClick={() => setParams({ type: 'tvSeries', minVotes })}>Series</button>
      </div>
      <label className="inline">Minimum votes
        <input
          value={minVotes}
          inputMode="numeric"
          onChange={(event) => {
            const next = event.target.value.trim()
            if (next === '') {
              setParams({ type })
              return
            }
            if (/^\d+$/.test(next)) setParams({ type, minVotes: next })
          }}
        />
      </label>
      <Status loading={result.loading} error={result.error} onRetry={result.retry} />
      {result.data && <TitleCards titles={result.data} />}
    </Page>
  )
}

function Genres() {
  return (
    <Page kicker="Catalog" title="Genres">
      <div className="genre-grid">
        {GENRES.map((genre) => (
          <Link key={genre} to={`/genres/${encodeURIComponent(genre)}`} className="genre-card">{genre}</Link>
        ))}
      </div>
    </Page>
  )
}

function GenrePage() {
  const { genre } = useParams()
  const [params, setParams] = useSearchParams()
  const page = pageNumber(params.get('page'))
  const result = useApi(genre ? `/titles/search?genre=${encodeURIComponent(genre)}&size=20&page=${page}` : '')

  function goToPage(next) {
    setParams(next > 0 ? { page: String(next) } : {})
  }

  return (
    <Page kicker="Genre" title={genre}>
      <Status loading={result.loading} error={result.error} onRetry={result.retry} />
      {result.data && (
        <>
          <TitleCards titles={result.data.content} />
          <Pager page={result.data.number} totalPages={result.data.totalPages} onPage={goToPage} />
        </>
      )}
    </Page>
  )
}

function Watchlist() {
  const userId = useUserId()
  const [version, setVersion] = useState(0)
  const [status, setStatus] = useState('')
  const [notice, setNotice] = useState('')
  const params = new URLSearchParams()
  if (status) params.set('status', status)
  params.set('reload', String(version))
  const result = useApi(`/users/${encodeURIComponent(userId)}/watchlist?${params}`)

  async function remove(tconst) {
    setNotice('')
    try {
      await api(`/users/${encodeURIComponent(userId)}/watchlist/${tconst}`, { method: 'DELETE' })
    } catch (error) {
      if (error.status !== 404) setNotice(error.message)
    }
    setVersion((value) => value + 1)
  }

  return (
    <Page kicker="Library" title="Watchlist">
      <p className="meta">Saved for {userId}. Change the id on the login page.</p>
      <div className="chips">
        {['', 'WANT_TO_WATCH', 'WATCHING', 'COMPLETED'].map((value) => (
          <button key={value || 'all'} type="button" className={status === value ? 'chip active' : 'chip'} onClick={() => setStatus(value)}>
            {value ? value.replaceAll('_', ' ') : 'All'}
          </button>
        ))}
      </div>
      <Status loading={result.loading} error={result.error} onRetry={result.retry} />
      {notice && (
        <div className="alert" role="alert"><p>{notice}</p></div>
      )}
      {result.data && result.data.length === 0 && (
        <div className="alert">
          <p>Nothing saved yet.</p>
          <Link to="/browse" className="button">Browse the catalog</Link>
        </div>
      )}
      <div className="list">
        {(result.data ?? []).map((item) => (
          <div key={item.id} className="row-item">
            <Link to={`/title/${item.tconst}`}>
              <strong>{item.primaryTitle}</strong>
              <span className="meta"> {item.status.replaceAll('_', ' ').toLowerCase()}{item.userRating ? ` · your score ${item.userRating}` : ''}</span>
            </Link>
            <button type="button" onClick={() => remove(item.tconst)}>Remove</button>
          </div>
        ))}
      </div>
    </Page>
  )
}

function IdentityForm({ title, action }) {
  const [value, setValue] = useState(getUserId)
  const [done, setDone] = useState('')

  function submit(event) {
    event.preventDefault()
    const next = value.trim() || 'demo-user'
    if (next.length > 64) {
      setDone('User id must be at most 64 characters.')
      return
    }
    setUserId(next)
    setDone(`${action} as ${next}. Your watchlist uses this id.`)
  }

  return (
    <Page kicker="Account" title={title}>
      <p className="muted">CineVault stores a watchlist per user id. There is no password on this demo.</p>
      <form className="form" onSubmit={submit}>
        <input value={value} onChange={(event) => setValue(event.target.value)} placeholder="User id" aria-label="User id" />
        <button type="submit">{action}</button>
      </form>
      {done && <p className="meta">{done} <Link className="text-link" to="/watchlist">Open watchlist</Link></p>}
    </Page>
  )
}

function NotFound() {
  return (
    <Page kicker="404" title="Page not found">
      <Link to="/" className="button button-solid">Back to home</Link>
    </Page>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/search" element={<Search />} />
          <Route path="/browse" element={<Browse />} />
          <Route path="/title/:tconst" element={<TitleDetail />} />
          <Route path="/title/:tconst/episodes/:season?" element={<Episodes />} />
          <Route path="/name/:nconst" element={<PersonDetail />} />
          <Route path="/charts/top-rated" element={<TopRated />} />
          <Route path="/genres" element={<Genres />} />
          <Route path="/genres/:genre" element={<GenrePage />} />
          <Route path="/watchlist" element={<Watchlist />} />
          <Route path="/login" element={<IdentityForm title="Log in" action="Continue" />} />
          <Route path="/register" element={<IdentityForm title="Create account" action="Create id" />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
