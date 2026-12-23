import { useEffect, useState } from 'react'
import type { User } from '../lib/api'
import { Button, Card, FormField } from './ui'
import {
  addOrganizationMember,
  getOrganizationMembers,
  removeOrganizationMember,
  updateOrganizationMember,
  type Organization,
  type OrganizationMember,
} from '../lib/api'

type Props = { user: User; organization: Organization }

const roles = ['admin', 'project_manager', 'engineer', 'evaluator', 'report_officer', 'viewer']

export default function TeamMembersPanel({ user, organization }: Props) {
  const [members, setMembers] = useState<OrganizationMember[]>([])
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const canManage = organization.role === 'owner' || organization.role === 'admin'

  useEffect(() => {
    if (!canManage) { setLoading(false); return }
    let active = true
    setLoading(true)
    getOrganizationMembers(user, organization.id)
      .then((rows) => { if (active) setMembers(rows) })
      .catch((reason) => { if (active) setError(reason instanceof Error ? reason.message : 'Could not load team members') })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [user, organization.id, canManage])

  async function handleAdd(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setNotice('')
    setBusy(true)
    const form = new FormData(event.currentTarget)
    try {
      const member = await addOrganizationMember(
        user,
        organization.id,
        String(form.get('email') || '').trim(),
        String(form.get('role') || 'evaluator'),
      )
      setMembers((rows) => [...rows, member])
      event.currentTarget.reset()
      setNotice('Existing Civil Evaluator account added to this organization.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not add team member')
    } finally {
      setBusy(false)
    }
  }

  async function handleRoleChange(member: OrganizationMember, role: string) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const updated = await updateOrganizationMember(user, organization.id, member.id, role)
      setMembers((rows) => rows.map((row) => row.id === updated.id ? updated : row))
      setNotice(`Updated ${updated.full_name}'s role.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update member role')
    } finally {
      setBusy(false)
    }
  }

  async function handleRemove(member: OrganizationMember) {
    if (!window.confirm(`Remove ${member.full_name} from this organization?`)) return
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await removeOrganizationMember(user, organization.id, member.id)
      setMembers((rows) => rows.filter((row) => row.id !== member.id))
      setNotice(`${member.full_name} no longer has access to this organization.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not remove member')
    } finally {
      setBusy(false)
    }
  }

  if (!canManage) return null

  return (
    <Card className="projects-panel team-panel" id="team">
      <div className="section-heading project-heading">
        <div>
          <p className="eyebrow">ORGANIZATION ACCESS CONTROL</p>
          <h2>Team & members</h2>
          <p>Add existing Civil Evaluator users and manage their organization roles.</p>
        </div>
        <span className="module-count">{members.length} MEMBERS</span>
      </div>
      {error && <div className="alert error">{error}</div>}
      {notice && <div className="alert success">{notice}</div>}
      {canManage && <form className="project-form" onSubmit={handleAdd}>
        <div className="form-row">
          <FormField label="Registered user email" required><input name="email" type="email" placeholder="engineer@company.com" required /></FormField>
          <FormField label="Organization role"><select name="role" defaultValue="evaluator">{roles.filter((role) => role !== 'admin' || organization.role === 'owner').map((role) => <option key={role} value={role}>{role.replace('_', ' ')}</option>)}</select></FormField>
        </div>
        <p className="dimension-caption">The person must first create and verify their Civil Evaluator account. Email invitations for people who have not registered will be added in a later workflow.</p>
        <Button disabled={busy} type="submit">{busy ? 'Adding…' : 'Add team member'} <span>＋</span></Button>
      </form>}
      {loading ? <div className="empty-projects"><strong>Loading team…</strong></div> :
        !members.length ? <div className="empty-projects"><strong>No team members found</strong></div> :
        <div className="document-list">
          {members.map((member) => (
            <article className="document-row" key={member.id}>
              <span className="user-avatar small">{member.full_name.slice(0, 1).toUpperCase()}</span>
              <div className="project-main">
                <strong>{member.full_name}</strong>
                <small>{member.email} · {member.status}</small>
              </div>
              {canManage && member.role !== 'owner' ? (
                <>
                  <select aria-label={`Role for ${member.full_name}`} value={member.role} disabled={busy} onChange={(event) => handleRoleChange(member, event.target.value)}>
                    {roles.filter((role) => role !== 'admin' || organization.role === 'owner').map((role) => <option key={role} value={role}>{role.replace('_', ' ')}</option>)}
                  </select>
                  <Button variant="text" disabled={busy} onClick={() => handleRemove(member)}>Remove</Button>
                </>
              ) : <span className="status-pill">{member.role}</span>}
            </article>
          ))}
        </div>}
    </Card>
  )
}
