import { useEffect, useMemo, useState } from 'react'
import type { User } from '../lib/api'
import './CalculationWorkspace.css'
import { Button, Card, FormField } from './ui'
import {
  deleteSavedCalculation, getSavedCalculations, previewCalculation, saveCalculation,
  type CalculationPreview, type Organization, type Project, type SavedCalculation,
} from '../lib/api'

type Field = { key: string; label: string; required?: boolean; hint?: string }
type Formula = { key: string; label: string; category: string; formula: string; fields: Field[]; unitNote?: string }
const f = (key: string, label: string, required = true, hint?: string): Field => ({ key, label, required, hint })
const formulas: Formula[] = [
  { key: 'length', label: 'Length × quantity', category: 'quantity', formula: 'Length × quantity', fields: [f('length','Length'),f('quantity','Quantity',false,'Defaults to 1')] },
  { key: 'rectangle_area', label: 'Rectangle area', category: 'geometry', formula: 'Length × width', fields: [f('length','Length'),f('width','Width')] },
  { key: 'triangle_area', label: 'Triangle area', category: 'geometry', formula: 'Base × height ÷ 2', fields: [f('base','Base'),f('height','Height')] },
  { key: 'heron_triangle_area', label: 'Triangle area (3 sides)', category: 'geometry', formula: '√[s(s−a)(s−b)(s−c)]', fields: [f('a','Side a'),f('b','Side b'),f('c','Side c')] },
  { key: 'circle_area', label: 'Circle area', category: 'geometry', formula: 'π × radius²', fields: [f('radius','Radius')] },
  { key: 'trapezoid_area', label: 'Trapezoid area', category: 'geometry', formula: '(Parallel A + Parallel B) × height ÷ 2', fields: [f('parallel_a','Parallel side A'),f('parallel_b','Parallel side B'),f('height','Height')] },
  { key: 'rectangular_volume', label: 'Rectangular volume', category: 'quantity', formula: 'Length × width × depth', fields: [f('length','Length'),f('width','Width'),f('depth','Depth')] },
  { key: 'excavation_volume', label: 'Excavation volume', category: 'earthwork', formula: 'Length × width × excavation depth', fields: [f('length','Length'),f('width','Width'),f('depth','Excavation depth')] },
  { key: 'concrete_volume', label: 'Concrete volume', category: 'material', formula: 'Length × width × concrete depth', fields: [f('length','Length'),f('width','Width'),f('depth','Concrete depth')] },
  { key: 'average_end_area_volume', label: 'Earthwork — average end area', category: 'earthwork', formula: 'L × (A₁ + A₂) ÷ 2', fields: [f('length','Section length'),f('area_start','Start area',true,'Enter area in the square of your selected length unit'),f('area_end','End area')] },
  { key: 'prismoidal_volume', label: 'Earthwork — prismoidal', category: 'earthwork', formula: 'L × (A₁ + 4Aₘ + A₂) ÷ 6', fields: [f('length','Section length'),f('area_start','Start area'),f('area_mid','Middle area'),f('area_end','End area')] },
  { key: 'rectangle_perimeter', label: 'Rectangle perimeter', category: 'geometry', formula: '2 × (length + width)', fields: [f('length','Length'),f('width','Width')] },
  { key: 'circle_circumference', label: 'Circle circumference', category: 'geometry', formula: '2 × π × radius', fields: [f('radius','Radius')] },
  { key: 'wall_area', label: 'Wall area', category: 'quantity', formula: '(Length × height − openings) × faces', fields: [f('length','Length'),f('height','Height'),f('opening_area','Opening area',false,'Use square units'),f('faces','Number of faces',false,'Defaults to 1')] },
  { key: 'plaster_area', label: 'Plaster area', category: 'material', formula: '(Length × height − openings) × faces', fields: [f('length','Length'),f('height','Height'),f('opening_area','Opening area',false,'Use square units'),f('faces','Plastered faces',false,'Defaults to 1')] },
  { key: 'brickwork_volume', label: 'Brickwork volume', category: 'material', formula: '(Length × height − openings) × thickness', fields: [f('length','Wall length'),f('height','Wall height'),f('thickness','Wall thickness'),f('opening_area','Opening area',false,'Use square units')] },
  { key: 'brick_count', label: 'Brick count', category: 'material', formula: 'Net wall area ÷ brick module area + waste', fields: [f('length','Wall length'),f('height','Wall height'),f('brick_length','Brick length'),f('brick_height','Brick height'),f('mortar_joint','Mortar joint',false,'Defaults to 10 mm'),f('opening_area','Opening area',false),f('waste_percent','Waste (%)',false,'Defaults to 5%')] },
  { key: 'steel_bar_weight', label: 'Steel bar weight', category: 'material', formula: 'Diameter² ÷ 162 × length × quantity', fields: [f('diameter_mm','Bar diameter (mm)'),f('length_m','Bar length (m)'),f('quantity','Number of bars',false,'Defaults to 1')], unitNote: 'Steel inputs always use mm for diameter and metres for length.' },
  { key: 'paint_litres', label: 'Paint quantity', category: 'material', formula: 'Area ÷ coverage × coats + waste', fields: [f('area','Paint area (m²)'),f('coverage_m2_per_litre','Coverage (m² per litre)'),f('coats','Number of coats',false,'Defaults to 1'),f('waste_percent','Waste (%)',false,'Defaults to 0%')], unitNote: 'Paint area and coverage are always entered in m² and m²/L.' },
  { key: 'beam_udl_moment', label: 'Simply supported beam — UDL moment', category: 'design', formula: 'w × L² ÷ 8', fields: [f('span_m','Beam span (m)'),f('udl_kn_per_m','Full-span UDL (kN/m)')], unitNote: 'Preliminary elastic analysis only. Assumes a simply supported beam with a constant full-span UDL. Does not constitute a code-compliant member design.' },
  { key: 'column_axial_stress', label: 'Column — concentric axial stress', category: 'design', formula: 'P ÷ A (N/mm² = MPa)', fields: [f('axial_load_kn','Axial compression load (kN)'),f('area_mm2','Gross cross-sectional area (mm²)')], unitNote: 'Preliminary average stress only. No slenderness, buckling, eccentricity, reinforcement or code checks are included.' },
  { key: 'beam_udl_shear', label: 'Simply supported beam — UDL shear', category: 'design', formula: 'w × L ÷ 2', fields: [f('span_m','Beam span (m)'),f('udl_kn_per_m','Full-span UDL (kN/m)')], unitNote: 'Returns support reaction / maximum absolute shear for an ideal simply supported beam under a constant full-span UDL. Not a shear-capacity or stirrup design check.' },
  { key: 'column_reinforcement_ratio', label: 'Column — longitudinal reinforcement ratio', category: 'design', formula: 'As ÷ Ag × 100', fields: [f('steel_area_mm2','Total longitudinal steel area, As (mm²)'),f('gross_area_mm2','Gross column section area, Ag (mm²)')], unitNote: 'Reports the provided steel ratio only. Verify code-specific limits, bar arrangement, spacing, cover and seismic detailing separately.' },
]

