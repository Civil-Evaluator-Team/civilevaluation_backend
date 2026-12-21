import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent, type MutableRefObject } from 'react'
import { CircleMarker, MapContainer, Marker, Polygon, Polyline, TileLayer, useMap } from 'react-leaflet'
import L from 'leaflet'
import type { LatLng, LeafletMouseEvent, Map as LeafletMap } from 'leaflet'
import 'leaflet/dist/leaflet.css'
import '@geoman-io/leaflet-geoman-free'
import '@geoman-io/leaflet-geoman-free/dist/leaflet-geoman.css'
import {
  MAX_BOUNDARY_POINTS,
  distanceMetres,
  formatArea,
  polygonAreaSqm,
  polygonPerimeterMetres,
  simplifyBoundary,
  validateBoundary,
  type GeoPoint,
  type SiteAreaUnit,
} from '../lib/siteGeometry'

const AREA_UNITS: { value: SiteAreaUnit; label: string }[] = [
  { value: 'sqm', label: 'm²' }, { value: 'sqft', label: 'ft²' },
  { value: 'ropani', label: 'ropani' }, { value: 'aana', label: 'aana' },
  { value: 'paisa', label: 'paisa' }, { value: 'daam', label: 'daam' },
  { value: 'bigha', label: 'bigha' }, { value: 'kattha', label: 'kattha' }, { value: 'dhur', label: 'dhur' },
]
type SurveyPoint = GeoPoint & { id: string; label: string }
type DrawingMode = 'click' | 'freehand'
const pointIcon = (number: number, selected: boolean) => L.divIcon({ className: `site-map-point-icon${selected ? ' is-selected' : ''}`, html: `<span>${number}</span>`, iconSize: [28, 28], iconAnchor: [14, 14] })
const DEFAULT_TILE_URL = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'
const TILE_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a>'

function MapDrawingController({ mode, onCreate, mapRef }: { mode: DrawingMode; onCreate: (points: GeoPoint[]) => void; mapRef: MutableRefObject<LeafletMap | null> }) {
  const map = useMap()
  useEffect(() => {
    mapRef.current = map
    const handleCreate = (event: L.PM.CreateEventHandler extends (value: infer T) => void ? T : never) => {
      if (!(event.layer instanceof L.Polygon)) { event.layer.remove(); return }
      const ring = event.layer.getLatLngs()[0] as LatLng[]
      const coordinates = ring.map((point) => ({ lat: point.lat, lng: point.lng }))
      event.layer.remove()
      onCreate(coordinates)
    }
    map.on('pm:create', handleCreate)
    const useTapPlacement = navigator.maxTouchPoints > 0 || window.matchMedia('(pointer: coarse)').matches
    const handleTap = (event: LeafletMouseEvent) => onCreate([{ lat: event.latlng.lat, lng: event.latlng.lng }])
    if (mode === 'click' && useTapPlacement) {
      map.pm.disableDraw()
      map.on('click', handleTap)
    } else if (mode === 'click') {
      map.pm.enableDraw('Polygon', {
        snappable: true,
        snapDistance: 18,
        allowSelfIntersection: false,
        finishOn: 'dblclick',
        finishOnEnter: true,
        tooltips: true,
        templineStyle: { color: '#0d5d89', weight: 2 },
        hintlineStyle: { color: '#0d5d89', weight: 2, dashArray: '5 5' },
        pathOptions: { color: '#0d5d89', weight: 3, fillColor: '#1e78a8', fillOpacity: 0.16 },
      })
    } else {
      map.pm.disableDraw()
    }
    return () => {
      map.off('pm:create', handleCreate)
      map.off('click', handleTap)
      map.pm.disableDraw()
      mapRef.current = null
    }
  }, [map, mapRef, mode, onCreate])
  return null
}

