import { useEffect, useMemo, useState } from 'react'
import type { User } from 'firebase/auth'
import {
  createReport,
  generateReport,
  getReportDownloadUrl,
  getReports,
  issueReport,
  updateReport,
  type Organization,
  type Property,
  type ReportRecord,
  type Valuation,
} from '../lib/api'

type Props = {
  user: User
  organization: Organization
  properties: Property[]
  valuations: Valuation[]
}

export default function ReportsPanel({ user, organization, properties, valuations }: Props) {
  const [reports, setReports] = useState<ReportRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [busyId, setBusyId] = useState<number | null>(null)
  const [busy, setBusy] = useState(false)
  const [search, setSearch] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [editingReportId, setEditingReportId] = useState<number | null>(null)
  const [draftReportNumber, setDraftReportNumber] = useState('')
  const canWrite = ['owner', 'admin', 'project_manager', 'engineer', 'evaluator', 'report_officer'].includes(organization.role)
  const canIssue = ['owner', 'admin', 'project_manager', 'report_officer'].includes(organization.role)

  useEffect(() => {
    let active = true
    setLoading(true)
    getReports(user, organization.id)
      .then((rows) => { if (active) setReports(rows) })
      .catch((reason) => { if (active) setError(reason instanceof Error ? reason.message : 'Could not load reports') })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [user, organization.id])

  const filteredReports = useMemo(() => {
    const term = search.trim().toLowerCase()
    if (!term) return reports
    return reports.filter((report) => {
      const propertyName = properties.find((property) => property.id === report.property_id)?.name || ''
      return report.report_number.toLowerCase().includes(term) || propertyName.toLowerCase().includes(term) || report.status.toLowerCase().includes(term)
    })
  }, [reports, properties, search])

  async function handleCreate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    setBusy(true)
    const form = new FormData(event.currentTarget)
    try {
      const report = await createReport(user, organization.id, {
        property_id: Number(form.get('property_id')),
        valuation_record_id: form.get('valuation_record_id') ? Number(form.get('valuation_record_id')) : undefined,
        report_number: String(form.get('report_number') || '').trim() || undefined,
      })
      setReports((rows) => [report, ...rows])
      event.currentTarget.reset()
      setNotice('Draft report created. Generate its PDF when the source information is ready.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not create report')
    } finally {
      setBusy(false)
    }
  }

  async function handleIssue(reportId: number) {
    setBusyId(reportId)
    setError('')
    setNotice('')
    try {
      const updated = await issueReport(user, reportId)
      setReports((rows) => rows.map((row) => row.id === updated.id ? updated : row))
      setNotice(`Report ${updated.report_number} has been issued.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not issue report')
    } finally {
      setBusyId(null)
    }
  }

  async function handleUpdateReport(event: React.FormEvent<HTMLFormElement>, reportId: number) {
    event.preventDefault()
    setBusyId(reportId)
    setError('')
    setNotice('')
    try {
      const updated = await updateReport(user, reportId, draftReportNumber.trim())
      setReports((rows) => rows.map((row) => row.id === updated.id ? updated : row))
      setEditingReportId(null)
      setNotice('Report details updated. Generate the PDF again to export the latest version.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update report')
    } finally {
      setBusyId(null)
    }
  }

  async function handleGenerate(reportId: number) {
    setBusyId(reportId)
    setError('')
    setNotice('')
    try {
      const updated = await generateReport(user, reportId)
      setReports((rows) => rows.map((row) => row.id === updated.id ? updated : row))
      setNotice(`PDF generated for ${updated.report_number}.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not generate PDF')
    } finally {
      setBusyId(null)
    }
  }

  async function handleDownload(reportId: number) {
    setBusyId(reportId)
    setError('')
    try {
      const url = await getReportDownloadUrl(user, reportId)
      window.open(url, '_blank', 'noopener,noreferrer')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not download report')
    } finally {
      setBusyId(null)
    }
  }

  return (
    <section className="projects-panel report-panel" id="reports">
      <div className="section-heading project-heading">
        <div>
          <p className="eyebrow">REPORT GENERATION & EXPORT</p>
          <h2>Evaluation reports</h2>
          <p>Create report records, generate property evaluation PDFs and securely download issued files.</p>
        </div>
        <span className="module-count">{reports.length} REPORTS</span>
      </div>
      {error && <div className="alert error">{error}</div>}
      {notice && <div className="alert success">{notice}</div>}
      {canWrite && <form className="project-form" onSubmit={handleCreate}>
        <div className="form-row">
          <label>Property
            <select name="property_id" required defaultValue="">
              <option value="" disabled>Select property</option>
              {properties.map((property) => <option key={property.id} value={property.id}>{property.name}</option>)}
            </select>
          </label>
          <label>Valuation record <span className="optional">Optional</span>
            <select name="valuation_record_id" defaultValue="">
              <option value="">No valuation linked</option>
              {valuations.map((valuation) => (
                <option key={valuation.id} value={valuation.id}>
                  #{valuation.id} · {new Date(valuation.valuation_date).toLocaleDateString()} · {Number(valuation.total_value).toLocaleString()} {valuation.currency}
                </option>
              ))}
            </select>
          </label>
        </div>
        <label>Report number <span className="optional">Leave blank to generate automatically</span>
          <input name="report_number" placeholder="e.g. CE-2026-001" maxLength={80} />
        </label>
        <button className="primary-button" disabled={busy || !properties.length}>
          {busy ? 'Creating…' : 'Create draft report'} <span>→</span>
        </button>
      </form>}
      <div className="report-toolbar">
        <label>Search reports
          <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search by report number, property or status" />
        </label>
      </div>
      {loading ? <div className="empty-projects"><strong>Loading reports…</strong></div> :
        !filteredReports.length ? <div className="empty-projects"><span>▥</span><strong>{reports.length ? 'No matching reports' : 'No reports created'}</strong><p>Create a draft report to generate a PDF evaluation document.</p></div> :
        <div className="document-list">
          {filteredReports.map((report) => (
            <article className="document-row" key={report.id}>
              <span className="document-icon">PDF</span>
              <div className="project-main">
                <strong>{report.report_number}</strong>
                <small>{properties.find((property) => property.id === report.property_id)?.name || `Property #${report.property_id}`} · Version {report.version} · {report.status}</small>
              </div>
              {canWrite && editingReportId === report.id ? (
                <form className="report-edit-form" onSubmit={(event) => handleUpdateReport(event, report.id)}>
                  <input aria-label="Report number" value={draftReportNumber} onChange={(event) => setDraftReportNumber(event.target.value)} maxLength={80} required />
                  <button className="text-button" disabled={busyId === report.id}>Save</button>
                  <button className="text-button" type="button" onClick={() => setEditingReportId(null)}>Cancel</button>
                </form>
              ) : canWrite && report.status !== 'issued' ? (
                <button className="text-button" onClick={() => { setEditingReportId(report.id); setDraftReportNumber(report.report_number) }}>Edit</button>
              ) : null}
              {canIssue && report.status === 'generated' && <button className="text-button" disabled={busyId === report.id} onClick={() => handleIssue(report.id)}>Issue report</button>}
              {canWrite && report.status === 'draft' ? (
                <button className="text-button" disabled={busyId === report.id} onClick={() => handleGenerate(report.id)}>
                  {busyId === report.id ? 'Working…' : 'Generate PDF'}
                </button>
              ) : null}
              {(report.status === 'generated' || report.status === 'issued') && <button className="text-button" disabled={busyId === report.id} onClick={() => handleDownload(report.id)}>Download ↗</button>}
            </article>
          ))}
        </div>
      }
    </section>
  )
}
