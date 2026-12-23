import { useMemo, useRef, useState } from 'react'
import { CircleMarker, MapContainer, Marker, Polygon, TileLayer, useMap, useMapEvents } from 'react-leaflet'
import L from 'leaflet'
import type { LatLng, LeafletMouseEvent } from 'leaflet'
import 'leaflet/dist/leaflet.css'

type Point = { lat: number; lng: number }
type AreaUnit = 'sqm' | 'sqft' | 'ropani' | 'aana' | 'paisa' | 'daam' | 'bigha' | 'kattha' | 'dhur'

const AREA_FACTORS: Record<AreaUnit, number> = {
  sqm: 1, sqft: 10.7639104167, ropani: 1 / 508.73704704, aana: 1 / 31.79606544,
  paisa: 1 / 7.94901636, daam: 1 / 1.98725409, bigha: 1 / 6772.631616,
  kattha: 1 / 338.6315808, dhur: 1 / 16.93157904,
}
const POINT_ICON = L.divIcon({ className: 'site-map-point-icon', html: '<span></span>', iconSize: [18, 18], iconAnchor: [9, 9] })

function polygonAreaSqm(points: Point[]) {
  if (points.length < 3) return 0
  const radius = 6371008.8
  let sum = 0
  for (let i = 0; i < points.length; i += 1) {
    const current = points[i]
    const next = points[(i + 1) % points.length]
    const lat1 = current.lat * Math.PI / 180
    const lat2 = next.lat * Math.PI / 180
    const deltaLng = (next.lng - current.lng) * Math.PI / 180
    sum += deltaLng * (2 + Math.sin(lat1) + Math.sin(lat2))
  }
  return Math.abs(sum * radius * radius / 2)
}

function distanceMetres(a: Point, b: Point) {
  const radians = (value: number) => value * Math.PI / 180
  const dLat = radians(b.lat - a.lat)
  const dLng = radians(b.lng - a.lng)
  const lat1 = radians(a.lat)
  const lat2 = radians(b.lat)
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2
  return 6371008.8 * 2 * Math.atan2(Math.sqrt(h), Math.sqrt(1 - h))
}

function BoundaryClick({ onAdd }: { onAdd: (point: Point) => void }) {
  useMapEvents({ click(event: LeafletMouseEvent) { onAdd({ lat: event.latlng.lat, lng: event.latlng.lng }) } })
  return null
}

