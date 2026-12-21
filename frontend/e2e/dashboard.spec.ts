import { expect, test } from '@playwright/test'

test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => localStorage.setItem('civil_evaluator_token', 'mock-token'))
  await page.route('**/api/v1/**', async (route) => {
    const path = new URL(route.request().url()).pathname
    let data: unknown = []
    if (path.endsWith('/auth/me')) data = { id: 1, full_name: 'Test Engineer', email: 'test@example.com' }
    else if (path === '/api/v1/organizations') data = [{ id: 1, name: 'Test Engineering', role: 'owner' }]
    else if (path.endsWith('/dashboard')) data = { organization_id: 1, projects: 2, properties: 3, buildings: 4, inspections: 1, valuations: 1, reports: 1 }
    await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(data) })
  })
  await page.goto('/')
  await expect(page.locator('.dashboard-time-finance')).toBeVisible()
})

test('calculation workspace uses the shared form, button and result-card primitives', async ({ page, isMobile }) => {
  await page.route('**/api/v1/measurements/calculate', async (route) => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify({
      calculation_type: 'rectangle_area', dimensions: { length: '10', width: '5' },
      dimension_unit: 'm', result: '50.000000', result_unit: 'm2', formula: 'Length × width',
      assumptions: ['Rectangular plan area only.'], formula_version: '2.2',
    }),
  }))
  if (isMobile) await page.getByRole('button', { name: 'Open navigation' }).click()
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Calculations' }).click()
  await page.locator('.calculator-card').filter({ hasText: 'Rectangle area' }).click()
  await page.getByRole('spinbutton', { name: 'Length' }).fill('10')
  await page.getByRole('spinbutton', { name: 'Width' }).fill('5')
  await page.getByRole('button', { name: /Calculate now/ }).click()
  await expect(page.locator('.calculation-result')).toContainText('50')
  await expect(page.locator('.calculation-result')).toContainText('Rectangular plan area only.')
})

test('rate analysis renders its breakdown through the accessible shared data table', async ({ page, isMobile }) => {
  await page.route('**/api/v1/rate-analyses/preview', async (route) => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify({
      resources: [{ resource_type: 'material', description: 'Cement', unit: 'bag', consumption: '1', rate: '900', wastage_percent: '0', effective_consumption: '1', amount: '900.00' }],
      direct_cost: '900.00', overhead_percent: '10', overhead_amount: '90.00',
      profit_percent: '10', profit_amount: '99.00', tax_percent: '13', tax_amount: '141.57',
      total_rate: '1230.57', formula_version: '1.0',
    }),
  }))
  if (isMobile) await page.getByRole('button', { name: 'Open navigation' }).click()
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Rate Analysis' }).click()
  await page.getByLabel('Rate analysis title').fill('RCC concrete rate')
  await page.getByLabel('Unit of work').fill('m3')
  await page.getByLabel('Work item description').fill('Providing and laying RCC concrete')
  await page.getByLabel('Resource', { exact: true }).fill('Cement')
  await page.getByLabel('Unit', { exact: true }).fill('bag')
  await page.getByLabel('Consumption').fill('1')
  await page.getByLabel('Rate', { exact: true }).fill('900')
  await page.getByRole('button', { name: /Calculate unit rate/ }).click()
  await expect(page.getByRole('table', { name: 'Unit rate breakdown' })).toBeVisible()
  await expect(page.getByRole('table')).toContainText('Direct resource cost')
  await expect(page.locator('.rate-result-head')).toContainText('NPR 1,230.57')
  await expect(page.getByRole('table')).toContainText('NPR 900.00')
})