const unitOptions = ['m','mm','cm','ft','in']
const pretty = (value: string) => value.replaceAll('_',' ').replace(/\b\w/g, (letter) => letter.toUpperCase())

export default function CalculationWorkspace({ user, organization, projects }: { user: User; organization: Organization; projects: Project[] }) {
  const [records, setRecords] = useState<SavedCalculation[]>([])
  const [formulaKey, setFormulaKey] = useState('rectangle_area')
  const [values, setValues] = useState<Record<string,string>>({})
  const [dimensionUnit, setDimensionUnit] = useState('m')
  const [title, setTitle] = useState('New calculation')
  const [notes, setNotes] = useState('')
  const [projectId, setProjectId] = useState('')
  const [preview, setPreview] = useState<CalculationPreview | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [calculatorOpen, setCalculatorOpen] = useState(false)
  const [calculatorSearch, setCalculatorSearch] = useState('')
  const [calculatorCategory, setCalculatorCategory] = useState('all')
  const formula = formulas.find((item) => item.key === formulaKey) || formulas[1]
  const grouped = useMemo(() => ['design','geometry','quantity','material','earthwork'].map((category) => ({
    category, label: pretty(category), items: formulas.filter((item) => item.category === category),
  })), [])

  useEffect(() => {
    let active = true
    getSavedCalculations(user, organization.id).then((rows) => { if (active) setRecords(rows) })
      .catch((err) => { if (active) setError(err instanceof Error ? err.message : 'Could not load calculation history') })
    return () => { active = false }
  }, [user, organization.id])

  function changeFormula(next: string) {
    setFormulaKey(next); setValues({}); setPreview(null); setError('')
    const selected = formulas.find((item) => item.key === next)
    if (selected) setTitle(`${selected.label} calculation`)
  }

  async function calculate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError(''); setNotice(''); setPreview(null)
    const dimensions = Object.fromEntries(Object.entries(values).filter(([,value]) => value.trim() !== ''))
    try {
      const result = await previewCalculation(user, { calculation_type: formulaKey, dimensions, dimension_unit: formula.category === 'design' ? 'm' : dimensionUnit })
      setPreview(result)
    } catch (err) { setError(err instanceof Error ? err.message : 'Calculation failed. Check the inputs and try again.') }
    finally { setBusy(false) }
  }

  async function save(event: React.MouseEvent<HTMLButtonElement>) {
    event.preventDefault(); if (!preview) return
    setBusy(true); setError(''); setNotice('')
    try {
      const record = await saveCalculation(user, organization.id, {
        title: title.trim() || formula.label, category: formula.category, calculation_type: formulaKey,
        dimensions: preview.dimensions, dimension_unit: preview.dimension_unit, notes: notes.trim() || undefined,
        project_id: projectId ? Number(projectId) : undefined,
      })
      setRecords((items) => [record, ...items]); setNotice('Calculation saved to your history.'); setPreview(null)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save this calculation') }
    finally { setBusy(false) }
  }

  async function remove(record: SavedCalculation) {
    if (!window.confirm(`Delete “${record.title}” from calculation history?`)) return
    setBusy(true); setError('')
    try { await deleteSavedCalculation(user, organization.id, record.id); setRecords((items) => items.filter((item) => item.id !== record.id)) }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not delete calculation') }
    finally { setBusy(false) }
  }

  const visibleFormulas = formulas.filter((item) => (calculatorCategory === 'all' || item.category === calculatorCategory) && `${item.label} ${item.formula} ${item.category}`.toLowerCase().includes(calculatorSearch.toLowerCase()))

  return <section className="projects-panel calculation-workspace" id="calculations">
    <div className="section-heading project-heading"><div><p className="eyebrow">CIVIL ENGINEERING TOOLKIT</p><h2>{calculatorOpen ? formula.label : 'Calculation Engine'}</h2><p>{calculatorOpen ? 'Enter your dimensions, review the formula and calculate your result.' : 'Choose a calculator by category. Run calculations independently or save them against a project.'}</p></div><span className="module-count">{records.length} SAVED</span></div>
    {error && <div className="alert error" role="alert">{error}</div>}{notice && <div className="alert success" role="status">{notice}</div>}
    {!calculatorOpen && <div className="calculator-catalog">
      <div className="calculator-toolbar"><input aria-label="Search calculators" value={calculatorSearch} onChange={(event) => setCalculatorSearch(event.target.value)} placeholder="Search calculators (e.g. beam, column, concrete)…"/><div className="calculator-filters">{[['all','All tools'],['design','Structural design'],['geometry','Geometry'],['quantity','Quantity'],['material','Materials'],['earthwork','Earthwork']].map(([key,label]) => <Button variant="outline" type="button" key={key} className={calculatorCategory === key ? 'selected' : ''} onClick={() => setCalculatorCategory(key)}>{label}</Button>)}</div></div>
      <div className="calculator-card-grid">{visibleFormulas.map((item) => <button type="button" className="calculator-card" key={item.key} onClick={() => { changeFormula(item.key); setCalculatorOpen(true) }}><span className="calculator-card-icon">{({design:'⌂',geometry:'◇',quantity:'∑',material:'▦',earthwork:'⌁'} as Record<string,string>)[item.category]}</span><span className="calculator-card-category">{item.category === 'design' ? 'Structural design' : pretty(item.category)}</span><strong>{item.label}</strong><small>{item.formula}</small><span className="calculator-card-open">Open calculator →</span></button>)}</div>
      {!visibleFormulas.length && <div className="empty-projects"><strong>No calculators found</strong><p>Try another search term or category.</p></div>}
    </div>}
    {calculatorOpen && <><Button variant="outline" type="button" className="calculator-back" onClick={() => {setCalculatorOpen(false);setPreview(null);setError('')}}>← All calculators</Button><form className="project-form calculation-form" onSubmit={calculate}>
      <div className="form-row"><label>Calculation category<select value={formula.category} onChange={(event) => changeFormula(formulas.find((item) => item.category === event.target.value)?.key || 'rectangle_area')}><option value="design">Structural design</option><option value="geometry">Geometry</option><option value="quantity">Quantity take-off</option><option value="material">Materials</option><option value="earthwork">Earthwork</option></select></label><label>Choose calculation<select value={formulaKey} onChange={(event) => changeFormula(event.target.value)}>{grouped.map((group) => <optgroup key={group.category} label={group.label === 'Design' ? 'Structural design' : group.label}>{group.items.map((item) => <option key={item.key} value={item.key}>{item.label}</option>)}</optgroup>)}</select></label></div>
      <div className="calculation-formula"><span>FORMULA</span><strong>{formula.formula}</strong></div>
      <div className="form-row"><label>Calculation name<input value={title} onChange={(event) => setTitle(event.target.value)} required minLength={2} maxLength={180}/></label>{formula.category !== 'design' && <label>Input length unit<select value={dimensionUnit} onChange={(event) => {setDimensionUnit(event.target.value);setPreview(null)}}>{unitOptions.map((unit) => <option key={unit} value={unit}>{unit}</option>)}</select></label>}</div>
      <div className="dimension-grid calculation-fields">{formula.fields.map((field) => <FormField key={field.key} label={field.label} required={field.required} hint={field.hint}><input type="number" min="0" step="any" required={field.required} value={values[field.key] || ''} onChange={(event) => {setValues((current) => ({...current,[field.key]:event.target.value}));setPreview(null)}} placeholder="Enter value"/></FormField>)}</div>
      {formula.unitNote && <p className="dimension-caption">{formula.unitNote}</p>}
      <label>Notes (optional)<textarea rows={2} value={notes} onChange={(event) => setNotes(event.target.value)} placeholder="Add a site reference, assumptions or description"/></label>
      <label>Link to project (optional)<select value={projectId} onChange={(event) => setProjectId(event.target.value)}><option value="">No project — keep independent</option>{projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label>
      <Button type="submit" disabled={busy}>{busy ? 'Calculating…' : 'Calculate now'} <span>→</span></Button>
    </form>
    {preview && <Card className="calculation-result"><div><span className="eyebrow">CALCULATED RESULT</span><strong>{Number(preview.result).toLocaleString(undefined,{maximumFractionDigits:6})} <small>{preview.result_unit}</small></strong><p>{preview.formula}</p></div><div className="calculation-result-actions"><button className="primary-button compact" disabled={busy} onClick={save}>Save calculation</button><button className="outline-button" onClick={() => setPreview(null)}>Dismiss</button></div><ul>{preview.assumptions.map((assumption) => <li key={assumption}>{assumption}</li>)}</ul></Card>}
    <div className="calculation-history"><div className="calculation-history-head"><div><h3>Saved calculation history</h3><p>Your calculations are private to your account within this organization.</p></div><span>{records.length} records</span></div>
      {!records.length ? <div className="empty-projects"><span>∑</span><strong>No saved calculations yet</strong><p>Run a calculation and choose “Save calculation” to keep it here.</p></div> : <div className="calculation-record-list">{records.map((record) => <article className="calculation-record" key={record.id}><div className="project-avatar">∑</div><div className="project-main"><strong>{record.title}</strong><small>{pretty(record.calculation_type)} · {new Date(record.created_at).toLocaleString()} {record.project_id ? '· Project linked' : '· Independent'}</small></div><div className="calculation-record-value">{Number(record.result).toLocaleString(undefined,{maximumFractionDigits:4})} <small>{record.result_unit}</small></div><button type="button" className="text-button" disabled={busy} onClick={() => remove(record)}>Delete</button></article>)}</div>}
    </div></>}
    {!calculatorOpen && <div className="calculation-history"><div className="calculation-history-head"><div><h3>Recent saved calculations</h3><p>Open your previous work from this organization.</p></div><span>{records.length} records</span></div>
      {!records.length ? <div className="empty-projects"><span>∑</span><strong>No saved calculations yet</strong><p>Choose a calculator, run it and save your result to build your history.</p></div> : <div className="calculation-record-list">{records.slice(0,5).map((record) => <article className="calculation-record" key={record.id}><div className="project-avatar">∑</div><div className="project-main"><strong>{record.title}</strong><small>{pretty(record.calculation_type)} · {new Date(record.created_at).toLocaleString()}</small></div><div className="calculation-record-value">{Number(record.result).toLocaleString(undefined,{maximumFractionDigits:4})} <small>{record.result_unit}</small></div></article>)}</div>}
    </div>}
  </section>
}