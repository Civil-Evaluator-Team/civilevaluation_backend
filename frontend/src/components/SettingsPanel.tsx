import { useState } from 'react'
import { updateProfile } from 'firebase/auth'
import type { User } from 'firebase/auth'
import { updateOrganizationSettings, updateUserProfile, type Organization } from '../lib/api'

type Props = {
  user: User
  organization: Organization
  onOrganizationUpdated: (organization: Organization) => void
}

export default function SettingsPanel({ user, organization, onOrganizationUpdated }: Props) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  async function saveProfile(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    const form = new FormData(event.currentTarget)
    const fullName = String(form.get('full_name') || '').trim()
    const phone = String(form.get('phone') || '').trim()
    try {
      await updateProfile(user, { displayName: fullName })
      await user.getIdToken(true)
      await updateUserProfile(user, { full_name: fullName, phone })
      setNotice('Your user profile has been updated.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update profile')
    } finally {
      setBusy(false)
    }
  }

  async function saveOrganization(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    const form = new FormData(event.currentTarget)
    const value = (key: string) => String(form.get(key) || '').trim()
    try {
      const updated = await updateOrganizationSettings(user, organization.id, {
        name: value('name'),
        legal_name: value('legal_name') || undefined,
        registration_number: value('registration_number') || undefined,
        email: value('email') || undefined,
        phone: value('phone') || undefined,
        address: value('address') || undefined,
      })
      onOrganizationUpdated(updated)
      setNotice('Organization settings have been saved.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update organization')
    } finally {
      setBusy(false)
    }
  }

  const canEditOrganization = organization.role === 'owner' || organization.role === 'admin'

  return (
    <section className="projects-panel settings-panel" id="settings">
      <div className="section-heading project-heading">
        <div>
          <p className="eyebrow">PROFILE & WORKSPACE CONFIGURATION</p>
          <h2>Settings</h2>
          <p>Maintain your personal profile and organization details.</p>
        </div>
      </div>
      {error && <div className="alert error">{error}</div>}
      {notice && <div className="alert success">{notice}</div>}
      <div className="finance-forms">
        <form className="project-form" onSubmit={saveProfile}>
          <h3>User profile</h3>
          <label>Full name<input name="full_name" defaultValue={user.displayName || ''} required minLength={2} maxLength={150}/></label>
          <label>Email address<input value={user.email || ''} readOnly disabled/></label>
          <label>Phone number<input name="phone" defaultValue={user.phoneNumber || ''} placeholder="+977…"/></label>
          <button className="primary-button compact" disabled={busy}>{busy ? 'Saving…' : 'Save profile'}</button>
        </form>
        <form className="project-form" onSubmit={saveOrganization}>
          <h3>Organization settings</h3>
          <label>Organization name<input name="name" defaultValue={organization.name} required minLength={2} disabled={!canEditOrganization}/></label>
          <label>Legal name<input name="legal_name" defaultValue={organization.legal_name || ''} disabled={!canEditOrganization}/></label>
          <label>Registration number<input name="registration_number" defaultValue={organization.registration_number || ''} disabled={!canEditOrganization}/></label>
          <label>Organization email<input name="email" type="email" defaultValue={organization.email || ''} disabled={!canEditOrganization}/></label>
          <label>Work phone<input name="phone" defaultValue={organization.phone || ''} disabled={!canEditOrganization}/></label>
          <label>Office address<textarea name="address" rows={2} defaultValue={organization.address || ''} disabled={!canEditOrganization}/></label>
          {canEditOrganization && <button className="primary-button compact" disabled={busy}>{busy ? 'Saving…' : 'Save organization'}</button>}
          {!canEditOrganization && <p className="dimension-caption">Only organization owners and admins can change organization settings.</p>}
        </form>
      </div>
    </section>
  )
}