test('site map search requires explicit point placement and calculates a valid boundary', async ({ page, isMobile }) => {
  await page.route('https://nominatim.openstreetmap.org/search?**', async (route) => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify([{ lat: '27.7172', lon: '85.3240', display_name: 'Kathmandu, Nepal' }]),
  }))
  await page.route('https://tile.openstreetmap.org/**', async (route) => route.abort())
  if (isMobile) await page.getByRole('button', { name: 'Open navigation' }).click()
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Site Map & Area' }).click()
  await expect(page.locator('.site-map-panel')).toBeVisible()

  await page.getByRole('textbox', { name: 'Search map location' }).fill('Kathmandu')
  await page.getByRole('button', { name: 'Search' }).click()
  await expect(page.getByText('Kathmandu, Nepal')).toBeVisible()
  await expect(page.locator('.module-count')).toContainText('0 / 500 POINTS')
  await page.getByRole('button', { name: 'Add as boundary point' }).click()
  await expect(page.locator('.module-count')).toContainText('1 / 500 POINTS')
  await page.getByRole('button', { name: 'Clear boundary' }).click()

  const map = page.locator('.site-leaflet-map')
  await map.scrollIntoViewIfNeeded()
  const mapBounds = await map.boundingBox()
  if (!mapBounds) throw new Error('Map canvas is not visible')
  for (const [x, y] of [[0.20, 0.20], [0.80, 0.80], [0.80, 0.20]]) {
    await map.click({ position: { x: mapBounds.width * x, y: mapBounds.height * y }, force: true })
  }
  await page.getByRole('button', { name: 'Finish boundary' }).click()
  await expect(page.locator('.module-count')).toContainText('3 / 500 POINTS')
  await expect(page.locator('.site-map-result-main')).not.toContainText('Add at least 3 boundary corners')
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeEnabled()

  await page.locator('.site-map-point-icon').first().click()
  await expect(page.getByLabel('Configure P1')).toBeVisible()
  await page.getByRole('textbox', { name: 'Point name' }).fill('North corner')
  await expect(page.getByRole('textbox', { name: 'Point name' })).toHaveValue('North corner')
  await page.getByRole('textbox', { name: 'Latitude' }).fill('27.71721')
  await page.getByRole('button', { name: 'Apply coordinates' }).click()
  await expect(page.getByRole('textbox', { name: 'Latitude' })).toHaveValue('27.71721')
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeEnabled()
  await page.getByRole('button', { name: 'Delete point' }).click()
  await expect(page.locator('.module-count')).toContainText('2 / 500 POINTS')
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeDisabled()
  await page.getByRole('button', { name: 'Undo', exact: true }).click()
  await expect(page.locator('.module-count')).toContainText('3 / 500 POINTS')
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeEnabled()
})

test('freehand mode automatically simplifies a sketched boundary and supports undo/redo', async ({ page, isMobile }) => {
  test.skip(isMobile, 'Pointer-drag freehand smoke test runs in desktop browser; mobile touch is covered by interaction tests')
  await page.route('https://tile.openstreetmap.org/**', async (route) => route.abort())
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Site Map & Area' }).click()
  await page.getByRole('button', { name: 'Freehand', exact: true }).click()
  const map = page.locator('.site-leaflet-map')
  const bounds = await map.boundingBox()
  if (!bounds) throw new Error('Map canvas is not visible')
  const points = [
    [0.28, 0.30], [0.34, 0.24], [0.42, 0.22], [0.52, 0.24], [0.62, 0.30],
    [0.68, 0.40], [0.66, 0.54], [0.58, 0.64], [0.45, 0.67], [0.34, 0.60],
    [0.27, 0.48], [0.28, 0.30],
  ]
  await page.mouse.move(bounds.x + bounds.width * points[0][0], bounds.y + bounds.height * points[0][1])
  await page.mouse.down()
  for (const [x, y] of points.slice(1)) await page.mouse.move(bounds.x + bounds.width * x, bounds.y + bounds.height * y, { steps: 3 })
  await page.mouse.up()
  await expect(page.locator('.module-count')).not.toContainText('0 / 500 POINTS')
  await expect(page.locator('.site-map-info')).toContainText('Freehand boundary simplified')
  const simplificationMessage = await page.locator('.site-map-info').innerText()
  const simplificationCounts = simplificationMessage.match(/from (\d+) sampled positions to (\d+) boundary points/)
  expect(simplificationCounts).not.toBeNull()
  expect(Number(simplificationCounts?.[2])).toBeLessThan(Number(simplificationCounts?.[1]))
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeEnabled()
  await page.getByRole('button', { name: 'Undo', exact: true }).click()
  await expect(page.locator('.module-count')).toContainText('0 / 500 POINTS')
  await page.getByRole('button', { name: 'Redo', exact: true }).click()
  await expect(page.locator('.module-count')).not.toContainText('0 / 500 POINTS')
})

test('mobile touch freehand drawing creates a simplified boundary', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'Touch drawing is checked in the mobile browser project')
  await page.route('https://tile.openstreetmap.org/**', async (route) => route.abort())
  await page.getByRole('button', { name: 'Open navigation' }).click()
  await page.locator('.side-nav .nav-link').filter({ hasText: 'Site Map & Area' }).click()
  await page.getByRole('button', { name: 'Freehand', exact: true }).click()
  const map = page.locator('.site-leaflet-map')
  const bounds = await map.boundingBox()
  if (!bounds) throw new Error('Map canvas is not visible')
  const path = [[0.25, 0.32], [0.38, 0.22], [0.55, 0.24], [0.68, 0.40], [0.62, 0.62], [0.42, 0.68], [0.26, 0.52], [0.25, 0.32]]
  const point = ([x, y]: number[]) => ({ x: bounds.x + bounds.width * x, y: bounds.y + bounds.height * y, id: 1, radiusX: 2, radiusY: 2, force: 1 })
  const cdp = await page.context().newCDPSession(page)
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [point(path[0])] })
  for (const coordinates of path.slice(1)) {
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [point(coordinates)] })
  }
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
  await expect(page.locator('.site-map-info')).toContainText('Freehand boundary simplified')
  await expect(page.getByRole('button', { name: 'Export coordinates (CSV)' })).toBeEnabled()
})

