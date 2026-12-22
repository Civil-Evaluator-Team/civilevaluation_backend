import { lazy, Suspense, useEffect, useState } from 'react'
import type { User } from './lib/api'
import { createOrganization, createProject, archiveProject, createProperty, createBuilding, createBuildingFloor, createMeasurement, createInspection, createObservation, createValuation, createCost, createSale, getOrganizations, getProjects, getProperties, getBuildings, getBuildingFloors, getMeasurements, getInspections, getObservations, getDocuments, getValuations, getCosts, getSales, getOrganizationDashboard, uploadDocument, getDocumentDownloadUrl, signupLocal, loginLocal, getCurrentUser, type Organization, type OrganizationDashboard, type Project, type Property, type Building, type BuildingFloor, type Measurement, type Inspection, type Observation, type DocumentRecord, type Valuation, type CostRecord, type SaleRecord } from './lib/api'
import ReportsPanel from './components/ReportsPanel'
import TeamMembersPanel from './components/TeamMembersPanel'
import SettingsPanel from './components/SettingsPanel'
import CalculationWorkspace from './components/CalculationWorkspace'
import RateAnalysisWorkspace from './components/RateAnalysisWorkspace'
const SiteMapWorkspace = lazy(() => import('./components/SiteMapWorkspace'))
import SplitText from './components/SplitText.jsx'
import SpotlightCard from './components/SpotlightCard.jsx'
import GhostFibers from './components/GhostFibers'

type AuthMode = 'login' | 'register'

const modules = [
  ['Projects', 'Organize evaluation assignments', 'folder-kanban', 'projects'],
  ['Properties & Land', 'Land records, ownership and location', 'map-pinned', 'properties'],
  ['Buildings', 'Building details, floors and materials', 'building-2', 'properties'],
  ['Measurements', 'Area, volume and quantity calculations', 'ruler', 'measurements'],
  ['Inspections', 'Condition surveys and site observations', 'clipboard-check', 'inspections'],
  ['Documents', 'Plans, scans, photographs and files', 'files', 'documents'],
  ['Valuation & Finance', 'Property value, costs and sale records', 'chart-no-axes-combined', 'valuation'],
  ['Reports', 'Evaluation reports and PDF exports', 'file-chart-column', 'reports'],
]

const managementNavigation = [
  { page: 'projects', title: 'Projects', icon: '▦' },
  { page: 'properties', title: 'Properties & Buildings', icon: '⌂' },
  { page: 'measurements', title: 'Measurements', icon: '↔' },
  { page: 'inspections', title: 'Inspections', icon: '✓' },
  { page: 'documents', title: 'Documents', icon: '▤' },
  { page: 'valuation', title: 'Valuation', icon: '◇' },
  { page: 'finance', title: 'Financial Records', icon: '＄' },
  { page: 'reports', title: 'Reports', icon: '▧' },
]

