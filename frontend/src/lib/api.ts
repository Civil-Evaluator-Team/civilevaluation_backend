import type { User } from 'firebase/auth'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1'

export type Organization = {
  id: number
  name: string
  legal_name: string | null
  registration_number: string | null
  email: string | null
  phone: string | null
  address: string | null
  role: string
}

export type UserProfile = { id: number; full_name: string; email: string; phone: string | null; photo_url: string | null }
export const updateUserProfile = (user: User, data: { full_name?: string; phone?: string }) =>
  request<UserProfile>(user, '/auth/me', { method: 'PATCH', body: JSON.stringify(data) })
export const updateOrganizationSettings = (user: User, organizationId: number, data: {
  name?: string; legal_name?: string; registration_number?: string; email?: string; phone?: string; address?: string
}) => request<Organization>(user, `/organizations/${organizationId}`, { method: 'PATCH', body: JSON.stringify(data) })

export type OrganizationDashboard = {
  organization_id: number; projects: number; properties: number; buildings: number;
  inspections: number; valuations: number; reports: number
}
export const getOrganizationDashboard = (user: User, organizationId: number) =>
  request<OrganizationDashboard>(user, `/organizations/${organizationId}/dashboard`)

export const getValuations = (user: User, organizationId: number) => request<Valuation[]>(user, `/organizations/${organizationId}/valuations`)
export const createValuation = (user: User, organizationId: number, propertyId: number, data: {
  valuation_date: string; method: string; land_rate: string; land_rate_unit: string; building_rate: string;
  building_rate_unit: string; annual_depreciation_percent: string; max_depreciation_percent: string; currency: string
}) => request<Valuation>(user, `/organizations/${organizationId}/properties/${propertyId}/valuations`, { method: 'POST', body: JSON.stringify(data) })
export const getCosts = (user: User, organizationId: number) => request<CostRecord[]>(user, `/organizations/${organizationId}/costs`)
export const createCost = (user: User, organizationId: number, data: {
  project_id?: number; property_id?: number; category: string; amount: string; currency: string; cost_date: string; description?: string
}) => request<CostRecord>(user, `/organizations/${organizationId}/costs`, { method: 'POST', body: JSON.stringify(data) })
export const getSales = (user: User, organizationId: number) => request<SaleRecord[]>(user, `/organizations/${organizationId}/sales`)
export const createSale = (user: User, organizationId: number, data: {
  property_id: number; sale_date: string; asking_price?: string; sale_price: string; acquisition_cost: string;
  transaction_cost: string; currency: string; status: string; notes?: string
}) => request<SaleRecord>(user, `/organizations/${organizationId}/sales`, { method: 'POST', body: JSON.stringify(data) })
export type Valuation = {
  id: number; organization_id: number; property_id: number; valuation_date: string; method: string; status: string;
  land_value: string; building_value: string; total_value: string; currency: string;
  annual_depreciation_percent: string; max_depreciation_percent: string; prepared_by: number
}
export type CostRecord = {
  id: number; organization_id: number; project_id: number | null; property_id: number | null;
  category: string; amount: string; currency: string; cost_date: string; description: string | null
}
export type SaleRecord = {
  id: number; organization_id: number; property_id: number; sale_date: string; asking_price: string | null;
  sale_price: string; acquisition_cost: string; transaction_cost: string; currency: string; status: string;
  notes: string | null; profit_loss: string
}
export type DocumentRecord = {
  id: number; organization_id: number; project_id: number | null; property_id: number | null;
  document_type: string; original_name: string; mime_type: string; size_bytes: number; checksum: string; created_at: string
}
export type Inspection = {
  id: number; organization_id: number; property_id: number; building_id: number | null; inspector_id: number;
  inspection_date: string; status: string; overall_condition: string | null; summary: string | null
}
export type Observation = {
  id: number; inspection_id: number; component: string; defect_type: string; severity: string;
  description: string; recommendation: string | null; location_reference: string | null
}
export type Measurement = {
  id: number; organization_id: number; project_id: number; property_id: number; building_id: number | null;
  title: string; calculation_type: string; dimensions: Record<string, string>; result: string; unit: string;
  formula_version: string; notes: string | null
}

