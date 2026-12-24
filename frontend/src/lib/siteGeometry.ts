export type GeoPoint = { lat: number; lng: number }
export type SiteAreaUnit = 'sqm' | 'sqft' | 'ropani' | 'aana' | 'paisa' | 'daam' | 'bigha' | 'kattha' | 'dhur'

export const MAX_BOUNDARY_POINTS = 500
export const EARTH_RADIUS_METRES = 6_371_008.8
export const SQM_PER_UNIT: Record<SiteAreaUnit, number> = {
  sqm: 1,
  sqft: 0.09290304,
  ropani: 508.73704704,
  aana: 31.79606544,
  paisa: 7.94901636,
  daam: 1.98725409,
  bigha: 6_772.631616,
  kattha: 338.6315808,
  dhur: 16.93157904,
}

function pointToSegmentDistance(point: XY, start: XY, end: XY): number {
  const dx = end.x - start.x
  const dy = end.y - start.y
  const lengthSquared = dx * dx + dy * dy
  if (lengthSquared === 0) return Math.hypot(point.x - start.x, point.y - start.y)
  const t = Math.max(0, Math.min(1, ((point.x - start.x) * dx + (point.y - start.y) * dy) / lengthSquared))
  return Math.hypot(point.x - (start.x + t * dx), point.y - (start.y + t * dy))
}

function simplifyOpenPath(points: XY[], toleranceMetres: number): XY[] {
  if (points.length <= 2) return points
  let farthestDistance = 0
  let farthestIndex = 0
  for (let index = 1; index < points.length - 1; index += 1) {
    const distance = pointToSegmentDistance(points[index], points[0], points[points.length - 1])
    if (distance > farthestDistance) { farthestDistance = distance; farthestIndex = index }
  }
  if (farthestDistance <= toleranceMetres) return [points[0], points[points.length - 1]]
  const left = simplifyOpenPath(points.slice(0, farthestIndex + 1), toleranceMetres)
  const right = simplifyOpenPath(points.slice(farthestIndex), toleranceMetres)
  return [...left.slice(0, -1), ...right]
}

/** Simplifies a closed freehand boundary in a local metre-based projection. */
export function simplifyBoundary(points: GeoPoint[], toleranceMetres = 0.75): GeoPoint[] {
  if (points.length < 4 || !Number.isFinite(toleranceMetres) || toleranceMetres <= 0) return points.slice()
  const deduplicated = points.filter((point, index) => index === 0 || distanceMetres(points[index - 1], point) >= 0.15)
  if (deduplicated.length > 3 && distanceMetres(deduplicated[0], deduplicated[deduplicated.length - 1]) < 0.75) deduplicated.pop()
  if (deduplicated.length < 3) return deduplicated

  const projected = projectLocally(deduplicated)
  let pivot = 1
  let maximumDistance = 0
  for (let index = 1; index < projected.length; index += 1) {
    const distance = Math.hypot(projected[index].x - projected[0].x, projected[index].y - projected[0].y)
    if (distance > maximumDistance) { maximumDistance = distance; pivot = index }
  }
  const firstArc = simplifyOpenPath(projected.slice(0, pivot + 1), toleranceMetres)
  const secondArc = simplifyOpenPath([...projected.slice(pivot), projected[0]], toleranceMetres)
  const simplified = [...firstArc.slice(0, -1), ...secondArc.slice(0, -1)]
  const sourceByCoordinate = new Map(projected.map((point, index) => [`${point.x}:${point.y}`, deduplicated[index]]))
  return simplified.map((point) => sourceByCoordinate.get(`${point.x}:${point.y}`) ?? deduplicated[0])
}