function FreehandCapture({ active, onComplete, onCancel }: { active: boolean; onComplete: (points: GeoPoint[]) => void; onCancel: () => void }) {
  const map = useMap()
  const [draft, setDraft] = useState<GeoPoint[]>([])
  useEffect(() => {
    if (!active) { setDraft([]); return }
    const container = map.getContainer()
    let pointerId: number | null = null
    let captured: GeoPoint[] = []
    let wasDraggingEnabled = map.dragging.enabled()
    let wasDoubleClickEnabled = map.doubleClickZoom.enabled()
    const toPoint = (event: PointerEvent): GeoPoint => {
      const latlng = map.mouseEventToLatLng(event)
      return { lat: latlng.lat, lng: latlng.lng }
    }
    const restoreMap = () => {
      if (wasDraggingEnabled) map.dragging.enable()
      if (wasDoubleClickEnabled) map.doubleClickZoom.enable()
    }
    const handleDown = (event: PointerEvent) => {
      if (pointerId !== null || (event.pointerType === 'mouse' && event.button !== 0)) return
      if (event.target instanceof Element && event.target.closest('.leaflet-control, .site-map-search-wrap')) return
      pointerId = event.pointerId
      wasDraggingEnabled = map.dragging.enabled()
      wasDoubleClickEnabled = map.doubleClickZoom.enabled()
      map.dragging.disable()
      map.doubleClickZoom.disable()
      captured = [toPoint(event)]
      setDraft(captured)
      event.preventDefault()
    }
    const handleMove = (event: PointerEvent) => {
      if (pointerId !== event.pointerId) return
      const point = toPoint(event)
      const previous = captured[captured.length - 1]
      if (captured.length < 4000 && (!previous || distanceMetres(point, previous) >= 0.5)) {
        captured = [...captured, point]
        setDraft(captured)
      }
      event.preventDefault()
    }
    const handleUp = (event: PointerEvent) => {
      if (pointerId !== event.pointerId) return
      pointerId = null
      restoreMap()
      if (captured.length >= 3) onComplete(captured)
      else onCancel()
      captured = []
      setDraft([])
      event.preventDefault()
    }
    const handleCancel = (event: PointerEvent) => {
      if (pointerId !== event.pointerId) return
      pointerId = null
      captured = []
      setDraft([])
      restoreMap()
      onCancel()
    }
    container.addEventListener('pointerdown', handleDown)
    window.addEventListener('pointermove', handleMove)
    window.addEventListener('pointerup', handleUp)
    window.addEventListener('pointercancel', handleCancel)
    return () => {
      container.removeEventListener('pointerdown', handleDown)
      window.removeEventListener('pointermove', handleMove)
      window.removeEventListener('pointerup', handleUp)
      window.removeEventListener('pointercancel', handleCancel)
      if (pointerId !== null) restoreMap()
    }
  }, [active, map, onCancel, onComplete])
  return draft.length > 1 ? <Polyline positions={draft.map((point) => [point.lat, point.lng] as [number, number])} pathOptions={{ color: '#d46a35', weight: 3, dashArray: '5 4', interactive: false }} /> : null
}