export type PropertyLocation = {
  province: string | null; district: string | null; municipality: string | null; ward: string | null;
  tole: string | null; latitude: string | null; longitude: string | null; parcel_number: string | null; map_sheet_number: string | null
}
export type Property = {
  id: number; organization_id: number; project_id: number; property_code: string | null; name: string;
  property_type: string; ownership_status: string | null; land_use: string | null; area: string | null;
  area_unit: string | null; address: string | null; notes: string | null; status: string; location: PropertyLocation | null
}
export type Building = {
  id: number; organization_id: number; property_id: number; name: string; building_type: string | null;
  usage: string | null; construction_year: number | null; structure_type: string | null;
  foundation_material: string | null; roof_material: string | null; wall_material: string | null;
  condition: string | null; notes: string | null
}
export type BuildingFloor = {
  id: number; building_id: number; floor_label: string; floor_number: number; floor_area: string | null;
  area_unit: string | null; use_type: string | null; notes: string | null
}

export type Project = {
  id: number
  organization_id: number
  project_code: string | null
  name: string
  description: string | null
  client_name: string | null
  client_email: string | null
  client_phone: string | null
  status: string
  start_date: string | null
  end_date: string | null
  created_by: number
}

async function request<T>(user: User, path: string, options: RequestInit = {}): Promise<T> {
  const token = await user.getIdToken()
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  })
  const body = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(body.detail || `Request failed (${response.status})`)
  return body as T
}

export const syncProfile = (user: User) => request(user, '/auth/me')
export const getOrganizations = (user: User) => request<Organization[]>(user, '/organizations')
export const createOrganization = (user: User, data: {
  name: string; legal_name?: string; registration_number?: string; email?: string; phone?: string; address?: string
}) => request<Organization>(user, '/organizations', { method: 'POST', body: JSON.stringify(data) })

export type OrganizationMember = {
  id: number; user_id: number; full_name: string; email: string; role: string; status: string; joined_at: string
}
export const getOrganizationMembers = (user: User, organizationId: number) =>
  request<OrganizationMember[]>(user, `/organizations/${organizationId}/members`)
export const addOrganizationMember = (user: User, organizationId: number, email: string, role: string) =>
  request<OrganizationMember>(user, `/organizations/${organizationId}/members`, {
    method: 'POST', body: JSON.stringify({ email, role }),
  })
export const updateOrganizationMember = (user: User, organizationId: number, memberId: number, role: string) =>
  request<OrganizationMember>(user, `/organizations/${organizationId}/members/${memberId}`, {
    method: 'PATCH', body: JSON.stringify({ role }),
  })
export const removeOrganizationMember = (user: User, organizationId: number, memberId: number) =>
  request<void>(user, `/organizations/${organizationId}/members/${memberId}`, { method: 'DELETE' })

export const getProjects = (user: User, organizationId: number) =>
  request<Project[]>(user, `/organizations/${organizationId}/projects`)

export const createProject = (user: User, organizationId: number, data: {
  project_code?: string; name: string; description?: string; client_name?: string;
  client_email?: string; client_phone?: string; status?: string; start_date?: string; end_date?: string
}) => request<Project>(user, `/organizations/${organizationId}/projects`, {
  method: 'POST', body: JSON.stringify(data),
})

export const archiveProject = (user: User, projectId: number) =>
  request<void>(user, `/projects/${projectId}`, { method: 'DELETE' })

export const getProperties = (user: User, organizationId: number) =>
  request<Property[]>(user, `/organizations/${organizationId}/properties`)
export const createProperty = (user: User, organizationId: number, data: {
  project_id: number; property_code?: string; name: string; property_type: string; ownership_status?: string;
  land_use?: string; area?: string; area_unit?: string; address?: string; notes?: string;
  location?: { province?: string; district?: string; municipality?: string; ward?: string; tole?: string; latitude?: string; longitude?: string; parcel_number?: string; map_sheet_number?: string }
}) => request<Property>(user, `/organizations/${organizationId}/properties`, { method: 'POST', body: JSON.stringify(data) })
export const getBuildings = (user: User, propertyId: number) => request<Building[]>(user, `/properties/${propertyId}/buildings`)
export const createBuilding = (user: User, propertyId: number, data: {
  name: string; building_type?: string; usage?: string; construction_year?: number; structure_type?: string;
  foundation_material?: string; roof_material?: string; wall_material?: string; condition?: string; notes?: string
}) => request<Building>(user, `/properties/${propertyId}/buildings`, { method: 'POST', body: JSON.stringify(data) })
export const getBuildingFloors = (user: User, buildingId: number) => request<BuildingFloor[]>(user, `/buildings/${buildingId}/floors`)
export const createBuildingFloor = (user: User, buildingId: number, data: {
  floor_label: string; floor_number: number; floor_area?: string; area_unit?: string; use_type?: string; notes?: string
}) => request<BuildingFloor>(user, `/buildings/${buildingId}/floors`, { method: 'POST', body: JSON.stringify(data) })
export const getMeasurements = (user: User, organizationId: number) =>
  request<Measurement[]>(user, `/organizations/${organizationId}/measurements`)
