import { expect, test } from '@playwright/test'
import { Buffer } from 'node:buffer'

test('real browser signup, organization switching and project persistence use isolated SQLite API', async ({ page }) => {
  const email = `live-${Date.now()}@example.com`
  const errors: string[] = []
  page.on('pageerror', (error) => errors.push(error.message))

  await page.goto('/')
  await page.getByRole('button', { name: 'Create an account' }).click()
  await page.getByLabel('Full name').fill('Live Workflow Engineer')
  await page.getByLabel('Email address').fill(email)
  await page.getByLabel('Password').fill('live-workflow-password-123')
  await page.getByLabel('Organization name').fill('Primary Live Engineering')
  const signupResponse = page.waitForResponse((response) => response.url().includes('/api/v1/auth/signup'))
  await page.getByRole('button', { name: 'Create account' }).click()
  const signupResult = await signupResponse
  expect(signupResult.status(), await signupResult.text()).toBe(201)

  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('PRIMARY LIVE ENGINEERING')
  await page.getByRole('button', { name: 'Manage projects' }).click()
  await page.getByRole('button', { name: /New project/ }).click()
  await page.getByLabel('Project name').fill('Primary tenant persisted project')
  const primaryProjectResponsePromise = page.waitForResponse((response) =>
    response.url().endsWith('/api/v1/organizations/1/projects') && response.request().method() === 'POST',
  )
  await page.getByRole('button', { name: 'Create project' }).click()
  const primaryProjectResponse = await primaryProjectResponsePromise
  expect(primaryProjectResponse.status(), await primaryProjectResponse.text()).toBe(201)
  const primaryProject = await primaryProjectResponse.json()
  await expect(page.locator('.project-row')).toContainText('Primary tenant persisted project')

  await page.locator('.side-nav .nav-link').filter({ hasText: 'Dashboard' }).click()
  await page.getByRole('button', { name: /Add organization/ }).click()
  await page.getByLabel('Organization name').fill('Secondary Live Engineering')
  await page.getByRole('button', { name: 'Create organization' }).click()
  const switcher = page.getByRole('combobox', { name: 'Switch organization' })
  await expect(switcher).toHaveValue('2')
  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('SECONDARY LIVE ENGINEERING')

  await page.getByRole('button', { name: 'Manage projects' }).click()
  await page.getByRole('button', { name: /New project/ }).click()
  await page.getByLabel('Project name').fill('Secondary tenant isolated project')
  await page.getByRole('button', { name: 'Create project' }).click()
  await expect(page.locator('.project-row')).toContainText('Secondary tenant isolated project')

  await switcher.selectOption('1')
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Dashboard' }).click()
  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('PRIMARY LIVE ENGINEERING')
  await page.getByRole('button', { name: 'Manage projects' }).click()
  await expect(page.locator('.project-row')).toContainText('Primary tenant persisted project')
  await expect(page.locator('.project-row')).not.toContainText('Secondary tenant isolated project')

  await page.reload()
  await expect(page.getByRole('combobox', { name: 'Switch organization' })).toHaveValue('1')
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Dashboard' }).click()
  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('PRIMARY LIVE ENGINEERING')
  await page.getByRole('button', { name: 'Manage projects' }).click()
  await expect(page.locator('.project-row')).toContainText('Primary tenant persisted project')
  await expect(page.locator('.project-row')).not.toContainText('Secondary tenant isolated project')

  const ownerToken = await page.evaluate(() => localStorage.getItem('civil_evaluator_token'))
  expect(ownerToken).toBeTruthy()
  const ownerHeaders = { Authorization: `Bearer ${ownerToken}` }
  const organizationId = 1
  const projectId = primaryProject.id as number

  const propertyResponse = await page.request.post(`/api/v1/organizations/${organizationId}/properties`, {
    headers: ownerHeaders,
    data: {
      project_id: projectId,
      name: 'Live valuation property',
      property_type: 'residential',
      area: 100,
      area_unit: 'sqft',
      location: { district: 'Kathmandu', municipality: 'Kathmandu Metropolitan City', ward: '10' },
    },
  })
  expect(propertyResponse.status(), await propertyResponse.text()).toBe(201)
  const property = await propertyResponse.json()

  const buildingResponse = await page.request.post(`/api/v1/properties/${property.id}/buildings`, {
    headers: ownerHeaders,
    data: { name: 'Live RCC building', construction_year: 2015, structure_type: 'RCC', condition: 'good' },
  })
  expect(buildingResponse.status(), await buildingResponse.text()).toBe(201)
  const building = await buildingResponse.json()
  const floorResponse = await page.request.post(`/api/v1/buildings/${building.id}/floors`, {
    headers: ownerHeaders,
    data: { floor_label: 'Ground Floor', floor_number: 0, floor_area: 500, area_unit: 'sqft' },
  })
  expect(floorResponse.status(), await floorResponse.text()).toBe(201)

  const measurementResponse = await page.request.post(`/api/v1/organizations/${organizationId}/measurements`, {
    headers: ownerHeaders,
    data: {
      project_id: projectId,
      property_id: property.id,
      building_id: building.id,
      title: 'Live ground floor area',
      calculation_type: 'rectangle_area',
      dimensions: { length: 10, width: 5 },
      dimension_unit: 'm',
      unit: 'm2',
    },
  })
  expect(measurementResponse.status(), await measurementResponse.text()).toBe(201)
  expect((await measurementResponse.json()).result).toBe('50.000000')

  const rateAnalysisResponse = await page.request.post(`/api/v1/organizations/${organizationId}/rate-analyses`, {
    headers: ownerHeaders,
    data: {
      title: 'Live concrete rate',
      item_description: 'Providing and placing concrete',
      unit: 'm3',
      resources: [{ resource_type: 'material', description: 'Cement', unit: 'bag', consumption: 8, rate: 900 }],
      overhead_percent: 10,
      profit_percent: 10,
      tax_percent: 13,
      project_id: projectId,
    },
  })
  expect(rateAnalysisResponse.status(), await rateAnalysisResponse.text()).toBe(201)

  const inspectionResponse = await page.request.post(`/api/v1/organizations/${organizationId}/inspections`, {
    headers: ownerHeaders,
    data: {
      property_id: property.id,
      building_id: building.id,
      inspection_date: '2026-12-21',
      status: 'completed',
      overall_condition: 'good',
    },
  })
  expect(inspectionResponse.status(), await inspectionResponse.text()).toBe(201)
  const inspection = await inspectionResponse.json()
  const observationResponse = await page.request.post(`/api/v1/inspections/${inspection.id}/observations`, {
    headers: ownerHeaders,
    data: {
      component: 'Beam',
      defect_type: 'Surface crack',
      severity: 'low',
      description: 'Minor non-structural surface crack',
    },
  })
  expect(observationResponse.status(), await observationResponse.text()).toBe(201)

  const documentResponse = await page.request.post(`/api/v1/organizations/${organizationId}/documents`, {
    headers: ownerHeaders,
    multipart: {
      project_id: String(projectId),
      property_id: String(property.id),
      document_type: 'survey',
      file: {
        name: 'live-survey.pdf',
        mimeType: 'application/pdf',
        buffer: Buffer.from('%PDF-1.4\nLive Civil Evaluator survey'),
      },
    },
  })
  expect(documentResponse.status(), await documentResponse.text()).toBe(201)
  const document = await documentResponse.json()
  const documentDownload = await page.request.get(`/api/v1/documents/${document.id}/download-url`, {
    headers: ownerHeaders,
  })
  expect(documentDownload.status()).toBe(200)
  expect((await documentDownload.body()).subarray(0, 5).toString()).toBe('%PDF-')

  const valuationResponse = await page.request.post(
    `/api/v1/organizations/${organizationId}/properties/${property.id}/valuations`,
    {
      headers: ownerHeaders,
      data: {
        valuation_date: '2026-12-21',
        method: 'Land and depreciated replacement cost',
        land_rate: 5000,
        land_rate_unit: 'sqft',
        building_rate: 2500,
        building_rate_unit: 'sqft',
        annual_depreciation_percent: 1,
        max_depreciation_percent: 50,
      },
    },
  )
  expect(valuationResponse.status(), await valuationResponse.text()).toBe(201)
  const valuation = await valuationResponse.json()

  const reportResponse = await page.request.post(`/api/v1/organizations/${organizationId}/reports`, {
    headers: ownerHeaders,
    data: { property_id: property.id, valuation_record_id: valuation.id },
  })
  expect(reportResponse.status(), await reportResponse.text()).toBe(201)
  const report = await reportResponse.json()
  const generatedReport = await page.request.post(`/api/v1/reports/${report.id}/generate`, {
    headers: ownerHeaders,
  })
  expect(generatedReport.status(), await generatedReport.text()).toBe(200)
  expect((await generatedReport.json()).status).toBe('generated')
  const reportDownload = await page.request.get(`/api/v1/reports/${report.id}/download-url`, {
    headers: ownerHeaders,
  })
  expect(reportDownload.status()).toBe(200)
  expect((await reportDownload.body()).subarray(0, 5).toString()).toBe('%PDF-')
  const issueReport = await page.request.post(`/api/v1/reports/${report.id}/issue`, {
    headers: ownerHeaders,
  })
  expect(issueReport.status()).toBe(200)
  expect((await issueReport.json()).status).toBe('issued')

  const outsiderSignup = await page.request.post('/api/v1/auth/signup', {
    data: {
      full_name: 'Unrelated Tenant User',
      email: `outsider-${Date.now()}@example.com`,
      password: 'outsider-password-123',
      organization_name: 'Unrelated Organization',
    },
  })
  expect(outsiderSignup.status(), await outsiderSignup.text()).toBe(201)
  const outsider = await outsiderSignup.json()
  const crossTenantRead = await page.request.get('/api/v1/organizations/1/projects', {
    headers: { Authorization: `Bearer ${outsider.access_token}` },
  })
  expect(crossTenantRead.status()).toBe(403)
  const viewerMembership = await page.request.post('/api/v1/organizations/1/members', {
    headers: ownerHeaders,
    data: { email: outsider.user.email, role: 'viewer' },
  })
  expect(viewerMembership.status(), await viewerMembership.text()).toBe(201)
  const viewerProjects = await page.request.get('/api/v1/organizations/1/projects', {
    headers: { Authorization: `Bearer ${outsider.access_token}` },
  })
  expect(viewerProjects.status()).toBe(200)
  const viewerProjectCreate = await page.request.post('/api/v1/organizations/1/projects', {
    headers: { Authorization: `Bearer ${outsider.access_token}` },
    data: { name: 'Viewer must not create projects' },
  })
  expect(viewerProjectCreate.status()).toBe(403)

  expect(errors).toEqual([])
})