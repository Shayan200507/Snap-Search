import { useEffect, useState } from 'react'
import { Link, Navigate, Route, Routes, useLocation, useNavigate, useParams } from 'react-router-dom'
import { Bookmark, ExternalLink, FolderOpen, FolderPlus, LoaderCircle, LockKeyhole, ScanSearch, Search, X } from 'lucide-react'
import styles from './App.module.css'

const api = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000') + '/Folder'
type Photo = { id: string; file_path: string }

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(api + path, options)
  if (!response.ok) throw new Error('Request failed')
  return response.json()
}

function ChooseFolder({ start = false }: { start?: boolean }) {
  const navigate = useNavigate()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(false)

  async function select() {
    setBusy(true)
    setError(false)
    try {
      const result = await request<{ folder_id?: string }>('/select', { method: 'POST' })
      if (result.folder_id) navigate('/search/' + result.folder_id)
    } catch {
      setError(true)
    } finally {
      setBusy(false)
    }
  }

  return <>
    <button className={start ? styles.primary : styles.button} onClick={select} disabled={busy}>
      {busy ? <LoaderCircle className={styles.spin} /> : start ? <FolderOpen /> : <FolderPlus />}
      {busy ? 'Opening folder…' : start ? 'Choose folder' : 'Add folder'}
    </button>
    {error && <div className={styles.error} role="alert">
      Couldn’t open the folder. Check the local server and try again.
      <button aria-label="Dismiss" onClick={() => setError(false)}><X /></button>
    </div>}
  </>
}

function Welcome() {
  return <section className={styles.welcome}>
    <div className={styles.art} aria-hidden="true">
      <div className={styles.folder} />
      <div className={styles.photo} />
      <div className={styles.front}><ScanSearch /></div>
    </div>
    <h1>Find your photos</h1>
    <p>Choose a folder, then describe the image you’re looking for.</p>
    <ChooseFolder start />
    <small><LockKeyhole size={14} /> Your photos stay on this device</small>
  </section>
}

function Gallery() {
  const { folderId } = useParams()
  const base = '/' + folderId + '/images'
  const [photos, setPhotos] = useState<Photo[]>([])
  const [query, setQuery] = useState('')
  const [results, setResults] = useState<string[]>([])
  const [status, setStatus] = useState('Loading photos…')
  const [savedOnly, setSavedOnly] = useState(false)
  const [saved, setSaved] = useState<string[]>(() => JSON.parse(localStorage.getItem('snapsearch.saved') || '[]'))
  const [preview, setPreview] = useState<Photo | null>(null)
  const term = query.trim()

  useEffect(() => {
    const controller = new AbortController()
    request<Photo[]>(base, { signal: controller.signal }).then(data => {
      setPhotos(data)
      setStatus('')
    }).catch(() => {
      if (!controller.signal.aborted) setStatus('Couldn’t load photos. Try opening the folder again.')
    })
    return () => controller.abort()
  }, [base])

  useEffect(() => {
    if (!term) return
    const controller = new AbortController()
    const timer = setTimeout(async () => {
      try {
        const paths = await request<string[]>('/search', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: term, folder_id: folderId }), signal: controller.signal,
        })
        setResults(paths)
        setStatus('')
      } catch {
        if (!controller.signal.aborted) setStatus('Search failed. Try again.')
      }
    }, 350)
    return () => {
      clearTimeout(timer)
      controller.abort()
    }
  }, [term, folderId])

  function changeQuery(value: string) {
    if (value.trim() !== term) setStatus(value.trim() ? 'Searching…' : '')
    setQuery(value)
  }

  function bookmark(id: string) {
    const next = saved.includes(id) ? saved.filter(item => item !== id) : [...saved, id]
    setSaved(next)
    localStorage.setItem('snapsearch.saved', JSON.stringify(next))
  }

  const byPath = new Map(photos.map(photo => [photo.file_path, photo]))
  const matches = term ? results.flatMap(path => byPath.get(path) ?? []) : photos
  const visible = savedOnly ? matches.filter(photo => saved.includes(photo.id)) : matches
  const url = (photo: Photo) => api + base + '/' + photo.id
  const name = (photo: Photo) => photo.file_path.split(/[\\/]/).pop()

  return <>
    <div className={styles.search}>
      <Search />
      <input aria-label="Search photos" placeholder="Describe an image to search" value={query}
        disabled={photos.length === 0} onChange={event => changeQuery(event.target.value)} />
      {query && <button aria-label="Clear search" onClick={() => changeQuery('')}><X /></button>}
    </div>
    <div className={styles.row}>
      <span aria-live="polite">{term ? 'Search results' : 'All photos'} · {status || visible.length}</span>
      <button aria-pressed={savedOnly} onClick={() => setSavedOnly(!savedOnly)}>
        <Bookmark size={16} fill={savedOnly ? 'currentColor' : 'none'} /> Saved
      </button>
    </div>
    {!status && !visible.length && <p className={styles.empty}>
      {savedOnly ? 'No saved photos here.' : term ? 'No matching photos.' : 'No images in this folder.'}
    </p>}
    {!status && <div className={styles.grid}>
      {visible.map(photo => <article key={photo.id} className={styles.tile}>
        <button className={styles.open} onClick={() => setPreview(photo)}>
          <img loading="lazy" src={url(photo)} alt={name(photo)} />
        </button>
        <div className={styles.actions}>
          <a href={url(photo)} target="_blank" rel="noreferrer" aria-label="Open original" title="Open original"><ExternalLink /></a>
          <button aria-label="Save photo" aria-pressed={saved.includes(photo.id)} onClick={() => bookmark(photo.id)}>
            <Bookmark fill={saved.includes(photo.id) ? 'currentColor' : 'none'} />
          </button>
        </div>
      </article>)}
    </div>}
    {preview && <dialog className={styles.preview} ref={el => { if (el && !el.open) el.showModal() }}
      onClose={() => setPreview(null)} onClick={() => setPreview(null)} aria-label="Photo preview">
      <button aria-label="Close preview"><X /></button>
      <img src={url(preview)} alt={name(preview)} />
    </dialog>}
  </>
}

export default function App() {
  const location = useLocation()
  return <main className={styles.app}>
    <header className={styles.header}>
      <Link to="/"><ScanSearch /> SnapSearch</Link>
      {location.pathname !== '/' && <ChooseFolder />}
    </header>
    <Routes>
      <Route path="/" element={<Welcome />} />
      <Route path="/search/:folderId" element={<Gallery key={location.key} />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </main>
}