function App() {
  const [user, setUser] = useState<User | null>(null)
  const [activePage, setActivePage] = useState('dashboard')
  const [mobileNavOpen, setMobileNavOpen] = useState(false)
  const [currentTime, setCurrentTime] = useState(() => new Date())
  const [loading, setLoading] = useState(true)
  const [mode, setMode] = useState<AuthMode>('login')
  const [showPassword, setShowPassword] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [organizations, setOrganizations] = useState<Organization[]>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [properties, setProperties] = useState<Property[]>([])
  const [buildingsByProperty, setBuildingsByProperty] = useState<Record<number, Building[]>>({})
  const [floorsByBuilding, setFloorsByBuilding] = useState<Record<number, BuildingFloor[]>>({})
  const [measurements, setMeasurements] = useState<Measurement[]>([])
  const [inspections, setInspections] = useState<Inspection[]>([])
  const [observationsByInspection, setObservationsByInspection] = useState<Record<number, Observation[]>>({})
  const [documents, setDocuments] = useState<DocumentRecord[]>([])
  const [valuations, setValuations] = useState<Valuation[]>([])
  const [costs, setCosts] = useState<CostRecord[]>([])
  const [sales, setSales] = useState<SaleRecord[]>([])
  const [dashboardStats, setDashboardStats] = useState<OrganizationDashboard | null>(null)
  const [profileReady, setProfileReady] = useState(false)
  const [showCreateOrg, setShowCreateOrg] = useState(false)
  const [selectedOrg, setSelectedOrg] = useState<Organization | null>(null)
  const [showProjectForm, setShowProjectForm] = useState(false)
  const [showPropertyForm, setShowPropertyForm] = useState(false)
  const [projectSearch, setProjectSearch] = useState('')
  const [projectStatusFilter, setProjectStatusFilter] = useState('all')
  const [buildingFormPropertyId, setBuildingFormPropertyId] = useState<number | null>(null)
  const [floorFormBuildingId, setFloorFormBuildingId] = useState<number | null>(null)
  const [observationFormInspectionId, setObservationFormInspectionId] = useState<number | null>(null)

  useEffect(() => {
    const timer = window.setInterval(() => setCurrentTime(new Date()), 30_000)
    return () => window.clearInterval(timer)
  }, [])

  useEffect(() => {
    const token = localStorage.getItem('civil_evaluator_token')
    if (!token) { setLoading(false); return }
    const sessionUser: User = { id: 0, full_name: '', email: '', access_token: token, displayName: '' }
    getCurrentUser(sessionUser).then((profile) => {
      setUser({ ...profile, access_token: token, displayName: profile.full_name })
    }).catch(() => {
      localStorage.removeItem('civil_evaluator_token')
    }).finally(() => setLoading(false))
  }, [])

  useEffect(() => {
    if (!user) return
    let cancelled = false
    async function loadWorkspace() {
      setProfileReady(false)
      try {
        const orgs = await getOrganizations(user!)
        if (cancelled) return
        setOrganizations(orgs)
        if (orgs.length) {
          const savedOrgId = Number(localStorage.getItem('civil_evaluator_organization_id'))
          const org = orgs.find((item) => item.id === savedOrgId) || orgs[0]
          setSelectedOrg(org)
          localStorage.setItem('civil_evaluator_organization_id', String(org.id))
          setProjects(await getProjects(user!, org.id))
          const propertyRows = await getProperties(user!, org.id)
          setProperties(propertyRows)
          const buildingPairs = await Promise.all(propertyRows.map(async (property) => [property.id, await getBuildings(user!, property.id)] as const))
          setBuildingsByProperty(Object.fromEntries(buildingPairs))
          const allBuildings = buildingPairs.flatMap(([, rows]) => rows)
          const floorPairs = await Promise.all(allBuildings.map(async (building) => [building.id, await getBuildingFloors(user!, building.id)] as const))
          setFloorsByBuilding(Object.fromEntries(floorPairs))
          setMeasurements(await getMeasurements(user!, org.id))
          const inspectionRows = await getInspections(user!, org.id)
          setInspections(inspectionRows)
          const observationPairs = await Promise.all(inspectionRows.map(async (inspection) => [inspection.id, await getObservations(user!, inspection.id)] as const))
          setObservationsByInspection(Object.fromEntries(observationPairs))
          setDocuments(await getDocuments(user!, org.id))
          setValuations(await getValuations(user!, org.id))
          setCosts(await getCosts(user!, org.id))
          setSales(await getSales(user!, org.id))
          setDashboardStats(await getOrganizationDashboard(user!, org.id))
        }
      } catch (err) {
        if (!cancelled) setError(err instanceof Error ? err.message : 'Could not load your local workspace')
      } finally {
        if (!cancelled) setProfileReady(true)
      }
    }
    loadWorkspace()
    return () => { cancelled = true }
  }, [user])

  function logout() {
    localStorage.removeItem('civil_evaluator_token')
    setUser(null)
    setOrganizations([])
    setSelectedOrg(null)
    setProfileReady(false)
    setMode('login')
  }

  async function handleAuth(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError(''); setNotice(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const email = String(form.get('email') || '').trim()
    const password = String(form.get('password') || '')
    try {
      const result = mode === 'register'
        ? await signupLocal({
            full_name: String(form.get('name') || '').trim(),
            email,
            password,
            organization_name: String(form.get('organization_name') || '').trim(),
          })
        : await loginLocal({ email, password })
      localStorage.setItem('civil_evaluator_token', result.access_token)
      setUser({ ...result.user, access_token: result.access_token, displayName: result.user.full_name })
      setActivePage('dashboard')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed')
    } finally { setBusy(false) }
  }

  async function handleCreateValuation(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const propertyId = Number(value('property_id'))
      const valuation = await createValuation(user, selectedOrg.id, propertyId, {
        valuation_date: value('valuation_date'), method: value('method'), land_rate: value('land_rate'),
        land_rate_unit: value('land_rate_unit'), building_rate: value('building_rate'), building_rate_unit: value('building_rate_unit'),
        annual_depreciation_percent: value('annual_depreciation_percent'), max_depreciation_percent: value('max_depreciation_percent'), currency: value('currency'),
      })
      setValuations((items) => [valuation, ...items]); event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create valuation') }
    finally { setBusy(false) }
  }

  async function handleCreateCost(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    const propertyId = value('property_id')
    const property = properties.find((item) => item.id === Number(propertyId))
    try {
      const cost = await createCost(user, selectedOrg.id, {
        project_id: property?.project_id, property_id: property?.id, category: value('category'), amount: value('amount'),
        currency: value('currency'), cost_date: value('cost_date'), description: value('description') || undefined,
      })
      setCosts((items) => [cost, ...items]); event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save cost') }
    finally { setBusy(false) }
  }

  async function handleCreateSale(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const sale = await createSale(user, selectedOrg.id, {
        property_id: Number(value('property_id')), sale_date: value('sale_date'), asking_price: value('asking_price') || undefined,
        sale_price: value('sale_price'), acquisition_cost: value('acquisition_cost') || '0', transaction_cost: value('transaction_cost') || '0',
        currency: value('currency'), status: value('status'), notes: value('notes') || undefined,
      })
      setSales((items) => [sale, ...items]); event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save sale') }
    finally { setBusy(false) }
  }

  async function handleUploadDocument(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const file = form.get('file')
    try {
      if (!(file instanceof File) || !file.size) throw new Error('Choose a PDF or image file first')
      const propertyId = String(form.get('property_id') || '')
      const document = await uploadDocument(user, selectedOrg.id, file, String(form.get('document_type') || 'general'), propertyId ? Number(propertyId) : undefined)
      setDocuments((items) => [document, ...items])
      event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not upload document') }
    finally { setBusy(false) }
  }

  async function openDocument(documentId: number) {
    if (!user) return
    setError('')
    try { const url = await getDocumentDownloadUrl(user, documentId); window.open(url, '_blank', 'noopener,noreferrer') }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not open document') }
  }

  async function handleCreateInspection(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const inspection = await createInspection(user, selectedOrg.id, {
        property_id: Number(value('property_id')),
        building_id: value('building_id') ? Number(value('building_id')) : undefined,
        inspection_date: value('inspection_date'), status: value('status'),
        overall_condition: value('overall_condition') || undefined, summary: value('summary') || undefined,
      })
      setInspections((items) => [inspection, ...items]); setObservationsByInspection((items) => ({ ...items, [inspection.id]: [] }))
      event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create inspection') }
    finally { setBusy(false) }
  }

  async function handleCreateObservation(event: React.FormEvent<HTMLFormElement>, inspectionId: number) {
    event.preventDefault(); if (!user) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const observation = await createObservation(user, inspectionId, {
        component: value('component'), defect_type: value('defect_type'), severity: value('severity'),
        description: value('description'), recommendation: value('recommendation') || undefined,
        location_reference: value('location_reference') || undefined,
      })
      setObservationsByInspection((items) => ({ ...items, [inspectionId]: [observation, ...(items[inspectionId] || [])] }))
      setObservationFormInspectionId(null)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save observation') }
    finally { setBusy(false) }
  }

  async function handleCreateMeasurement(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    const propertyId = Number(value('property_id'))
    const property = properties.find((item) => item.id === propertyId)
    const dimensions = Object.fromEntries(['length','width','height','base','radius','parallel_a','parallel_b','quantity'].filter((key) => value(key)).map((key) => [key, value(key)]))
    try {
      if (!property) throw new Error('Select a property for this measurement')
      const measurement = await createMeasurement(user, selectedOrg.id, {
        project_id: property.project_id, property_id: property.id,
        building_id: value('building_id') ? Number(value('building_id')) : undefined,
        title: value('title'), calculation_type: value('calculation_type'), dimensions,
        unit: value('unit'), notes: value('notes') || undefined,
      })
      setMeasurements((items) => [measurement, ...items])
      event.currentTarget.reset()
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save measurement') }
    finally { setBusy(false) }
  }

  async function handleCreateProperty(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const property = await createProperty(user, selectedOrg.id, {
        project_id: Number(value('project_id')), name: value('name'), property_code: value('property_code') || undefined,
        property_type: value('property_type'), ownership_status: value('ownership_status') || undefined,
        land_use: value('land_use') || undefined, area: value('area') || undefined, area_unit: value('area_unit') || undefined,
        address: value('address') || undefined,
        location: { province: value('province') || undefined, district: value('district') || undefined,
          municipality: value('municipality') || undefined, ward: value('ward') || undefined, tole: value('tole') || undefined,
          latitude: value('latitude') || undefined, longitude: value('longitude') || undefined,
          parcel_number: value('parcel_number') || undefined, map_sheet_number: value('map_sheet_number') || undefined },
      })
      setProperties((items) => [property, ...items]); setBuildingsByProperty((items) => ({ ...items, [property.id]: [] })); setShowPropertyForm(false)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create property') }
    finally { setBusy(false) }
  }

  async function handleCreateBuilding(event: React.FormEvent<HTMLFormElement>, propertyId: number) {
    event.preventDefault(); if (!user) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const building = await createBuilding(user, propertyId, {
        name: value('name'), building_type: value('building_type') || undefined, usage: value('usage') || undefined,
        construction_year: value('construction_year') ? Number(value('construction_year')) : undefined,
        structure_type: value('structure_type') || undefined, foundation_material: value('foundation_material') || undefined,
        roof_material: value('roof_material') || undefined, wall_material: value('wall_material') || undefined,
        condition: value('condition') || undefined,
      })
      setBuildingsByProperty((items) => ({ ...items, [propertyId]: [...(items[propertyId] || []), building] }))
      setFloorsByBuilding((items) => ({ ...items, [building.id]: [] })); setBuildingFormPropertyId(null)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create building') }
    finally { setBusy(false) }
  }

  async function handleCreateFloor(event: React.FormEvent<HTMLFormElement>, buildingId: number) {
    event.preventDefault(); if (!user) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const floor = await createBuildingFloor(user, buildingId, {
        floor_label: value('floor_label'), floor_number: Number(value('floor_number')),
        floor_area: value('floor_area') || undefined, area_unit: value('area_unit') || undefined,
        use_type: value('use_type') || undefined,
      })
      setFloorsByBuilding((items) => ({ ...items, [buildingId]: [...(items[buildingId] || []), floor].sort((a, b) => a.floor_number - b.floor_number) }))
      setFloorFormBuildingId(null)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create floor') }
    finally { setBusy(false) }
  }

  async function handleCreateProject(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user || !selectedOrg) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    try {
      const project = await createProject(user, selectedOrg.id, {
        name: String(form.get('name') || '').trim(),
        project_code: String(form.get('project_code') || '').trim() || undefined,
        description: String(form.get('description') || '').trim() || undefined,
        client_name: String(form.get('client_name') || '').trim() || undefined,
        client_email: String(form.get('client_email') || '').trim() || undefined,
        client_phone: String(form.get('client_phone') || '').trim() || undefined,
        status: String(form.get('status') || 'planning'),
        start_date: String(form.get('start_date') || '') || undefined,
        end_date: String(form.get('end_date') || '') || undefined,
      })
      setProjects((items) => [project, ...items]); setShowProjectForm(false)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create project') }
    finally { setBusy(false) }
  }

  async function handleArchiveProject(project: Project) {
    if (!user || !window.confirm(`Archive project “${project.name}”? Its records will be retained.`)) return
    setError(''); setBusy(true)
    try {
      await archiveProject(user, project.id)
      setProjects((items) => items.filter((item) => item.id !== project.id))
      if (selectedOrg) setDashboardStats(await getOrganizationDashboard(user, selectedOrg.id))
      setNotice(`Project “${project.name}” was archived.`)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not archive project') }
    finally { setBusy(false) }
  }

  async function handleCreateOrganization(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); if (!user) return
    setError(''); setBusy(true)
    const form = new FormData(event.currentTarget)
    try {
      const org = await createOrganization(user, {
        name: String(form.get('name') || '').trim(),
        legal_name: String(form.get('legal_name') || '').trim() || undefined,
        registration_number: String(form.get('registration_number') || '').trim() || undefined,
        email: String(form.get('email') || '').trim() || undefined,
        phone: String(form.get('phone') || '').trim() || undefined,
        address: String(form.get('address') || '').trim() || undefined,
      })
      setOrganizations((items) => [...items, org]); setShowCreateOrg(false)
      await handleSwitchOrganization(org)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not create organization') }
    finally { setBusy(false) }
  }

  async function handleSwitchOrganization(org: Organization) {
    if (!user || org.id === selectedOrg?.id) return
    setSelectedOrg(org)
    localStorage.setItem('civil_evaluator_organization_id', String(org.id))
    setProfileReady(false)
    setError('')
    setNotice('')
    setProjects([]); setProperties([]); setBuildingsByProperty({}); setFloorsByBuilding({})
    setMeasurements([]); setInspections([]); setObservationsByInspection({})
    setDocuments([]); setValuations([]); setCosts([]); setSales([]); setDashboardStats(null)
    setProjectSearch(''); setProjectStatusFilter('all'); setMobileNavOpen(false)
    setShowProjectForm(false); setShowPropertyForm(false)
    setBuildingFormPropertyId(null); setFloorFormBuildingId(null); setObservationFormInspectionId(null)
    try {
      const [nextProjects, nextProperties, nextMeasurements, nextInspections, nextDocuments, nextValuations, nextCosts, nextSales, nextDashboard] = await Promise.all([
        getProjects(user, org.id), getProperties(user, org.id), getMeasurements(user, org.id),
        getInspections(user, org.id), getDocuments(user, org.id), getValuations(user, org.id),
        getCosts(user, org.id), getSales(user, org.id), getOrganizationDashboard(user, org.id),
      ])
      const buildingPairs = await Promise.all(nextProperties.map(async (property) => [property.id, await getBuildings(user, property.id)] as const))
      const allBuildings = buildingPairs.flatMap(([, rows]) => rows)
      const floorPairs = await Promise.all(allBuildings.map(async (building) => [building.id, await getBuildingFloors(user, building.id)] as const))
      const observationPairs = await Promise.all(nextInspections.map(async (inspection) => [inspection.id, await getObservations(user, inspection.id)] as const))
      setProjects(nextProjects); setProperties(nextProperties); setMeasurements(nextMeasurements)
      setInspections(nextInspections); setDocuments(nextDocuments); setValuations(nextValuations)
      setCosts(nextCosts); setSales(nextSales); setDashboardStats(nextDashboard)
      setBuildingsByProperty(Object.fromEntries(buildingPairs)); setFloorsByBuilding(Object.fromEntries(floorPairs))
      setObservationsByInspection(Object.fromEntries(observationPairs))
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not switch organization workspace')
    } finally {
      setProfileReady(true)
    }
  }

  if (loading || (user && !profileReady)) return <div className="loading-screen"><div className="brand-mark">CE</div><span>Preparing your workspace…</span></div>

  if (!user) return <main className="auth-shell auth-shell-centered">
    <section className="auth-hero" aria-label="Civil Evaluator introduction"><div className="auth-hero-kicker"><span className="auth-hero-pulse"/> BUILT FOR BETTER EVALUATIONS</div><h1 className="auth-hero-title">Civil <span>Evaluator</span><i>.</i></h1><p className="auth-hero-copy">Plan with clarity. Evaluate with confidence.<br/>Bring every building decision into focus.</p><div className="auth-hero-rule"><span/><span/><span/></div><div className="auth-hero-caption">ENGINEERING INSIGHT · BUILT ON TRUST</div></section>
    <section className="auth-panel"><div className="auth-card"><div className="auth-brand"><img className="auth-brand-logo" src="/images/civil-evaluator-slogan.webp" alt="Your Building is in Your Own Hands" /><p className="auth-brand-tagline">YOUR REPORT. OUR RESPONSIBILTY.</p></div><h2>{mode === 'register' ? 'Create your account' : 'Welcome back'}</h2><p className="auth-subtitle">{mode === 'register' ? 'Create your local account and organization workspace.' : 'Sign in to continue to your evaluation workspace.'}</p>
      {error && <div className="alert error">{error}</div>}{notice && <div className="alert success">{notice}</div>}
      <form onSubmit={handleAuth} className="auth-form">
        {mode === 'register' && <label>Full name<input name="name" placeholder="Your full name" required minLength={2}/></label>}
         <label>Email address<input name="email" type="email" placeholder="name@company.com" autoComplete="email" required/></label>
          <label>Password<span className="password-field"><input name="password" type={showPassword ? 'text' : 'password'} placeholder="At least 8 characters" minLength={8} autoComplete={mode === 'register' ? 'new-password' : 'current-password'} required/><button type="button" className="password-toggle" onClick={() => setShowPassword((visible) => !visible)} aria-label={showPassword ? 'Hide password' : 'Show password'} aria-pressed={showPassword}><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{showPassword ? <><path d="M3 3l18 18"/><path d="M10.6 10.6a2 2 0 0 0 2.8 2.8"/><path d="M9.9 5.2A10.8 10.8 0 0 1 12 5c5.2 0 8.8 4.5 9.5 6.1a2 2 0 0 1 0 1.8 13.8 13.8 0 0 1-3 3.7"/><path d="M6.2 6.2a14 14 0 0 0-3.7 4.9 2 2 0 0 0 0 1.8C3.2 14.5 6.8 19 12 19a10.5 10.5 0 0 0 4-.8"/></> : <><path d="M2.5 12s3.4-7 9.5-7 9.5 7 9.5 7-3.4 7-9.5 7-9.5-7-9.5-7Z"/><circle cx="12" cy="12" r="3"/></>}</svg></button></span></label>
         {mode === 'register' && <label>Organization name<input name="organization_name" placeholder="Your company or organization" required minLength={2}/></label>}
         <button className="primary-button" disabled={busy}>{busy ? 'Please wait…' : mode === 'register' ? 'Create account' : 'Sign in'} <span>→</span></button>
      </form>
      <div className="auth-switch">{mode === 'register' ? 'Already have an account?' : 'New to Civil Evaluator?'} <button className="text-button" onClick={() => {setMode(mode === 'register' ? 'login' : 'register');setError('');setNotice('')}}>{mode === 'register' ? 'Sign in' : 'Create an account'}</button></div>
       <p className="security-note"><span>◈</span> Local testing account · Data stored on this device</p>
      </div><footer className="panel-footer">Terms of service <span>·</span> Privacy policy <span>·</span> Support</footer><div className="auth-voxel-slot" aria-label="Decorative animated Ghost Fibers background"><GhostFibers glowColor="#f02d55" lineColor="#a9113d" secondaryColor="#a7efc0" layers={4} twist={1.35} threads={155} fiberStyle="lines" depthOfField={0.38} glow={1.9} brightness={2.05} thickness={1.65} density={1.4} sparkle={1.05} hoverEffect="focus" intro={true} mouseInteraction={true} lightMode /></div></section>
  </main>

  if (!organizations.length || showCreateOrg) return <main className="setup-shell"><header className="topbar"><div className="brand-lockup"><span className="brand-mark">CE</span><span>Civil Evaluator</span></div><button className="text-button" onClick={logout}>Sign out</button></header><section className="setup-card"><div className="setup-icon">▦</div><p className="eyebrow">ORGANIZATION SETUP</p><h1>{organizations.length ? 'Add another organization' : 'Set up your organization'}</h1><p className="auth-subtitle">Your organization is the secure home for your team, projects and property evaluations. You will become its owner.</p>{error && <div className="alert error">{error}</div>}<form className="auth-form org-form" onSubmit={handleCreateOrganization}><label>Organization name<input name="name" placeholder="e.g. Apex Engineering Consultants" required minLength={2}/></label><label>Legal name <span className="optional">Optional</span><input name="legal_name" placeholder="Registered company name"/></label><div className="form-row"><label>Registration number<input name="registration_number" placeholder="Company registration ID"/></label><label>Work phone<input name="phone" placeholder="+977…"/></label></div><label>Organization email<input name="email" type="email" placeholder="office@company.com"/></label><label>Office address<input name="address" placeholder="City, district, country"/></label><button className="primary-button" disabled={busy}>{busy ? 'Creating…' : 'Create organization'} <span>→</span></button></form>{organizations.length > 0 && <button className="text-button back-button" onClick={() => setShowCreateOrg(false)}>Back to workspace</button>}</section></main>

  const firstName = user.full_name?.split(' ')[0] || user.email?.split('@')[0] || 'there'
  const filteredProjects = projects.filter((project) => {
    const term = projectSearch.trim().toLowerCase()
    const matchesText = !term || [project.name, project.project_code || '', project.client_name || ''].some((value) => value.toLowerCase().includes(term))
    return matchesText && (projectStatusFilter === 'all' || project.status === projectStatusFilter)
  })
   const canManageProjects = ['owner', 'admin', 'project_manager'].includes(selectedOrg?.role || '')
    return <div className="app-shell"><aside className={`sidebar ${mobileNavOpen ? 'sidebar-open' : ''}`} aria-label="Workspace sidebar"><div className="brand-lockup"><span className="brand-mark">CE</span><span>Civil Evaluator</span></div><div className="workspace-label">WORKSPACE</div><div className="org-switcher"><span className="org-avatar">{selectedOrg?.name.slice(0,1).toUpperCase()}</span><span className="org-name"><select className="org-select" aria-label="Switch organization" value={selectedOrg?.id || ''} disabled={!profileReady || busy} onChange={(event) => { const org = organizations.find((item) => item.id === Number(event.target.value)); if (org) void handleSwitchOrganization(org) }}>{organizations.map((org) => <option key={org.id} value={org.id}>{org.name}</option>)}</select><small>{selectedOrg?.role} account</small></span></div><nav className="side-nav" aria-label="Main navigation"><span className="nav-caption">OVERVIEW</span><button type="button" className={`nav-link ${activePage === 'dashboard' ? 'active' : ''}`} aria-current={activePage === 'dashboard' ? 'page' : undefined} onClick={() => {setActivePage('dashboard');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">◫</span><span className="nav-text">Dashboard</span></button><span className="nav-caption">TOOLS</span><button type="button" className={`nav-link ${activePage === 'site-map' ? 'active' : ''}`} aria-current={activePage === 'site-map' ? 'page' : undefined} onClick={() => {setActivePage('site-map');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">⌖</span><span className="nav-text">Site Map & Area</span></button><button type="button" className={`nav-link ${activePage === 'calculations' ? 'active' : ''}`} aria-current={activePage === 'calculations' ? 'page' : undefined} onClick={() => {setActivePage('calculations');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">∑</span><span className="nav-text">Calculations</span></button><button type="button" className={`nav-link ${activePage === 'rate-analysis' ? 'active' : ''}`} aria-current={activePage === 'rate-analysis' ? 'page' : undefined} onClick={() => {setActivePage('rate-analysis');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">▤</span><span className="nav-text">Rate Analysis</span></button><span className="nav-caption">MANAGEMENT</span>{managementNavigation.map(({page,title,icon}) => <button type="button" key={title} className={`nav-link ${activePage === page ? 'active' : ''}`} aria-current={activePage === page ? 'page' : undefined} onClick={() => {setActivePage(page);setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">{icon}</span><span className="nav-text">{title}</span></button>)}<span className="nav-caption">WORKSPACE</span><button type="button" className={`nav-link ${activePage === 'team' ? 'active' : ''}`} aria-current={activePage === 'team' ? 'page' : undefined} onClick={() => {setActivePage('team');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">♙</span><span className="nav-text">Team & members</span></button><button type="button" className={`nav-link ${activePage === 'settings' ? 'active' : ''}`} aria-current={activePage === 'settings' ? 'page' : undefined} onClick={() => {setActivePage('settings');setMobileNavOpen(false)}}><span className="nav-icon" aria-hidden="true">⚙</span><span className="nav-text">Settings</span></button></nav><div className="sidebar-bottom"><div className="help-card"><span className="help-icon">?</span><strong>Need a hand?</strong><p>Explore the workspace or contact support.</p><a href="mailto:support@civilevaluator.com">Get support →</a></div><button type="button" className="user-menu" onClick={logout}><span className="user-avatar">{firstName.slice(0,1).toUpperCase()}</span><span className="user-details">{user.full_name || user.email}<small>Sign out</small></span><span aria-hidden="true">↗</span></button></div></aside>
    {mobileNavOpen && <button className="mobile-nav-backdrop" aria-label="Close navigation" onClick={() => setMobileNavOpen(false)} />}
     <main className="main-area"><header className="main-header"><div className="header-title-wrap"><button className="mobile-menu-button" aria-label="Open navigation" aria-expanded={mobileNavOpen} onClick={() => setMobileNavOpen((open) => !open)}>☰</button><div><span className="breadcrumb">Workspace <b>/</b> Overview</span><h2>{({dashboard:'Dashboard','site-map':'Site Map & Area',calculations:'Calculations','rate-analysis':'Rate Analysis',projects:'Projects',properties:'Properties & Buildings',measurements:'Measurements',inspections:'Inspections',documents:'Documents',valuation:'Valuation',finance:'Financial Records',reports:'Reports',team:'Team & Members',settings:'Settings'} as Record<string,string>)[activePage] || 'Workspace'}</h2></div></div><div className="header-actions"><span className="today-label">YOUR EVALUATION WORKSPACE</span><button className="icon-button" title="Notifications" aria-label="Notifications">♧</button><span className="user-avatar small">{firstName.slice(0,1).toUpperCase()}</span></div></header>{activePage === 'dashboard' && <><section className="welcome-row"><div><p className="eyebrow">{selectedOrg?.name.toUpperCase()}</p><SplitText text={`Good morning, ${firstName}`} tag="h1" className="dashboard-title-animation" textAlign="left" splitType="words" effect="rise" trigger="load" duration={0.7} delay={35}/><p>Here’s what’s happening across your organization.</p></div><button className="outline-button" onClick={() => setShowCreateOrg(true)}>＋ Add organization</button></section>
     <section className="dashboard-time-finance" aria-label="Current time and finance overview"><article className="dashboard-clock"><span className="dashboard-label">LOCAL WORKSPACE TIME</span><strong>{currentTime.toLocaleTimeString('en-NP',{hour:'2-digit',minute:'2-digit'})}</strong><span>{currentTime.toLocaleDateString('en-NP',{weekday:'long',day:'numeric',month:'long',year:'numeric'})}</span></article><div className="dashboard-finance-grid"><article><span>Recorded costs · NPR</span><strong>NPR {costs.filter(item=>item.currency==='NPR').reduce((sum,item)=>sum+Number(item.amount||0),0).toLocaleString('en-NP',{maximumFractionDigits:0})}</strong></article><article><span>Completed sales</span><strong>{sales.filter((item)=>item.status==='completed').length}</strong></article><article><span>Valuations recorded</span><strong>{valuations.length}</strong></article><article><span>Documents stored</span><strong>{documents.length}</strong></article></div></section>
     <section className="metric-grid"><Metric label="Projects" value={String(dashboardStats?.projects ?? projects.length)} note={`${projects.filter((project) => project.status === 'active').length} currently active`} icon="▤"/><Metric label="Properties registered" value={String(dashboardStats?.properties ?? properties.length)} note="Land and property records" icon="⌂"/><Metric label="Buildings" value={String(dashboardStats?.buildings ?? Object.values(buildingsByProperty).reduce((sum, rows) => sum + rows.length, 0))} note="Across registered properties" icon="◎"/><Metric label="Evaluation reports" value={String(dashboardStats?.reports ?? 0)} note="Draft, generated and issued" icon="▧"/></section>
     <section className="dashboard-quick-actions"><div><p className="eyebrow">QUICK ACCESS</p><h2>Continue your work</h2></div><div className="quick-action-list"><button onClick={()=>setActivePage('calculations')}>Open calculators <span>→</span></button><button onClick={()=>setActivePage('projects')}>Manage projects <span>→</span></button><button onClick={()=>setActivePage('measurements')}>Record measurement <span>→</span></button><button onClick={()=>setActivePage('reports')}>View reports <span>→</span></button></div></section></>}
       {activePage === 'site-map' && <Suspense fallback={<div className="loading-screen">Loading site map…</div>}><SiteMapWorkspace /></Suspense>}
       {activePage === 'calculations' && selectedOrg && <CalculationWorkspace user={user} organization={selectedOrg} projects={projects}/>}
      {activePage === 'rate-analysis' && selectedOrg && <RateAnalysisWorkspace user={user} organization={selectedOrg} projects={projects}/>}
{activePage === 'projects' && <section className="projects-panel projects-workspace" id="projects"><div className="section-heading project-heading"><div><p className="eyebrow">DELIVERY TRACKING</p><h2>Projects</h2><p>Manage your organization’s property evaluation assignments.</p></div><button className="primary-button compact" onClick={() => {setShowProjectForm((value) => !value);setError('')}}>{showProjectForm ? 'Cancel' : '＋ New project'}</button></div>
       <div className="workspace-stat-strip" aria-label="Project summary"><article><span>Total projects</span><strong>{projects.length}</strong><small>All assignments</small></article><article><span>Active</span><strong>{projects.filter((project) => project.status === 'active').length}</strong><small>In progress</small></article><article><span>Planning</span><strong>{projects.filter((project) => project.status === 'planning').length}</strong><small>Not yet started</small></article><article><span>Completed</span><strong>{projects.filter((project) => project.status === 'completed').length}</strong><small>Finished work</small></article></div>
       {error && <div className="alert error">{error}</div>}
      {showProjectForm && <form className="project-form project-entry-form" onSubmit={handleCreateProject}><div className="workspace-form-heading"><span>NEW ASSIGNMENT</span><h3>Project details</h3><p>Set the assignment scope, client contact and expected delivery dates.</p></div><label>Project name<input name="name" placeholder="e.g. Sunrise Residency Valuation" required minLength={2}/></label><div className="form-row"><label>Project code<input name="project_code" placeholder="CE-2026-001"/></label><label>Status<select name="status" defaultValue="planning"><option value="planning">Planning</option><option value="active">Active</option><option value="on_hold">On hold</option><option value="completed">Completed</option></select></label></div><label>Project description<textarea name="description" rows={2} placeholder="Scope and details of the assignment"/></label><label>Client name<input name="client_name" placeholder="Client or organization"/></label><div className="form-row"><label>Client email<input name="client_email" type="email" placeholder="client@example.com"/></label><label>Client phone<input name="client_phone" placeholder="+977…"/></label></div><div className="form-row"><label>Start date<input name="start_date" type="date"/></label><label>End date<input name="end_date" type="date"/></label></div><button className="primary-button" disabled={busy}>{busy ? 'Saving…' : 'Create project'} <span>→</span></button></form>}
      {!!projects.length && <div className="project-toolbar"><input aria-label="Search projects" value={projectSearch} onChange={(event) => setProjectSearch(event.target.value)} placeholder="Search project, code or client"/><select aria-label="Filter projects by status" value={projectStatusFilter} onChange={(event) => setProjectStatusFilter(event.target.value)}><option value="all">All statuses</option><option value="planning">Planning</option><option value="active">Active</option><option value="on_hold">On hold</option><option value="completed">Completed</option></select></div>}
      {!projects.length && !showProjectForm ? <div className="empty-projects"><span>▤</span><strong>No projects yet</strong><p>Create your first project to begin organizing property evaluations.</p></div> : !filteredProjects.length ? <div className="empty-projects"><strong>No matching projects</strong><p>Change the search term or status filter.</p></div> : <div className="project-list">{filteredProjects.map((project) => <article className="project-row" key={project.id}><div className="project-avatar">{project.name.slice(0,1).toUpperCase()}</div><div className="project-main"><strong>{project.name}</strong><small>{project.project_code || `Project #${project.id}`} {project.client_name ? `· ${project.client_name}` : ''}</small></div><span className={`status-pill status-${project.status}`}>{project.status.replace('_',' ')}</span><span className="project-date">{project.start_date || 'No start date'}</span>{canManageProjects && <button className="text-button" disabled={busy} onClick={() => handleArchiveProject(project)}>Archive</button>}</article>)}</div>}
    </section>}
        {activePage === 'properties' && <section className="projects-panel property-panel properties-workspace"><div className="section-heading project-heading"><div><p className="eyebrow">LAND & ASSET REGISTER</p><h2>Properties & Buildings</h2><p>Capture land details, location, building characteristics and floor-wise areas.</p></div><button className="primary-button compact" disabled={!projects.length} onClick={() => {setShowPropertyForm((value) => !value);setError('')}}>{showPropertyForm ? 'Cancel' : '＋ Add property'}</button></div>
      <div className="workspace-stat-strip" aria-label="Property register summary"><article><span>Registered properties</span><strong>{properties.length}</strong><small>Land and assets</small></article><article><span>Buildings</span><strong>{Object.values(buildingsByProperty).reduce((sum, rows) => sum + rows.length, 0)}</strong><small>Across all properties</small></article><article><span>With area details</span><strong>{properties.filter((property) => Number(property.area) > 0).length}</strong><small>Area recorded</small></article><article><span>With location</span><strong>{properties.filter((property) => Boolean(property.address || property.location?.district || property.location?.municipality)).length}</strong><small>Location recorded</small></article></div>{showPropertyForm && <form className="project-form property-entry-form" onSubmit={handleCreateProperty}><div className="workspace-form-heading"><span>NEW ASSET RECORD</span><h3>Property information</h3><p>Start with the project and property identity, then add parcel and location details.</p></div><div className="form-row"><label>Project<select name="project_id" required defaultValue=""><option value="" disabled>Select project</option>{projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label><label>Property name<input name="name" placeholder="e.g. Plot 18 - Residential Land" required minLength={2}/></label></div><div className="form-row"><label>Property code<input name="property_code" placeholder="PROP-001"/></label><label>Property type<select name="property_type" defaultValue="land"><option value="land">Land</option><option value="residential">Residential</option><option value="commercial">Commercial</option><option value="industrial">Industrial</option><option value="mixed_use">Mixed use</option><option value="other">Other</option></select></label></div><div className="form-row"><label>Ownership status<input name="ownership_status" placeholder="e.g. Private ownership"/></label><label>Land use<input name="land_use" placeholder="e.g. Residential"/></label></div><div className="form-row"><label>Plot area<input name="area" type="number" min="0.01" step="0.01" placeholder="Area"/></label><label>Area unit<select name="area_unit" defaultValue="sqft"><option value="sqft">Square feet</option><option value="sqm">Square metres</option><option value="ropani">Ropani</option><option value="aana">Aana</option><option value="kattha">Kattha</option><option value="dhur">Dhur</option></select></label></div><label>Street address<input name="address" placeholder="Street, locality"/></label><div className="form-row"><label>Province<input name="province" placeholder="Bagmati"/></label><label>District<input name="district" placeholder="Kathmandu"/></label></div><div className="form-row"><label>Municipality<input name="municipality" placeholder="Municipality / Metropolitan City"/></label><label>Ward<input name="ward" placeholder="Ward no."/></label></div><div className="form-row"><label>Tole / locality<input name="tole" placeholder="Locality"/></label><label>Parcel / Kitta number<input name="parcel_number" placeholder="Kitta number"/></label></div><div className="form-row"><label>Latitude<input name="latitude" type="number" step="0.0000001" placeholder="27.7000000"/></label><label>Longitude<input name="longitude" type="number" step="0.0000001" placeholder="85.3330000"/></label></div><button className="primary-button" disabled={busy}>{busy ? 'Saving…' : 'Save property'} <span>→</span></button></form>}
      {!properties.length && !showPropertyForm ? <div className="empty-projects"><span>⌂</span><strong>No properties registered</strong><p>Add a property to begin recording land and building information.</p></div> : <div className="property-list">{properties.map((property) => <article className="property-card" key={property.id}><div className="property-card-head"><div className="project-avatar">⌂</div><div className="project-main"><strong>{property.name}</strong><small>{property.property_code || `Property #${property.id}`} · {property.property_type.replace('_',' ')}</small></div><span className="property-area">{property.area ? `${property.area} ${property.area_unit || ''}` : 'Area not entered'}</span><button className="outline-button small-action" onClick={() => {setBuildingFormPropertyId(buildingFormPropertyId === property.id ? null : property.id);setError('')}}>＋ Building</button></div><div className="property-meta">{[property.location?.district,property.location?.municipality,property.location?.ward ? `Ward ${property.location.ward}` : null,property.location?.parcel_number ? `Kitta ${property.location.parcel_number}` : null].filter(Boolean).join(' · ') || property.address || 'Location details not added'}</div>
        {buildingFormPropertyId === property.id && <form className="project-form nested-form" onSubmit={(event) => handleCreateBuilding(event, property.id)}><label>Building name<input name="name" placeholder="Main building" required minLength={2}/></label><div className="form-row"><label>Building type<input name="building_type" placeholder="RCC framed / load bearing"/></label><label>Usage<input name="usage" placeholder="Residential / commercial"/></label></div><div className="form-row"><label>Construction year<input name="construction_year" type="number" min="1800" max="2100" placeholder="2018"/></label><label>Structure type<input name="structure_type" placeholder="RCC / steel / timber"/></label></div><div className="form-row"><label>Foundation material<input name="foundation_material" placeholder="RCC"/></label><label>Roof material<input name="roof_material" placeholder="RCC slab / CGI"/></label></div><div className="form-row"><label>Wall material<input name="wall_material" placeholder="Brick / block"/></label><label>Condition<select name="condition" defaultValue=""><option value="">Not assessed</option><option value="excellent">Excellent</option><option value="good">Good</option><option value="fair">Fair</option><option value="poor">Poor</option><option value="critical">Critical</option></select></label></div><button className="primary-button" disabled={busy}>{busy ? 'Saving…' : 'Save building'} <span>→</span></button></form>}
        {(buildingsByProperty[property.id] || []).map((building) => <div className="building-card" key={building.id}><div className="building-head"><div><strong>{building.name}</strong><small>{building.building_type || 'Building'} · {building.construction_year || 'Year unknown'} · {building.structure_type || 'Structure not specified'}</small></div><button className="text-button" onClick={() => setFloorFormBuildingId(floorFormBuildingId === building.id ? null : building.id)}>＋ Add floor</button></div>{floorFormBuildingId === building.id && <form className="floor-form" onSubmit={(event) => handleCreateFloor(event, building.id)}><div className="form-row"><label>Floor label<input name="floor_label" placeholder="Ground Floor" required/></label><label>Floor number<input name="floor_number" type="number" min="-2" max="200" defaultValue="0" required/></label></div><div className="form-row"><label>Floor area<input name="floor_area" type="number" min="0.01" step="0.01" placeholder="950"/></label><label>Unit<select name="area_unit" defaultValue="sqft"><option value="sqft">Sq.ft</option><option value="sqm">Sq.m</option></select></label></div><label>Floor use<input name="use_type" placeholder="Residential / office / parking"/></label><button className="primary-button compact" disabled={busy}>{busy ? 'Saving…' : 'Save floor'}</button></form>}{(floorsByBuilding[building.id] || []).map((floor) => <div className="floor-row" key={floor.id}><span>{floor.floor_label}</span><small>{floor.use_type || 'Use not specified'}</small><strong>{floor.floor_area ? `${floor.floor_area} ${floor.area_unit || ''}` : '—'}</strong></div>)}</div>)}
      </article>)}</div>}
</section>}
      {activePage === 'measurements' && <section className="projects-panel measurement-panel measurements-workspace"><div className="section-heading project-heading"><div><p className="eyebrow">ENGINEERING CALCULATIONS</p><h2>Measurement calculator</h2><p>Calculate common site dimensions and save the result against a property or building.</p></div><span className="module-count">{measurements.length} SAVED</span></div>
      <div className="workspace-stat-strip measurement-stat-strip" aria-label="Measurement summary"><article><span>Saved calculations</span><strong>{measurements.length}</strong><small>Stored measurements</small></article><article><span>Properties covered</span><strong>{new Set(measurements.map((measurement) => measurement.property_id)).size}</strong><small>With measurements</small></article><article><span>Calculation types</span><strong>{new Set(measurements.map((measurement) => measurement.calculation_type)).size}</strong><small>Methods used</small></article></div><form className="project-form measurement-entry-form" onSubmit={handleCreateMeasurement}><div className="workspace-form-heading"><span>NEW CALCULATION</span><h3>Measurement details</h3><p>Select the asset, choose a formula and enter dimensions in a consistent unit.</p></div><label>Measurement title<input name="title" placeholder="e.g. Ground floor slab area" required minLength={2}/></label><div className="form-row"><label>Property<select name="property_id" required defaultValue=""><option value="" disabled>Select property</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></label><label>Building (optional)<select name="building_id" defaultValue=""><option value="">Property level</option>{Object.entries(buildingsByProperty).flatMap(([propertyId, rows]) => rows.map((building) => <option key={building.id} value={building.id}>{properties.find((property) => property.id === Number(propertyId))?.name} — {building.name}</option>))}</select></label></div><div className="form-row"><label>Calculation type<select name="calculation_type" defaultValue="rectangle_area"><option value="length">Length × quantity</option><option value="rectangle_area">Rectangle area</option><option value="triangle_area">Triangle area</option><option value="circle_area">Circle area</option><option value="trapezoid_area">Trapezoid area</option><option value="rectangular_volume">Rectangular volume</option><option value="rectangle_perimeter">Rectangle perimeter</option><option value="circle_circumference">Circle circumference</option></select></label><label>Result unit<input name="unit" placeholder="sqft / sqm / cuft / m" defaultValue="sqft" required/></label></div><p className="dimension-caption">Enter the dimensions required for the selected formula. All values must use the same base unit.</p><div className="dimension-grid">{[['length','Length'],['width','Width'],['height','Height'],['base','Base'],['radius','Radius'],['parallel_a','Parallel side A'],['parallel_b','Parallel side B'],['quantity','Quantity']].map(([name,label]) => <label key={name}>{label}<input name={name} type="number" min="0.000001" step="0.000001" placeholder="0.00"/></label>)}</div><label>Notes<input name="notes" placeholder="Optional calculation notes"/></label><button className="primary-button" disabled={busy || !properties.length}>{busy ? 'Calculating…' : 'Calculate & save measurement'} <span>→</span></button></form>
      {!measurements.length ? <div className="empty-projects"><span>⌁</span><strong>No saved measurements</strong><p>Your calculated measurements will appear here.</p></div> : <div className="measurement-list">{measurements.map((measurement) => <article className="measurement-row" key={measurement.id}><div className="project-avatar">⌁</div><div className="project-main"><strong>{measurement.title}</strong><small>{measurement.calculation_type.replaceAll('_',' ')} · {properties.find((property) => property.id === measurement.property_id)?.name || ('Property #' + measurement.property_id)}</small></div><span className="measurement-result">{Number(measurement.result).toLocaleString(undefined,{maximumFractionDigits:3})} <small>{measurement.unit}</small></span></article>)}</div>}
    </section>}
     {activePage === 'inspections' && <section className="projects-panel inspection-panel inspections-workspace"><div className="section-heading project-heading"><div><p className="eyebrow">SITE CONDITION RECORDS</p><h2>Building inspections</h2><p>Record inspection visits, overall condition and detailed defect observations.</p></div><span className="module-count">{inspections.length} INSPECTIONS</span></div><div className="workspace-stat-strip"><article><span>Total inspections</span><strong>{inspections.length}</strong><small>Site visits recorded</small></article><article><span>Completed</span><strong>{inspections.filter((item) => item.status === 'completed' || item.status === 'reviewed').length}</strong><small>Finished inspections</small></article><article><span>In progress</span><strong>{inspections.filter((item) => item.status === 'in_progress').length}</strong><small>Currently underway</small></article><article><span>Observations</span><strong>{Object.values(observationsByInspection).reduce((sum, rows) => sum + rows.length, 0)}</strong><small>Recorded findings</small></article></div>
      <form className="project-form" onSubmit={handleCreateInspection}><div className="form-row"><label>Property<select name="property_id" required defaultValue=""><option value="" disabled>Select property</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></label><label>Building (optional)<select name="building_id" defaultValue=""><option value="">Property level</option>{Object.entries(buildingsByProperty).flatMap(([propertyId, rows]) => rows.map((building) => <option key={building.id} value={building.id}>{properties.find((property) => property.id === Number(propertyId))?.name} — {building.name}</option>))}</select></label></div><div className="form-row"><label>Inspection date<input name="inspection_date" type="date" defaultValue={new Date().toISOString().slice(0,10)} required/></label><label>Workflow status<select name="status" defaultValue="draft"><option value="draft">Draft</option><option value="in_progress">In progress</option><option value="completed">Completed</option><option value="reviewed">Reviewed</option></select></label></div><label>Overall condition<select name="overall_condition" defaultValue=""><option value="">Not rated</option><option value="excellent">Excellent</option><option value="good">Good</option><option value="fair">Fair</option><option value="poor">Poor</option><option value="critical">Critical</option></select></label><label>Inspection summary<textarea name="summary" rows={2} placeholder="General condition, scope and key findings"/></label><button className="primary-button" disabled={busy || !properties.length}>{busy ? 'Saving…' : 'Create inspection'} <span>→</span></button></form>
      {!inspections.length ? <div className="empty-projects"><span>◎</span><strong>No inspections recorded</strong><p>Create an inspection to begin documenting building conditions.</p></div> : <div className="inspection-list">{inspections.map((inspection) => <article className="inspection-card" key={inspection.id}><div className="inspection-head"><div className="project-avatar">◎</div><div className="project-main"><strong>{properties.find((property) => property.id === inspection.property_id)?.name || ('Property #' + inspection.property_id)}</strong><small>{inspection.inspection_date} · {inspection.overall_condition || 'Condition not rated'}</small></div><span className="status-pill">{inspection.status.replace('_',' ')}</span><button className="text-button" onClick={() => setObservationFormInspectionId(observationFormInspectionId === inspection.id ? null : inspection.id)}>＋ Observation</button></div>{observationFormInspectionId === inspection.id && <form className="floor-form" onSubmit={(event) => handleCreateObservation(event, inspection.id)}><div className="form-row"><label>Building component<input name="component" placeholder="External wall / roof / beam" required/></label><label>Defect type<input name="defect_type" placeholder="Crack / dampness / corrosion" required/></label></div><div className="form-row"><label>Severity<select name="severity" defaultValue="moderate"><option value="low">Low</option><option value="moderate">Moderate</option><option value="high">High</option><option value="critical">Critical</option></select></label><label>Location reference<input name="location_reference" placeholder="North wall / Room 203"/></label></div><label>Description<textarea name="description" rows={2} required placeholder="Describe the observed condition or defect"/></label><label>Recommendation<textarea name="recommendation" rows={2} placeholder="Recommended action"/></label><button className="primary-button compact" disabled={busy}>{busy ? 'Saving…' : 'Save observation'}</button></form>}{(observationsByInspection[inspection.id] || []).map((observation) => <div className="observation-row" key={observation.id}><span className={'severity-dot severity-' + observation.severity}></span><div><strong>{observation.component} · {observation.defect_type}</strong><small>{observation.description}</small></div><span className="severity-label">{observation.severity}</span></div>)}</article>)}</div>}
    </section>}
     {activePage === 'documents' && <section className="projects-panel document-panel"><div className="section-heading project-heading"><div><p className="eyebrow">SECURE FILE LIBRARY</p><h2>Documents & scans</h2><p>Store title documents, drawings, inspection photos and PDF files in private organization storage.</p></div><span className="module-count">{documents.length} FILES</span></div>
      <form className="project-form" onSubmit={handleUploadDocument}><div className="form-row"><label>Document type<select name="document_type" defaultValue="general"><option value="general">General document</option><option value="title_deed">Title deed / ownership</option><option value="site_plan">Site plan / drawing</option><option value="inspection_photo">Inspection photo</option><option value="valuation_evidence">Valuation evidence</option><option value="report">Report</option></select></label><label>Link to property (optional)<select name="property_id" defaultValue=""><option value="">Organization-level document</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></label></div><label>Choose PDF or image<input name="file" type="file" accept="application/pdf,image/jpeg,image/png,image/webp" required/></label><p className="dimension-caption">Accepted formats: PDF, JPG, PNG, WebP. Maximum file size: 20 MB.</p><button className="primary-button" disabled={busy}>{busy ? 'Uploading…' : 'Upload document securely'} <span>↑</span></button></form>
      {!documents.length ? <div className="empty-projects"><span>▧</span><strong>No documents uploaded</strong><p>Uploaded files will be stored privately and listed here.</p></div> : <div className="document-list">{documents.map((document) => <article className="document-row" key={document.id}><span className="document-icon">{document.mime_type === 'application/pdf' ? 'PDF' : 'IMG'}</span><div className="project-main"><strong>{document.original_name}</strong><small>{document.document_type.replaceAll('_',' ')} · {(document.size_bytes / 1024 / 1024).toFixed(2)} MB</small></div><button className="text-button" onClick={() => openDocument(document.id)}>Open securely ↗</button></article>)}</div>}
    </section>}
      {activePage === 'valuation' && <section className="projects-panel valuation-panel"><div className="section-heading project-heading"><div><p className="eyebrow">PROPERTY VALUE ASSESSMENT</p><h2>Valuation workspace</h2><p>Calculate land and depreciated building value using your organization’s approved rates.</p></div><span className="module-count">{valuations.length} VALUATIONS</span></div>
      <div className="valuation-note">Rates and depreciation are user-configured inputs. Confirm the applicable valuation method and rates before issuing a professional valuation.</div>
      <form className="project-form" onSubmit={handleCreateValuation}><div className="form-row"><label>Property<select name="property_id" required defaultValue=""><option value="" disabled>Select property</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name} · {property.area_unit || 'unit not set'}</option>)}</select></label><label>Valuation date<input name="valuation_date" type="date" defaultValue={new Date().toISOString().slice(0,10)} required/></label></div><label>Valuation method<input name="method" defaultValue="Area-rate and age-based depreciation" required/></label><div className="form-row"><label>Land rate<input name="land_rate" type="number" min="0" step="0.0001" placeholder="Rate per unit" required/></label><label>Land rate unit<select name="land_rate_unit" defaultValue="sqft"><option value="sqft">sqft</option><option value="sqm">sqm</option><option value="ropani">ropani</option><option value="aana">aana</option><option value="kattha">kattha</option><option value="dhur">dhur</option></select></label></div><div className="form-row"><label>Building replacement rate<input name="building_rate" type="number" min="0" step="0.0001" placeholder="Rate per floor area unit" required/></label><label>Building rate unit<select name="building_rate_unit" defaultValue="sqft"><option value="sqft">sqft</option><option value="sqm">sqm</option></select></label></div><div className="form-row"><label>Annual depreciation (%)<input name="annual_depreciation_percent" type="number" min="0" max="100" step="0.001" defaultValue="1.5" required/></label><label>Maximum depreciation (%)<input name="max_depreciation_percent" type="number" min="0" max="100" step="0.001" defaultValue="80" required/></label></div><label>Currency<input name="currency" defaultValue="NPR" required maxLength={8}/></label><button className="primary-button" disabled={busy || !properties.length}>{busy ? 'Calculating…' : 'Calculate & save valuation'} <span>→</span></button></form>
      {!valuations.length ? <div className="empty-projects"><span>◷</span><strong>No valuations saved</strong><p>Saved valuation summaries will appear here.</p></div> : <div className="finance-list">{valuations.map((valuation) => <article className="finance-row" key={valuation.id}><div className="project-main"><strong>{properties.find((property) => property.id === valuation.property_id)?.name || ('Property #' + valuation.property_id)}</strong><small>{valuation.valuation_date} · {valuation.method}</small></div><div className="finance-value"><strong>{Number(valuation.total_value).toLocaleString()} {valuation.currency}</strong><small>Land {Number(valuation.land_value).toLocaleString()} · Building {Number(valuation.building_value).toLocaleString()}</small></div></article>)}</div>}
    </section>}
     {activePage === 'finance' && <section className="projects-panel finance-panel"><div className="section-heading project-heading"><div><p className="eyebrow">COST, PROFIT & SALE TRACKING</p><h2>Financial records</h2><p>Track property-related costs and record sale outcomes.</p></div><span className="module-count">{costs.length} COSTS · {sales.length} SALES</span></div>
      <div className="finance-forms"><form className="project-form" onSubmit={handleCreateCost}><h3>Record a cost</h3><label>Cost category<input name="category" placeholder="Survey / legal / construction" required/></label><label>Property (optional)<select name="property_id" defaultValue=""><option value="">Organization-level cost</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></label><div className="form-row"><label>Amount<input name="amount" type="number" min="0.01" step="0.01" required/></label><label>Currency<input name="currency" defaultValue="NPR" required/></label></div><label>Date<input name="cost_date" type="date" defaultValue={new Date().toISOString().slice(0,10)} required/></label><label>Description<input name="description" placeholder="Optional notes"/></label><button className="primary-button compact" disabled={busy}>Save cost</button></form>
      <form className="project-form" onSubmit={handleCreateSale}><h3>Record a sale</h3><label>Property<select name="property_id" required defaultValue=""><option value="" disabled>Select property</option>{properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}</select></label><label>Sale date<input name="sale_date" type="date" defaultValue={new Date().toISOString().slice(0,10)} required/></label><div className="form-row"><label>Asking price<input name="asking_price" type="number" min="0" step="0.01"/></label><label>Sale price<input name="sale_price" type="number" min="0.01" step="0.01" required/></label></div><div className="form-row"><label>Acquisition cost<input name="acquisition_cost" type="number" min="0" step="0.01" defaultValue="0"/></label><label>Transaction cost<input name="transaction_cost" type="number" min="0" step="0.01" defaultValue="0"/></label></div><div className="form-row"><label>Currency<input name="currency" defaultValue="NPR" required/></label><label>Status<select name="status" defaultValue="completed"><option value="draft">Draft</option><option value="under_offer">Under offer</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></select></label></div><button className="primary-button compact" disabled={busy}>Save sale</button></form></div>
      <div className="finance-list">{costs.map((cost) => <article className="finance-row" key={'cost-'+cost.id}><div className="project-main"><strong>{cost.category}</strong><small>{cost.cost_date} · {cost.description || 'Cost record'}</small></div><span className="finance-value">{Number(cost.amount).toLocaleString()} {cost.currency}</span></article>)}{sales.map((sale) => <article className="finance-row" key={'sale-'+sale.id}><div className="project-main"><strong>{properties.find((property) => property.id === sale.property_id)?.name || ('Property #' + sale.property_id)} · Sale</strong><small>{sale.sale_date} · {sale.status}</small></div><div className="finance-value"><strong>{Number(sale.profit_loss).toLocaleString()} {sale.currency}</strong><small>Profit / loss</small></div></article>)}</div>
    </section>}
     {activePage === 'team' && selectedOrg && <TeamMembersPanel user={user} organization={selectedOrg} />}
    {activePage === 'reports' && selectedOrg && <ReportsPanel user={user} organization={selectedOrg} properties={properties} valuations={valuations} />}
    {activePage === 'settings' && selectedOrg && <SettingsPanel user={user} organization={selectedOrg} onOrganizationUpdated={(updated) => { setSelectedOrg(updated); setOrganizations((rows) => rows.map((row) => row.id === updated.id ? updated : row)) }} />}
    {activePage === 'dashboard' && <><section className="section-heading"><div><p className="eyebrow">YOUR WORKSPACE</p><h2>Management modules</h2><p>Everything your team needs to evaluate and manage property.</p></div><span className="module-count">08 MODULES</span></section><section className="module-grid" id="modules">{modules.map(([title, description, , page], index) => <SpotlightCard key={title} className="module-card-spotlight" theme="light" spotlightColor="var(--ce-secondary)" intensity={0.22} borderGlow={0.28} smoothing={0.22} flare={false}><button type="button" className="module-card module-card-action" onClick={() => setActivePage(page)}><div className="module-card-top"><span className="module-icon">{['▤','⌖','⌂','⌁','◎','▧','◷','▥'][index]}</span><span className="module-arrow">↗</span></div><h3>{title}</h3><p>{description}</p><span className="coming-soon">Open workspace →</span></button></SpotlightCard>)}</section></>}
    <footer className="dashboard-footer"><span>© 2026 Civil Evaluator</span><span>Built for better property decisions.</span></footer></main></div>
}

function Metric({ label, value, note, icon }: { label: string; value: string; note: string; icon: string }) {
  return <article className="metric-card"><div className="metric-top"><span>{label}</span><span className="metric-icon">{icon}</span></div><strong>{value}</strong><small>{note}</small></article>
}

export default App