type SearchResult = GeoPoint & { displayName: string }
function SearchBox({ onSelect, onAdd, pointLimitReached }: { onSelect: (point: GeoPoint) => void; onAdd: (point: GeoPoint) => void; pointLimitReached: boolean }) {
  const map = useMap()
  const wrapperRef = useRef<HTMLDivElement>(null)
  const [query, setQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [message, setMessage] = useState('')
  const [result, setResult] = useState<SearchResult | null>(null)
  const lastRequest = useRef(0)
  const inFlight = useRef(false)

  useEffect(() => {
    if (wrapperRef.current) L.DomEvent.disableClickPropagation(wrapperRef.current)
  }, [])

  async function search(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const term = query.trim()
    if (!term || inFlight.current) return
    if (term.length > 160) { setMessage('Please keep the location search under 160 characters.'); return }

    inFlight.current = true
    setSearching(true)
    setMessage('')
    setResult(null)
    const wait = Math.max(0, 1100 - (Date.now() - lastRequest.current))
    if (wait) await new Promise((resolve) => window.setTimeout(resolve, wait))
    lastRequest.current = Date.now()
    const controller = new AbortController()
    const timeout = window.setTimeout(() => controller.abort(), 12_000)
    try {
      const params = new URLSearchParams({ q: term, format: 'jsonv2', limit: '1', countrycodes: 'np', addressdetails: '0' })
      const response = await fetch(`https://nominatim.openstreetmap.org/search?${params.toString()}`, {
        headers: { Accept: 'application/json' },
        signal: controller.signal,
        credentials: 'omit',
      })
      if (!response.ok) throw new Error(response.status === 429 ? 'Location search is rate-limited. Please wait before trying again.' : `Location search unavailable (HTTP ${response.status}).`)
      const data: unknown = await response.json()
      if (!Array.isArray(data) || data.length === 0) throw new Error('No matching Nepal location found. Try a more specific address or landmark.')
      const first = data[0] as { lat?: unknown; lon?: unknown; display_name?: unknown }
      const lat = Number(first.lat)
      const lng = Number(first.lon)
      if (!Number.isFinite(lat) || !Number.isFinite(lng) || lat < -90 || lat > 90 || lng < -180 || lng > 180) throw new Error('The location service returned invalid coordinates.')
      const selected = { lat, lng, displayName: typeof first.display_name === 'string' ? first.display_name : term }
      setResult(selected)
      map.setView([lat, lng], 18)
      onSelect(selected)
    } catch (error) {
      setMessage(error instanceof Error && error.name === 'AbortError' ? 'Location search timed out. Check your connection and try again.' : error instanceof Error ? error.message : 'Location search failed.')
    } finally {
      window.clearTimeout(timeout)
      inFlight.current = false
      setSearching(false)
    }
  }

  return <div ref={wrapperRef} className="site-map-search-wrap">
    <form className="site-map-search" onSubmit={search}>
      <input value={query} onChange={(event) => setQuery(event.target.value)} maxLength={160} placeholder="Search a Nepal address or landmark" aria-label="Search map location" />
      <button type="submit" disabled={searching || !query.trim()}>{searching ? 'Searching…' : 'Search'}</button>
    </form>
    {(message || result) && <div className="site-map-search-result" role="status">
      {message ? <span>{message}</span> : <><span>{result?.displayName}</span><button type="button" disabled={pointLimitReached} onClick={() => { if (result) onAdd({ lat: result.lat, lng: result.lng }); setResult(null) }}>{pointLimitReached ? 'Point limit reached' : 'Add as boundary point'}</button></>}
    </div>}
  </div>
}

function PointEditor({ point, onUpdate, onDelete, onClose }: {
  point: SurveyPoint
  onUpdate: (id: string, changes: Partial<Pick<SurveyPoint, 'lat' | 'lng' | 'label'>>) => void
  onDelete: (id: string) => void
  onClose: () => void
}) {
  const [latitude, setLatitude] = useState(String(point.lat))
  const [longitude, setLongitude] = useState(String(point.lng))
  const [coordinateError, setCoordinateError] = useState('')

  useEffect(() => {
    setLatitude(String(point.lat))
    setLongitude(String(point.lng))
    setCoordinateError('')
  }, [point.id, point.lat, point.lng])

  function applyCoordinates() {
    const lat = Number(latitude)
    const lng = Number(longitude)
    if (!latitude.trim() || !longitude.trim() || !Number.isFinite(lat) || !Number.isFinite(lng) || lat < -90 || lat > 90 || lng < -180 || lng > 180) {
      setCoordinateError('Enter a valid latitude (−90 to 90) and longitude (−180 to 180).')
      return
    }
    onUpdate(point.id, { lat, lng })
    setCoordinateError('')
  }

  return <div className="site-map-point-editor" aria-label={`Configure ${point.label}`}>
    <div className="site-map-point-editor-heading"><div><span>SELECTED BOUNDARY POINT</span><strong>{point.label}</strong></div><button type="button" onClick={onClose} aria-label="Close point settings">Close</button></div>
    <div className="site-map-point-fields">
      <label>Point name<input value={point.label} maxLength={24} onChange={(event) => onUpdate(point.id, { label: event.target.value })} /></label>
      <label>Latitude<input type="text" inputMode="decimal" value={latitude} onChange={(event) => setLatitude(event.target.value)} /></label>
      <label>Longitude<input type="text" inputMode="decimal" value={longitude} onChange={(event) => setLongitude(event.target.value)} /></label>
    </div>
    {coordinateError && <p className="site-map-warning" role="alert">{coordinateError}</p>}
    <div className="site-map-point-editor-footer"><span>Tap or drag this marker on the map to reposition it.</span><div><button type="button" onClick={applyCoordinates}>Apply coordinates</button><button type="button" onClick={() => onDelete(point.id)}>Delete point</button></div></div>
  </div>
}

export default function SiteMapWorkspace() {
  const [history, setHistory] = useState<{ past: SurveyPoint[][]; present: SurveyPoint[]; future: SurveyPoint[][] }>({ past: [], present: [], future: [] })
  const [selectedPointId, setSelectedPointId] = useState<string | null>(null)
  const [unit, setUnit] = useState<SiteAreaUnit>('sqm')
  const [drawingMode, setDrawingMode] = useState<DrawingMode>('click')
  const [title, setTitle] = useState('New site boundary')
  const [tileError, setTileError] = useState(false)
  const [mapMessage, setMapMessage] = useState('')
  const mapRef = useRef<LeafletMap | null>(null)
  const points = history.present
  const areaSqm = useMemo(() => polygonAreaSqm(points), [points])
  const perimeter = useMemo(() => polygonPerimeterMetres(points), [points])
  const boundaryError = useMemo(() => validateBoundary(points), [points])
  const validBoundary = boundaryError === null
  const area = formatArea(areaSqm, unit)
  const tileUrlSetting = (import.meta.env.VITE_OSM_TILE_URL as string | undefined)?.trim()
  const tileUrl = tileUrlSetting && tileUrlSetting.startsWith('https://') && ['{z}', '{x}', '{y}'].every((part) => tileUrlSetting.includes(part)) ? tileUrlSetting : DEFAULT_TILE_URL
  const tileAttribution = (import.meta.env.VITE_MAP_TILE_ATTRIBUTION as string | undefined)?.trim() || TILE_ATTRIBUTION
  const pointLimitReached = points.length >= MAX_BOUNDARY_POINTS
  const selectedPoint = points.find((point) => point.id === selectedPointId) ?? null

  function commitPoints(next: SurveyPoint[]) {
    setHistory((current) => ({ past: [...current.past, current.present].slice(-80), present: next, future: [] }))
  }

  function addPoints(coordinates: GeoPoint[]) {
    if (!coordinates.length) return
    if (points.length + coordinates.length > MAX_BOUNDARY_POINTS) {
      setMapMessage(`This boundary would exceed the ${MAX_BOUNDARY_POINTS}-point limit. Try drawing a simpler outline.`)
      return
    }
    let nextNumber = 1
    const additions = coordinates.map((point) => {
      while (points.some((item) => item.label === `P${nextNumber}`)) nextNumber += 1
      const nextPoint: SurveyPoint = { ...point, id: crypto.randomUUID(), label: `P${nextNumber}` }
      nextNumber += 1
      return nextPoint
    })
    commitPoints([...points, ...additions])
    setSelectedPointId(additions[additions.length - 1].id)
    setMapMessage('')
  }

  const addPoint = useCallback((point: GeoPoint) => addPoints([point]), [points])

  const handleGeomanCreate = useCallback((coordinates: GeoPoint[]) => {
    if (coordinates.length > 1 && distanceMetres(coordinates[0], coordinates[coordinates.length - 1]) < 0.05) coordinates = coordinates.slice(0, -1)
    addPoints(coordinates)
    setDrawingMode('click')
  }, [points])

  const handleFreehandComplete = useCallback((rawPoints: GeoPoint[]) => {
    const tolerances = [0.5, 0.75, 1, 1.5, 2, 3, 5, 8, 12, 20, 30, 50]
    let accepted: GeoPoint[] | null = null
    for (const tolerance of tolerances) {
      const candidate = simplifyBoundary(rawPoints, tolerance)
      if (candidate.length <= MAX_BOUNDARY_POINTS && validateBoundary(candidate) === null) { accepted = candidate; break }
    }
    if (!accepted) {
      const candidate = simplifyBoundary(rawPoints, 0.25)
      if (candidate.length <= MAX_BOUNDARY_POINTS && validateBoundary(candidate) === null) accepted = candidate
    }
    if (!accepted) {
      setMapMessage('The freehand outline could not form a valid boundary. Draw it again with a clearer, non-crossing outline.')
      return
    }
    addPoints(accepted)
    setMapMessage(`Freehand boundary simplified from ${rawPoints.length} sampled positions to ${accepted.length} boundary points.`)
    setDrawingMode('click')
  }, [points])

  const handleFreehandCancel = useCallback(() => setMapMessage('Freehand drawing cancelled. Try again when ready.'), [])

  function updatePoint(id: string, changes: Partial<Pick<SurveyPoint, 'lat' | 'lng' | 'label'>>) {
    commitPoints(points.map((item) => item.id === id ? { ...item, ...changes } : item))
  }

  function updatePointFromDrag(id: string, point: LatLng) {
    if (!Number.isFinite(point.lat) || !Number.isFinite(point.lng)) return
    updatePoint(id, { lat: point.lat, lng: point.lng })
  }

  function deletePoint(id: string) {
    commitPoints(points.filter((point) => point.id !== id))
    setSelectedPointId(null)
    setMapMessage('Point deleted. The boundary and measurements have been recalculated.')
  }

  function undo() {
    setHistory((current) => current.past.length ? {
      past: current.past.slice(0, -1),
      present: current.past[current.past.length - 1],
      future: [current.present, ...current.future],
    } : current)
    setSelectedPointId(null)
    setMapMessage('Undid the last boundary change.')
  }

  function redo() {
    setHistory((current) => current.future.length ? {
      past: [...current.past, current.present],
      present: current.future[0],
      future: current.future.slice(1),
    } : current)
    setSelectedPointId(null)
    setMapMessage('Restored the next boundary change.')
  }

  function finishClickDrawing() {
    const finished = mapRef.current?.pm.finishDraw() ?? false
    if (!finished) setMapMessage(points.length >= 3 ? 'Boundary points are ready. Check the outline and measurements below.' : 'Add at least three corners before finishing the boundary.')
  }

  function exportCoordinates() {
    if (!validBoundary) return
    const rows = [
      ['Site boundary', title.trim() || 'Untitled boundary'],
      ['Area', `${area.toFixed(4)} ${AREA_UNITS.find((item) => item.value === unit)?.label ?? unit}`],
      ['Area (m²)', areaSqm.toFixed(4)], ['Perimeter (m)', perimeter.toFixed(4)],
      [], ['Point', 'Latitude', 'Longitude'],
      ...points.map((point) => [point.label, point.lat.toFixed(8), point.lng.toFixed(8)]),
    ]
    const csv = rows.map((row) => row.map((cell) => `"${String(cell ?? '').replaceAll('"', '""')}"`).join(',')).join('\r\n')
    const url = URL.createObjectURL(new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8' }))
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `${title.trim().replace(/[^a-z0-9-_]+/gi, '-') || 'site-boundary'}.csv`
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  return <section className="projects-panel site-map-panel">
    <div className="section-heading project-heading"><div><p className="eyebrow">SITE SURVEY & LAND MEASUREMENT</p><h2>OpenStreetMap measurement workspace</h2><p>Choose click-to-draw for precise corners or freehand to sketch a boundary quickly.</p></div><span className="module-count">{points.length} / {MAX_BOUNDARY_POINTS} POINTS</span></div>
    <div className="site-map-toolbar"><label>Site / plot name<input value={title} onChange={(event) => setTitle(event.target.value)} maxLength={100} /></label><div className="site-map-actions"><button type="button" onClick={undo} disabled={!history.past.length}>Undo</button><button type="button" onClick={redo} disabled={!history.future.length}>Redo</button><button type="button" onClick={() => { commitPoints([]); setSelectedPointId(null); setMapMessage('Boundary cleared.') }} disabled={!points.length}>Clear boundary</button></div></div>
    <div className="site-map-modebar" role="group" aria-label="Boundary drawing mode">
      <button type="button" className={drawingMode === 'click' ? 'is-active' : ''} aria-pressed={drawingMode === 'click'} onClick={() => { setDrawingMode('click'); setMapMessage('Click-to-draw is active. Click each boundary corner, then finish the polygon.') }}>Click to draw</button>
      <button type="button" className={drawingMode === 'freehand' ? 'is-active' : ''} aria-pressed={drawingMode === 'freehand'} onClick={() => { mapRef.current?.pm.disableDraw(); setDrawingMode('freehand'); setMapMessage('Freehand is active. Press and drag across the map to sketch the boundary.') }}>Freehand</button>
      {drawingMode === 'click' ? <button type="button" className="site-map-finish" onClick={finishClickDrawing}>Finish boundary</button> : <button type="button" onClick={() => { setDrawingMode('click'); setMapMessage('Freehand mode closed.') }}>Exit freehand</button>}
    </div>
    <div className="site-map-canvas">
      <MapContainer center={[27.7172, 85.3240]} zoom={16} scrollWheelZoom className={`site-leaflet-map${drawingMode === 'freehand' ? ' is-freehand' : ''}`}>
        <TileLayer url={tileUrl} attribution={tileAttribution} maxZoom={19} eventHandlers={{ tileerror: () => setTileError(true), tileload: () => setTileError(false) }} />
        <SearchBox onSelect={() => setMapMessage('Location found. Add it as a boundary point if it belongs to your plot.')} onAdd={addPoint} pointLimitReached={pointLimitReached} />
        <MapDrawingController mode={drawingMode} onCreate={handleGeomanCreate} mapRef={mapRef} />
        <FreehandCapture active={drawingMode === 'freehand'} onComplete={handleFreehandComplete} onCancel={handleFreehandCancel} />
        {points.map((point, index) => <Marker key={point.id} position={[point.lat, point.lng]} icon={pointIcon(index + 1, selectedPointId === point.id)} draggable eventHandlers={{ click: () => setSelectedPointId(point.id), dragend: (event) => updatePointFromDrag(point.id, event.target.getLatLng()) }} />)}
        {points.length === 2 && <Polyline positions={points.map((point) => [point.lat, point.lng] as [number, number])} pathOptions={{ color: '#0d5d89', weight: 3, dashArray: '7 5' }} />}
        {points.length >= 3 && <Polygon positions={points.map((point) => [point.lat, point.lng] as [number, number])} pathOptions={{ color: validBoundary ? '#0d5d89' : '#b65b43', weight: 3, fillColor: validBoundary ? '#1e78a8' : '#c56c50', fillOpacity: validBoundary ? 0.2 : 0.08, dashArray: validBoundary ? undefined : '6 5' }} />}
        {points.length === 1 && <CircleMarker center={[points[0].lat, points[0].lng]} radius={4} pathOptions={{ color: '#0d5d89', fillColor: '#1e78a8', fillOpacity: 1 }} />}
      </MapContainer>
    </div>
    {selectedPoint && <PointEditor point={selectedPoint} onUpdate={updatePoint} onDelete={deletePoint} onClose={() => setSelectedPointId(null)} />}
    {tileError && <p className="site-map-warning" role="status">Some map tiles could not load. Check your connection or try again later; measurements from the points already placed remain available.</p>}
    {mapMessage && <p className="site-map-info" role="status">{mapMessage}</p>}
    <div className="site-map-results">
      <div className="site-map-result-main"><span>Calculated land area</span><strong>{validBoundary ? area.toLocaleString('en-NP', { maximumFractionDigits: 4 }) : '—'} <small>{AREA_UNITS.find((item) => item.value === unit)?.label}</small></strong><span>{validBoundary ? `${areaSqm.toLocaleString('en-NP', { maximumFractionDigits: 3 })} m²` : boundaryError}</span></div>
      <div className="site-map-result-item"><span>Perimeter</span><strong>{validBoundary ? `${perimeter.toLocaleString('en-NP', { maximumFractionDigits: 3 })} m` : '—'}</strong></div>
      <label className="site-map-unit">Display area in<select value={unit} onChange={(event) => setUnit(event.target.value as SiteAreaUnit)}>{AREA_UNITS.map(({ value, label }) => <option key={value} value={value}>{label}</option>)}</select></label>
    </div>
    <div className="site-map-footer"><p>Map data © OpenStreetMap contributors. Public tiles are community-funded and subject to usage limits. Area is an approximate geodesic calculation from the points you place, not a cadastral or legal survey. Check the boundary against an authoritative survey before valuation, design, or legal use.</p><button type="button" className="primary-button compact" disabled={!validBoundary} onClick={exportCoordinates}>Export coordinates (CSV)</button></div>
  </section>
}