const radians = (degrees: number) => degrees * Math.PI / 180
const normaliseRadians = (value: number) => ((value + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI

export function distanceMetres(a: GeoPoint, b: GeoPoint): number {
  const lat1 = radians(a.lat)
  const lat2 = radians(b.lat)
  const dLat = lat2 - lat1
  const dLng = normaliseRadians(radians(b.lng - a.lng))
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2
  return 2 * EARTH_RADIUS_METRES * Math.atan2(Math.sqrt(Math.min(1, h)), Math.sqrt(Math.max(0, 1 - h)))
}

type XY = { x: number; y: number }
function projectLocally(points: GeoPoint[]): XY[] {
  const originLat = radians(points.reduce((sum, point) => sum + point.lat, 0) / points.length)
  const originLng = radians(points[0].lng)
  return points.map((point) => ({
    x: EARTH_RADIUS_METRES * normaliseRadians(radians(point.lng) - originLng) * Math.cos(originLat),
    y: EARTH_RADIUS_METRES * (radians(point.lat) - originLat),
  }))
}

function orientation(a: XY, b: XY, c: XY): number {
  return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
}

function onSegment(a: XY, b: XY, p: XY): boolean {
  const epsilon = 1e-7
  return Math.abs(orientation(a, b, p)) < epsilon && p.x >= Math.min(a.x, b.x) - epsilon && p.x <= Math.max(a.x, b.x) + epsilon && p.y >= Math.min(a.y, b.y) - epsilon && p.y <= Math.max(a.y, b.y) + epsilon
}

function segmentsIntersect(a: XY, b: XY, c: XY, d: XY): boolean {
  const o1 = orientation(a, b, c)
  const o2 = orientation(a, b, d)
  const o3 = orientation(c, d, a)
  const o4 = orientation(c, d, b)
  if (((o1 > 0 && o2 < 0) || (o1 < 0 && o2 > 0)) && ((o3 > 0 && o4 < 0) || (o3 < 0 && o4 > 0))) return true
  return (Math.abs(o1) < 1e-7 && onSegment(a, b, c)) || (Math.abs(o2) < 1e-7 && onSegment(a, b, d)) || (Math.abs(o3) < 1e-7 && onSegment(c, d, a)) || (Math.abs(o4) < 1e-7 && onSegment(c, d, b))
}

export function validateBoundary(points: GeoPoint[]): string | null {
  if (points.length < 3) return 'Add at least 3 boundary corners to calculate the plot area.'
  if (points.length > MAX_BOUNDARY_POINTS) return `A boundary can contain at most ${MAX_BOUNDARY_POINTS} points.`
  for (const [index, point] of points.entries()) {
    if (!Number.isFinite(point.lat) || !Number.isFinite(point.lng) || point.lat < -90 || point.lat > 90 || point.lng < -180 || point.lng > 180) return `Point ${index + 1} has invalid coordinates.`
  }
  for (let i = 0; i < points.length; i += 1) {
    if (distanceMetres(points[i], points[(i + 1) % points.length]) < 0.05) return `Points ${i + 1} and ${(i + 1) % points.length + 1} are too close together. Remove the duplicate corner.`
  }
  const projected = projectLocally(points)
  for (let i = 0; i < projected.length; i += 1) {
    const previous = projected[(i - 1 + projected.length) % projected.length]
    const current = projected[i]
    const next = projected[(i + 1) % projected.length]
    const dot = (previous.x - current.x) * (next.x - current.x) + (previous.y - current.y) * (next.y - current.y)
    if (Math.abs(orientation(previous, current, next)) < 1e-7 && dot > 1e-7) return 'Two neighbouring edges overlap or reverse direction. Adjust the corner points.'
  }
  for (let i = 0; i < projected.length; i += 1) {
    const iNext = (i + 1) % projected.length
    for (let j = i + 1; j < projected.length; j += 1) {
      const jNext = (j + 1) % projected.length
      if (i === j || iNext === j || jNext === i) continue
      if (segmentsIntersect(projected[i], projected[iNext], projected[j], projected[jNext])) return 'The boundary crosses itself or overlaps an edge. Adjust the corner points to make one simple outline.'
    }
  }
  if (polygonAreaSqm(points) < 0.01) return 'The boundary area is too small or degenerate to measure reliably.'
  return null
}

export function polygonAreaSqm(points: GeoPoint[]): number {
  if (points.length < 3) return 0
  let sum = 0
  for (let i = 0; i < points.length; i += 1) {
    const current = points[i]
    const next = points[(i + 1) % points.length]
    const lat1 = radians(current.lat)
    const lat2 = radians(next.lat)
    const deltaLng = normaliseRadians(radians(next.lng - current.lng))
    sum += deltaLng * (2 + Math.sin(lat1) + Math.sin(lat2))
  }
  return Math.abs(sum * EARTH_RADIUS_METRES ** 2 / 2)
}

export function polygonPerimeterMetres(points: GeoPoint[]): number {
  if (points.length < 2) return 0
  return points.reduce((sum, point, index) => sum + distanceMetres(point, points[(index + 1) % points.length]), 0)
}

export function formatArea(areaSqm: number, unit: SiteAreaUnit): number {
  return areaSqm / SQM_PER_UNIT[unit]
}