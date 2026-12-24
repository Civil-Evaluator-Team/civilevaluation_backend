import { useEffect, useState } from 'react'
import type { User } from '../lib/api'
import {
  createRateAnalysis, deleteRateAnalysis, getRateAnalyses, previewRateAnalysis,
  type Organization, type Project, type RateAnalysis, type RateAnalysisInput,
  type RateAnalysisPreview, type RateResource,
} from '../lib/api'
import './RateAnalysisWorkspace.css'
import { Button, Card, DataTable } from './ui'

const blankResource = (): RateResource => ({
  resource_type: 'material', description: '', unit: 'unit', consumption: '1', rate: '0', wastage_percent: '0',
})
const money = (value: string, currency: string) => `${currency} ${Number(value).toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2})}`

export default function RateAnalysisWorkspace({ user, organization, projects }: {
  user: User; organization: Organization; projects: Project[]
}) {
  const [records, setRecords] = useState<RateAnalysis[]>([])
  const [title, setTitle] = useState('New unit rate')
  const [description, setDescription] = useState('')
  const [unit, setUnit] = useState('m3')
  const [currency, setCurrency] = useState('NPR')
  const [projectId, setProjectId] = useState('')
  const [resources, setResources] = useState<RateResource[]>([blankResource()])
  const [overhead, setOverhead] = useState('0')
  const [profit, setProfit] = useState('0')
  const [tax, setTax] = useState('0')
  const [notes, setNotes] = useState('')
  const [preview, setPreview] = useState<RateAnalysisPreview | null>(null)
  const [previewInput, setPreviewInput] = useState<RateAnalysisInput | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  useEffect(() => {
    let active = true
    getRateAnalyses(user, organization.id)
      .then((rows) => { if (active) setRecords(rows) })
      .catch((err) => { if (active) setError(err instanceof Error ? err.message : 'Could not load rate analysis history') })
    return () => { active = false }
  }, [user, organization.id])

  function invalidatePreview() { setPreview(null); setPreviewInput(null) }
  function updateResource(index: number, key: keyof RateResource, value: string) {
    setResources((rows) => rows.map((row, i) => i === index ? { ...row, [key]: value } : row))
    invalidatePreview()
  }

  function inputData(): RateAnalysisInput {
    return {
      title: title.trim(), item_description: description.trim(), unit, currency: currency.trim().toUpperCase(),
      resources: resources.map((item) => ({ ...item, wastage_percent: item.wastage_percent || '0' })),
      overhead_percent: overhead, profit_percent: profit, tax_percent: tax,
      project_id: projectId ? Number(projectId) : undefined, notes: notes.trim() || undefined,
    }
  }

  async function calculate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault(); setBusy(true); setError(''); setNotice(''); invalidatePreview()
    try {
      const data = inputData()
      const result = await previewRateAnalysis(user, data)
      setPreview(result); setPreviewInput(data)
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not calculate this unit rate') }
    finally { setBusy(false) }
  }

  async function save() {
    if (!previewInput) return
    setBusy(true); setError(''); setNotice('')
    try {
      const record = await createRateAnalysis(user, organization.id, previewInput)
      setRecords((rows) => [record, ...rows]); invalidatePreview(); setNotice('Unit rate saved to your organization history.')
    } catch (err) { setError(err instanceof Error ? err.message : 'Could not save this unit rate') }
    finally { setBusy(false) }
  }

  async function remove(record: RateAnalysis) {
    if (!window.confirm(`Delete “${record.title}” from rate analysis history?`)) return
    setBusy(true); setError('')
    try { await deleteRateAnalysis(user, organization.id, record.id); setRecords((rows) => rows.filter((row) => row.id !== record.id)) }
    catch (err) { setError(err instanceof Error ? err.message : 'Could not delete this rate analysis') }
    finally { setBusy(false) }
  }

  return <section className="projects-panel rate-analysis-panel" id="rate-analysis">
    <div className="section-heading project-heading"><div><p className="eyebrow">SEPARATE COSTING WORKFLOW</p><h2>Rate Analysis</h2><p>Build item-wise unit rates separately from quantity calculations.</p></div><span className="module-count">{records.length} SAVED</span></div>
    <div className="rate-analysis-intro"><strong>Quantity first. Costing separately.</strong><p>Enter resource consumption and local market rates for one unit of work. All percentages are configurable; no government rate or tax is silently assumed.</p></div>
    {error && <div className="alert error" role="alert">{error}</div>}{notice && <div className="alert success" role="status">{notice}</div>}
    <form className="project-form rate-analysis-form" onSubmit={calculate}>
      <div className="form-row"><label>Rate analysis title<input value={title} onChange={(e) => {setTitle(e.target.value);invalidatePreview()}} required minLength={2} maxLength={180}/></label><label>Unit of work<input value={unit} onChange={(e) => {setUnit(e.target.value);invalidatePreview()}} placeholder="m3 / m2 / kg / item" required/></label></div>
      <label>Work item description<textarea value={description} onChange={(e) => {setDescription(e.target.value);invalidatePreview()}} rows={2} placeholder="e.g. Providing and laying RCC concrete in foundation" required minLength={2}/></label>
      <div className="form-row"><label>Project (optional)<select value={projectId} onChange={(e) => {setProjectId(e.target.value);invalidatePreview()}}><option value="">Independent rate analysis</option>{projects.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label><label>Currency<input value={currency} onChange={(e) => {setCurrency(e.target.value);invalidatePreview()}} maxLength={8} required/></label></div>
      <div className="rate-resource-heading"><div><h3>Resource breakdown</h3><p>Consumption per one unit of work × resource rate.</p></div><button type="button" className="outline-button" onClick={() => {setResources((rows) => [...rows,blankResource()]);invalidatePreview()}}>＋ Add resource</button></div>
      {resources.map((resource,index) => <div className="rate-resource-row" key={index}>
        <label>Type<select value={resource.resource_type} onChange={(e) => updateResource(index,'resource_type',e.target.value)}><option value="material">Material</option><option value="labour">Labour</option><option value="equipment">Equipment</option><option value="transport">Transport</option><option value="other">Other</option></select></label>
        <label>Resource<input value={resource.description} onChange={(e) => updateResource(index,'description',e.target.value)} placeholder="Cement / mason / mixer" required/></label>
        <label>Unit<input value={resource.unit} onChange={(e) => updateResource(index,'unit',e.target.value)} placeholder="bag / day / hr" required/></label>
        <label>Consumption<input type="number" min="0.000001" step="any" value={resource.consumption} onChange={(e) => updateResource(index,'consumption',e.target.value)} required/></label>
        <label>Rate<input type="number" min="0" step="any" value={resource.rate} onChange={(e) => updateResource(index,'rate',e.target.value)} required/></label>
        <label>Wastage %<input type="number" min="0" max="100" step="0.01" value={resource.wastage_percent || '0'} onChange={(e) => updateResource(index,'wastage_percent',e.target.value)}/></label>
        <button type="button" className="text-button rate-remove" disabled={resources.length === 1} onClick={() => {setResources((rows) => rows.filter((_,i) => i !== index));invalidatePreview()}}>Remove</button>
      </div>)}
      <p className="rate-method-note">Wastage increases resource consumption. Overhead is applied to direct cost, profit to the cost including overhead, and tax to the subtotal including profit.</p>
      <div className="form-row rate-percentages"><label>Overhead (%)<input type="number" min="0" max="100" step="0.01" value={overhead} onChange={(e) => {setOverhead(e.target.value);invalidatePreview()}}/></label><label>Profit (%)<input type="number" min="0" max="100" step="0.01" value={profit} onChange={(e) => {setProfit(e.target.value);invalidatePreview()}}/></label><label>Tax / VAT (%)<input type="number" min="0" max="100" step="0.01" value={tax} onChange={(e) => {setTax(e.target.value);invalidatePreview()}}/></label></div>
      <label>Notes (optional)<textarea rows={2} value={notes} onChange={(e) => {setNotes(e.target.value);invalidatePreview()}} placeholder="Source of rates, district, fiscal year, specification…"/></label>
      <Button type="submit" disabled={busy}>{busy ? 'Calculating…' : 'Calculate unit rate'} <span>→</span></Button>
    </form>
    {preview && <Card className="rate-result"><div className="rate-result-head"><div><span className="eyebrow">CALCULATED UNIT RATE · V{preview.formula_version}</span><h3>{previewInput?.title}</h3></div><strong>{money(preview.total_rate,currency)} <small>/ {unit}</small></strong></div>
      <DataTable columns={[{key:'label',label:'Cost component'},{key:'amount',label:'Amount',align:'right'}]} rows={[{id:'direct',label:'Direct resource cost',amount:money(preview.direct_cost,currency)},{id:'overhead',label:'Overhead',amount:money(preview.overhead_amount,currency)},{id:'profit',label:'Profit',amount:money(preview.profit_amount,currency)},{id:'tax',label:'Tax / VAT',amount:money(preview.tax_amount,currency)}]} caption="Unit rate breakdown"/>
      <div className="rate-resource-preview">{preview.resources.map((resource,index) => <div key={index}><span>{resource.description} · {resource.effective_consumption} {resource.unit}</span><strong>{money(resource.amount || '0',currency)}</strong></div>)}</div>
      <Button type="button" disabled={busy} onClick={save}>{busy ? 'Saving…' : 'Save unit rate'} <span>→</span></Button>
    </Card>}
    <div className="calculation-history"><div className="calculation-history-head"><div><h3>Saved rate analysis</h3><p>Saved unit rates are private to the creator within this organization.</p></div><span>{records.length} records</span></div>
      {!records.length ? <div className="empty-projects"><span>▤</span><strong>No rate analyses yet</strong><p>Add resource lines and calculate your first unit rate.</p></div> : <div className="calculation-record-list">{records.map((record) => <article className="calculation-record" key={record.id}><div className="project-avatar">▤</div><div className="project-main"><strong>{record.title}</strong><small>{record.item_description} · {record.resources.length} resources · {new Date(record.created_at).toLocaleDateString()}</small></div><div className="calculation-record-value">{money(record.total_rate,record.currency)} <small>/ {record.unit}</small></div><button type="button" className="text-button" disabled={busy} onClick={() => remove(record)}>Delete</button></article>)}</div>}
    </div>
  </section>
}