test('dashboard module cards respond to hover and open their workspace', async ({ page, isMobile }) => {
  const moduleCard = page.locator('.module-card-spotlight').first()
  if (!isMobile) {
    await moduleCard.hover()
    await page.waitForTimeout(250)
    const opacity = await moduleCard.locator('.spotlight-card__light').evaluate((node) => Number(getComputedStyle(node).opacity))
    expect(opacity).toBeGreaterThan(0)
  }
  await moduleCard.locator('button').click()
  await expect(page.locator('#projects')).toBeVisible()
})

test('dashboard shows the engineering overview and quick actions', async ({ page }) => {
  await expect(page.locator('.dashboard-title-animation')).toContainText('Good morning, Test')
  await expect(page.locator('.metric-card')).toHaveCount(4)
  await expect(page.locator('.dashboard-finance-grid article')).toHaveCount(4)
  await expect(page.locator('.quick-action-list button')).toHaveCount(4)
})

test('organization switcher reloads the selected tenant and remembers it', async ({ page }) => {
  await page.route('**/api/v1/organizations', async (route) => route.fulfill({
    status: 200,
    contentType: 'application/json',
    body: JSON.stringify([
      { id: 1, name: 'Test Engineering', role: 'owner' },
      { id: 2, name: 'Second Engineering', role: 'engineer' },
    ]),
  }))
  await page.reload()
  const switcher = page.getByRole('combobox', { name: 'Switch organization' })
  await expect(switcher).toHaveValue('1')
  const organizationRequests: string[] = []
  page.on('request', (request) => {
    if (request.url().includes('/api/v1/organizations/2/')) organizationRequests.push(request.url())
  })
  await switcher.selectOption('2')
  await expect(switcher).toHaveValue('2')
  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('SECOND ENGINEERING')
  await expect.poll(() => organizationRequests.length).toBeGreaterThan(0)

  await page.reload()
  await expect(page.getByRole('combobox', { name: 'Switch organization' })).toHaveValue('2')
  await expect(page.locator('.welcome-row .eyebrow')).toHaveText('SECOND ENGINEERING')
})

test('primary navigation opens every workspace page without browser errors', async ({ page, isMobile }) => {
  const errors: string[] = []
  page.on('pageerror', (error) => errors.push(error.message))
  const links = page.locator('.nav-link')
  const count = await links.count()
  for (let index = 0; index < count; index += 1) {
    if (isMobile) await page.getByRole('button', { name: 'Open navigation' }).click()
    const link = links.nth(index)
    await link.click()
    await expect(link).toHaveClass(/active/)
  }
  expect(errors).toEqual([])
})

test('left sidebar buttons have consistent icons, keyboard focus and one active destination', async ({ page, isMobile }) => {
  if (isMobile) await page.getByRole('button', { name: 'Open navigation' }).click()
  const navigation = page.getByRole('navigation', { name: 'Main navigation' })
  const links = navigation.getByRole('button')
  await expect(links).toHaveCount(14)
  for (let index = 0; index < await links.count(); index += 1) {
    const link = links.nth(index)
    await expect(link.locator('.nav-icon')).toBeVisible()
    await expect(link.locator('.nav-text')).not.toBeEmpty()
  }
  await expect(navigation.locator('[aria-current="page"]')).toHaveCount(1)
  const calculations = navigation.getByRole('button', { name: 'Calculations' })
  await calculations.focus()
  await page.keyboard.press('Enter')
  await expect(calculations).toHaveAttribute('aria-current', 'page')
  await expect(navigation.locator('[aria-current="page"]')).toHaveCount(1)
  if (isMobile) await expect(page.locator('.sidebar')).not.toHaveClass(/sidebar-open/)
})

test('mobile navigation opens and closes without horizontal overflow', async ({ page, isMobile }) => {
  test.skip(!isMobile, 'Mobile-only navigation check')
  const menu = page.getByRole('button', { name: 'Open navigation' })
  await menu.click()
  await expect(page.locator('.sidebar')).toHaveClass(/sidebar-open/)
  await expect(page.locator('.side-nav')).toBeVisible()
  await page.getByRole('button', { name: 'Close navigation' }).click({ position: { x: 350, y: 30 } })
  await expect(page.locator('.sidebar')).not.toHaveClass(/sidebar-open/)
  const widths = await page.evaluate(() => ({ viewport: innerWidth, document: document.documentElement.scrollWidth }))
  expect(widths.document).toBeLessThanOrEqual(widths.viewport)
})