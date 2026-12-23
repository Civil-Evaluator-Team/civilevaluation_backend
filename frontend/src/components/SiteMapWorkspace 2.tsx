import { useMemo, useState } from 'react'
import { APIProvider, Map, Marker, Polygon, useMap, useMapsLibrary } from '@vis.gl/react-google-maps'

type Point = { lat: number; lng: number }
type AreaUnit = 'sqm' | 'sqft' | 'ropani' | 'aana' | 'paisa' | 'daam' | 'bigha' | 'kattha' | 'dhur'

const AREA_FACTORS: Record<AreaUnit, number> = {
  sqm: 1, sqft: 10.7639104167, ropani: 1 / 508.73704704, aana: 1 / 31.79606544,
  paisa: 1 / 7.94901636, daam: 1 / 1.98725409, bigha: 1 / 6772.631616,
  kattha: 1 / 338.6315808, dhur: 1 / 16.93157904,
}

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

function MapSearch({ onSelect }: { onSelect: (point: Point) => void }) {
  const map = useMap()
  const geocoding = useMapsLibrary('geocoding')
  const [query, setQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [message, setMessage] = useState('')

  async function search(event: React.FormEvent) {
    event.preventDefault()
    if (!map || !geocoding || !query.trim()) return
    setSearching(true)
    setMessage('')
    try {
      const result = await new geocoding.Geocoder().geocode({ address: query.trim(), region: 'np' })
      const location = result.results[0]?.geometry.location
      if (!location) throw new Error('No matching location found. Try a nearby place or address.')
      map.panTo(location)
      map.setZoom(19)
      onSelect({ lat: location.lat(), lng: location.lng() })
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Location search failed')
    } finally {
      setSearching(false)
    }
  }

  return <form className="site-map-search" onSubmit={search}>
    <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search address, place or landmark" aria-label="Search map location" />
    <button type="submit" disabled={searching || !query.trim()}>{searching ? 'Searching…' : 'Search'}</button>
    {message && <span role="status">{message}</span>}
  </form>
}

export default function SiteMapWorkspace() {
  const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY as string | undefined
  const [points, setPoints] = useState<Point[]>([])
  const [unit, setUnit] = useState<AreaUnit>('sqm')
  const [mapType, setMapType] = useState<'roadmap' | 'satellite' | 'hybrid' | 'terrain'>('satellite')
  const [title, setTitle] = useState('New site boundary')
  const areaSqm = useMemo(() => polygonAreaSqm(points), [points])
  const perimeter = useMemo(() => points.length < 2 ? 0 : points.reduce((sum, point, index) => sum + distanceMetres(point, points[(index + 1) % points.length]), 0), [points])
  const closed = points.length >= 3
  const area = areaSqm * AREA_FACTORS[unit]
  const unitLabel: Record<AreaUnit, string> = { sqm: 'm²', sqft: 'ft²', ropani: 'ropani', aana: 'aana', paisa: 'paisa', daam: 'daam', bigha: 'bigha', kattha: 'kattha', dhur: 'dhur' }

  function updatePoint(index: number, point: Point) {
    setPoints((current) => current.map((item, itemIndex) => itemIndex === index ? point : item))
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

  if (!apiKey) return <section className="projects-panel site-map-panel">
    <div className="section-heading project-heading"><div><p className="eyebrow">SITE SURVEY & LAND MEASUREMENT</p><h2>Google Maps workspace</h2><p>Interactive boundary drawing and land-area measurement.</p></div></div>
    <div className="site-map-key-notice"><strong>Google Maps API key required</strong><p>Add <code>VITE_GOOGLE_MAPS_API_KEY</code> to <code>frontend/.env</code>, then restart the Vite frontend. Enable Maps JavaScript API and Geocoding API for that key.</p><p>Keep the key restricted to your local development website/referrer and do not commit it to Git.</p></div>
  </section>

  return <section className="projects-panel site-map-panel">
    <div className="section-heading project-heading"><div><p className="eyebrow">SITE SURVEY & LAND MEASUREMENT</p><h2>Map measurement workspace</h2><p>Draw the site boundary on the map. Tap/click to add corners; drag a marker to adjust it.</p></div><span className="module-count">{points.length} POINTS</span></div>
    <div className="site-map-toolbar"><label>Site / plot name<input value={title} onChange={(event) => setTitle(event.target.value)} /></label><div className="site-map-actions"><button type="button" onClick={() => setMapType((value) => value === 'satellite' ? 'roadmap' : 'satellite')}>{mapType === 'satellite' ? 'Map view' : 'Satellite view'}</button><button type="button" onClick={() => setPoints((current) => current.slice(0, -1))} disabled={!points.length}>Undo point</button><button type="button" onClick={() => setPoints([])} disabled={!points.length}>Clear boundary</button></div></div>
    <div className="site-map-canvas">
      <APIProvider apiKey={apiKey} libraries={['geocoding']}>
        <Map defaultCenter={{ lat: 27.7172, lng: 85.3240 }} defaultZoom={17} mapTypeId={mapType} gestureHandling="greedy" disableDefaultUI={false} clickableIcons={false} onClick={(event) => { if (event.detail.latLng) setPoints((current) => [...current, event.detail.latLng!]) }}>
          <MapSearch onSelect={(point) => setPoints((current) => current.length ? [...current, point] : [point])} />
          {points.map((point, index) => <Marker key={index} position={point} draggable onDragEnd={(event) => { if (event.latLng) updatePoint(index, { lat: event.latLng.lat(), lng: event.latLng.lng() }) }} label={{ text: String(index + 1), color: '#ffffff', fontWeight: '700' }} />)}
          {points.length >= 2 && <Polygon paths={points} options={{ fillColor: '#1e78a8', fillOpacity: closed ? 0.22 : 0.08, strokeColor: '#0d5d89', strokeOpacity: 1, strokeWeight: 3, clickable: false, geodesic: true }} />}
        </Map>
      </APIProvider>
    </div>
    <div className="site-map-results">
      <div className="site-map-result-main"><span>Calculated land area</span><strong>{closed ? area.toLocaleString('en-NP', { maximumFractionDigits: 3 }) : '—'} <small>{unitLabel[unit]}</small></strong><span>{closed ? `${areaSqm.toLocaleString('en-NP', { maximumFractionDigits: 2 })} m²` : 'Add at least 3 boundary points'}</span></div>
      <div className="site-map-result-item"><span>Perimeter</span><strong>{closed ? `${perimeter.toLocaleString('en-NP', { maximumFractionDigits: 2 })} m` : '—'}</strong></div>
      <label className="site-map-unit">Display area in<select value={unit} onChange={(event) => setUnit(event.target.value as AreaUnit)}>{Object.entries(unitLabel).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
    </div>
    <div className="site-map-footer"><p>Area is calculated from the selected geographic coordinates using a spherical-earth approximation. Verify boundaries and measurements against an authoritative cadastral survey before legal or valuation use.</p><button type="button" className="primary-button compact" disabled={!closed} onClick={exportCoordinates}>Export coordinates (CSV)</button></div>
  </section>
}