function SearchBox({ onSelect }: { onSelect: (point: Point) => void }) {
  const map = useMap()
  const [query, setQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [message, setMessage] = useState('')
  const lastRequest = useRef(0)

  async function search(event: React.FormEvent) {
    event.preventDefault()
    if (!query.trim() || searching) return
    const wait = Math.max(0, 1100 - (Date.now() - lastRequest.current))
    if (wait) await new Promise((resolve) => window.setTimeout(resolve, wait))
    lastRequest.current = Date.now()
    setSearching(true)
    setMessage('')
    try {
      const params = new URLSearchParams({ q: query.trim(), format: 'jsonv2', limit: '1', countrycodes: 'np' })
      const response = await fetch(`https://nominatim.openstreetmap.org/search?${params.toString()}`, { headers: { Accept: 'application/json' } })
      if (!response.ok) throw new Error(`Location search unavailable (${response.status}). Try again later.`)
      const results = await response.json() as Array<{ lat: string; lon: string; display_name: string }>
      if (!results.length) throw new Error('No matching Nepal location found. Try a nearby landmark or address.')
      const point = { lat: Number(results[0].lat), lng: Number(results[0].lon) }
      map.setView([point.lat, point.lng], 18)
      onSelect(point)
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Location search failed')
    } finally {
      setSearching(false)
    }
  }

  return <form className="site-map-search" onSubmit={search}>
    <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search address, place or landmark in Nepal" aria-label="Search map location" />
    <button type="submit" disabled={searching || !query.trim()}>{searching ? 'Searching…' : 'Search'}</button>
    {message && <span role="status">{message}</span>}
  </form>
}

export default function SiteMapWorkspace() {
  const [points, setPoints] = useState<Point[]>([])
  const [unit, setUnit] = useState<AreaUnit>('sqm')
  const [title, setTitle] = useState('New site boundary')
  const areaSqm = useMemo(() => polygonAreaSqm(points), [points])
  const perimeter = useMemo(() => points.length < 2 ? 0 : points.reduce((sum, point, index) => sum + distanceMetres(point, points[(index + 1) % points.length]), 0), [points])
  const closed = points.length >= 3
  const area = areaSqm * AREA_FACTORS[unit]
  const unitLabel: Record<AreaUnit, string> = { sqm: 'm²', sqft: 'ft²', ropani: 'ropani', aana: 'aana', paisa: 'paisa', daam: 'daam', bigha: 'bigha', kattha: 'kattha', dhur: 'dhur' }
  const tileUrl = (import.meta.env.VITE_OSM_TILE_URL as string | undefined) || 'https://tile.openstreetmap.org/{z}/{x}/{y}.png'

  function updatePoint(index: number, point: LatLng) {
    setPoints((current) => current.map((item, itemIndex) => itemIndex === index ? { lat: point.lat, lng: point.lng } : item))
  }

  function exportCoordinates() {
    const rows = [['Point', 'Latitude', 'Longitude'], ...points.map((point, index) => [String(index + 1), point.lat.toFixed(8), point.lng.toFixed(8)])]
    const csv = [
      ['Site boundary', title], ['Area', `${area.toFixed(3)} ${unitLabel[unit]}`], ['Area (m²)', areaSqm.toFixed(3)], ['Perimeter (m)', perimeter.toFixed(3)], [],
      ...rows,
    ].map((row) => row.map((cell) => `"${String(cell ?? '').replaceAll('"', '""')}"`).join(',')).join('\n')
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }))
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `${title.trim().replace(/[^a-z0-9-_]+/gi, '-') || 'site-boundary'}.csv`
    anchor.click()
    URL.revokeObjectURL(url)
  }

  return <section className="projects-panel site-map-panel">
    <div className="section-heading project-heading"><div><p className="eyebrow">SITE SURVEY & LAND MEASUREMENT</p><h2>OpenStreetMap measurement workspace</h2><p>Click the map to add boundary corners. Drag markers to adjust the plot outline.</p></div><span className="module-count">{points.length} POINTS</span></div>
    <div className="site-map-toolbar"><label>Site / plot name<input value={title} onChange={(event) => setTitle(event.target.value)} /></label><div className="site-map-actions"><button type="button" onClick={() => setPoints((current) => current.slice(0, -1))} disabled={!points.length}>Undo point</button><button type="button" onClick={() => setPoints([])} disabled={!points.length}>Clear boundary</button></div></div>
    <div className="site-map-canvas">
      <MapContainer center={[27.7172, 85.3240]} zoom={16} scrollWheelZoom className="site-leaflet-map">
        <TileLayer url={tileUrl} attribution='&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">OpenStreetMap contributors</a>' maxZoom={19} />
        <SearchBox onSelect={(point) => setPoints((current) => current.length ? [...current, point] : [point])} />
        <BoundaryClick onAdd={(point) => setPoints((current) => [...current, point])} />
        {points.map((point, index) => <Marker key={index} position={[point.lat, point.lng]} icon={POINT_ICON} draggable eventHandlers={{ dragend: (event) => updatePoint(index, event.target.getLatLng()) }} />)}
        {points.length >= 2 && <Polygon positions={points.map((point) => [point.lat, point.lng] as [number, number])} pathOptions={{ color: '#0d5d89', weight: 3, fillColor: '#1e78a8', fillOpacity: closed ? 0.22 : 0.08 }} />}
        {points.length === 1 && <CircleMarker center={[points[0].lat, points[0].lng]} radius={4} pathOptions={{ color: '#0d5d89', fillColor: '#1e78a8', fillOpacity: 1 }} />}
      </MapContainer>
    </div>
    <div className="site-map-results">
      <div className="site-map-result-main"><span>Calculated land area</span><strong>{closed ? area.toLocaleString('en-NP', { maximumFractionDigits: 3 }) : '—'} <small>{unitLabel[unit]}</small></strong><span>{closed ? `${areaSqm.toLocaleString('en-NP', { maximumFractionDigits: 2 })} m²` : 'Add at least 3 boundary points'}</span></div>
      <div className="site-map-result-item"><span>Perimeter</span><strong>{closed ? `${perimeter.toLocaleString('en-NP', { maximumFractionDigits: 2 })} m` : '—'}</strong></div>
      <label className="site-map-unit">Display area in<select value={unit} onChange={(event) => setUnit(event.target.value as AreaUnit)}>{Object.entries(unitLabel).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
    </div>
    <div className="site-map-footer"><p>Map data © OpenStreetMap contributors. Public map tiles are community-funded and subject to fair-use limits. Area uses a spherical-earth approximation; verify boundaries against an authoritative cadastral survey before legal or valuation use.</p><button type="button" className="primary-button compact" disabled={!closed} onClick={exportCoordinates}>Export coordinates (CSV)</button></div>
  </section>
}