export const createMeasurement = (user: User, organizationId: number, data: {
  project_id: number; property_id: number; building_id?: number; title: string; calculation_type: string;
  dimensions: Record<string, string>; unit: string; notes?: string
}) => request<Measurement>(user, `/organizations/${organizationId}/measurements`, {
  method: 'POST', body: JSON.stringify(data),
})
export const getInspections = (user: User, organizationId: number) =>
  request<Inspection[]>(user, `/organizations/${organizationId}/inspections`)
export const createInspection = (user: User, organizationId: number, data: {
  property_id: number; building_id?: number; inspection_date: string; status: string;
  overall_condition?: string; summary?: string
}) => request<Inspection>(user, `/organizations/${organizationId}/inspections`, { method: 'POST', body: JSON.stringify(data) })
export const getObservations = (user: User, inspectionId: number) => request<Observation[]>(user, `/inspections/${inspectionId}/observations`)
export const createObservation = (user: User, inspectionId: number, data: {
  component: string; defect_type: string; severity: string; description: string;
  recommendation?: string; location_reference?: string
}) => request<Observation>(user, `/inspections/${inspectionId}/observations`, { method: 'POST', body: JSON.stringify(data) })

export const getDocuments = (user: User, organizationId: number) =>
  request<DocumentRecord[]>(user, `/organizations/${organizationId}/documents`)

export async function uploadDocument(user: User, organizationId: number, file: File, documentType: string, propertyId?: number): Promise<DocumentRecord> {
  const token = await user.getIdToken()
  const form = new FormData()
  form.append('file', file)
  form.append('document_type', documentType)
  if (propertyId) form.append('property_id', String(propertyId))
  const response = await fetch(`${API_BASE}/organizations/${organizationId}/documents`, {
    method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: form,
  })
  const body = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(body.detail || `Upload failed (${response.status})`)
  return body as DocumentRecord
}

export async function getDocumentDownloadUrl(user: User, documentId: number): Promise<string> {
  const result = await request<{ download_url: string; expires_in_seconds: number }>(user, `/documents/${documentId}/download-url`)
  return result.download_url
}

export type ReportRecord = {
  id: number
  organization_id: number
  project_id: number | null
  property_id: number | null
  valuation_record_id: number | null
  report_number: string
  template_id: number | null
  status: string
  version: number
  generated_by: number
  issued_at: string | null
}

export const getReports = (user: User, organizationId: number) =>
  request<ReportRecord[]>(user, `/organizations/${organizationId}/reports`)

export const createReport = (user: User, organizationId: number, data: {
  property_id: number
  valuation_record_id?: number
  report_number?: string
}) => request<ReportRecord>(user, `/organizations/${organizationId}/reports`, {
  method: 'POST', body: JSON.stringify(data),
})

export const generateReport = (user: User, reportId: number) =>
  request<ReportRecord>(user, `/reports/${reportId}/generate`, { method: 'POST' })

export const updateReport = (user: User, reportId: number, reportNumber: string) =>
  request<ReportRecord>(user, `/reports/${reportId}`, {
    method: 'PATCH', body: JSON.stringify({ report_number: reportNumber }),
  })

export const issueReport = (user: User, reportId: number) =>
  request<ReportRecord>(user, `/reports/${reportId}/issue`, { method: 'POST' })

export async function getReportDownloadUrl(user: User, reportId: number): Promise<string> {
  const result = await request<{ download_url: string; expires_in_seconds: number }>(user, `/reports/${reportId}/download-url`)
  return result.download_url
}