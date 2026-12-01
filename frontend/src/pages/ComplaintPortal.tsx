import { AlertTriangle, Search, Send } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import Button from '../components/common/Button'
import PageHeader from '../components/layout/PageHeader'
import { complaintService } from '../services/complaintService'
import type { ComplaintTrackingStatus, IntakeResult } from '../types/complaint'
import { CATEGORY_CODES } from '../utils/constants'
import { errMsg, label, shortDate } from '../utils/formatters'

type PortalTab = 'submit' | 'track'

const initialForm = () => ({
  description: '',
  state: '',
  district: '',
  ward: '',
  category: '',
  complaint_date: new Date().toISOString().slice(0, 10),
})

export default function ComplaintPortal() {
  const [tab, setTab] = useState<PortalTab>('submit')
  const [form, setForm] = useState(initialForm)
  const [acknowledged, setAcknowledged] = useState(false)
  const [submission, setSubmission] = useState<IntakeResult | null>(null)
  const [trackingId, setTrackingId] = useState('')
  const [tracking, setTracking] = useState<ComplaintTrackingStatus | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const updateForm = (key: keyof ReturnType<typeof initialForm>, value: string) => {
    setForm((current) => ({ ...current, [key]: value }))
  }

  const submitComplaint = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setTracking(null)
    try {
      const result = await complaintService.create({
        ...form,
        category: form.category || undefined,
        is_synthetic: true,
      })
      setSubmission(result)
      setTrackingId(result.complaint.ref_id)
      setTracking({
        tracking_id: result.complaint.ref_id,
        status: result.complaint.status,
        submitted_on: result.complaint.complaint_date,
        state: result.complaint.state ?? '',
        district: result.complaint.district,
        area: result.complaint.ward,
        category: result.complaint.category,
        resolution_date: result.complaint.resolution_date,
        resolution_action: result.complaint.resolution_action || null,
      })
      setTab('track')
    } catch (e) {
      setError(errMsg(e))
    } finally {
      setBusy(false)
    }
  }

  const trackComplaint = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setTracking(null)
    try {
      setTracking(await complaintService.track(trackingId.trim().toUpperCase()))
    } catch (e) {
      setError(errMsg(e))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <PageHeader
        title="Submit & Track a Demo Complaint"
        subtitle="Try the complaint intake and tracking flow within ComplaintLens AI."
      />

      <div className="mb-4 flex gap-2" role="tablist" aria-label="Complaint portal actions">
        <button type="button" role="tab" aria-selected={tab === 'submit'} onClick={() => { setTab('submit'); setError('') }}
          className={`rounded-lg px-4 py-2 text-sm font-medium ${tab === 'submit' ? 'bg-brand-700 text-white' : 'bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50'}`}>
          <Send className="mr-2 inline" size={15} />Submit demo complaint
        </button>
        <button type="button" role="tab" aria-selected={tab === 'track'} onClick={() => { setTab('track'); setError('') }}
          className={`rounded-lg px-4 py-2 text-sm font-medium ${tab === 'track' ? 'bg-brand-700 text-white' : 'bg-white text-slate-600 ring-1 ring-slate-200 hover:bg-slate-50'}`}>
          <Search className="mr-2 inline" size={15} />Track by ID
        </button>
      </div>

      <div className="card max-w-3xl space-y-4 p-4 md:p-6">
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-3 text-sm text-amber-950">
          <p className="flex items-start gap-2 font-semibold"><AlertTriangle className="mt-0.5 shrink-0" size={17} />Demo only—not sent to a government office</p>
          <p className="mt-1 text-xs leading-5">
            This demo is not connected to a government grievance system. Use fictional examples only. Do not enter names,
            phone numbers, exact addresses, or other personal or sensitive details. Your description is used for classification
            but is not retained; tracking metadata is private to your signed-in account. New submissions start as Open and may
            not receive status updates.
          </p>
        </div>

        {tab === 'submit' ? (
          submission ? (
            <div className="space-y-3">
              <h2 className="text-lg font-semibold text-slate-900">Demo complaint recorded</h2>
              <p className="text-sm text-slate-600">Keep this tracking ID to look up the record in this demo app:</p>
              <div className="rounded-xl border border-teal-200 bg-teal-50 p-4">
                <p className="text-xs font-medium uppercase tracking-wide text-teal-800">Tracking ID</p>
                <p className="mt-1 break-all font-mono text-lg font-bold text-teal-950">{submission.complaint.ref_id}</p>
                <p className="mt-2 text-sm text-teal-900">Current app status: <b>{submission.complaint.status}</b></p>
              </div>
              <p className="text-xs text-slate-500">This record is stored separately from shared analytics and only your signed-in account can track it.</p>
              <Button variant="secondary" onClick={() => { setSubmission(null); setForm(initialForm()); setAcknowledged(false); setTab('submit') }}>
                Submit another demo example
              </Button>
            </div>
          ) : (
            <form className="space-y-4" onSubmit={(event) => { void submitComplaint(event) }}>
              <div>
                <label className="label" htmlFor="portal-description">Complaint description</label>
                <textarea id="portal-description" required minLength={5} maxLength={2000} rows={4} className="input"
                  placeholder="Describe a fictional public-service issue, without identifying anyone."
                  value={form.description} onChange={(event) => updateForm('description', event.target.value)} />
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                <div><label className="label" htmlFor="portal-state">State</label>
                  <input id="portal-state" required maxLength={60} className="input" placeholder="Madhya Pradesh" value={form.state} onChange={(event) => updateForm('state', event.target.value)} /></div>
                <div><label className="label" htmlFor="portal-district">District</label>
                  <input id="portal-district" required minLength={2} maxLength={60} className="input" placeholder="Bhopal" value={form.district} onChange={(event) => updateForm('district', event.target.value)} /></div>
                <div><label className="label" htmlFor="portal-area">Ward / area (not a street address)</label>
                  <input id="portal-area" required maxLength={60} className="input" placeholder="Ashoka Garden" value={form.ward} onChange={(event) => updateForm('ward', event.target.value)} /></div>
                <div><label className="label" htmlFor="portal-category">Service category (optional)</label>
                  <select id="portal-category" className="input" value={form.category} onChange={(event) => updateForm('category', event.target.value)}>
                    <option value="">Let AI suggest</option>
                    {CATEGORY_CODES.map((category) => <option key={category} value={category}>{label(category)}</option>)}
                  </select></div>
                <div><label className="label" htmlFor="portal-date">Complaint date</label>
                  <input id="portal-date" type="date" required className="input" value={form.complaint_date} onChange={(event) => updateForm('complaint_date', event.target.value)} /></div>
              </div>
              <label className="flex items-start gap-2 text-xs leading-5 text-slate-600">
                <input type="checkbox" required checked={acknowledged} onChange={(event) => setAcknowledged(event.target.checked)} className="mt-1" />
                I understand this is a demo, is not submitted to the government, and I will use fictional details only.
              </label>
              <Button type="submit" disabled={busy || !acknowledged}>{busy ? 'Recording demo...' : 'Submit demo complaint'}</Button>
            </form>
          )
        ) : (
          <div className="space-y-4">
            <form className="flex flex-col gap-3 sm:flex-row" onSubmit={(event) => { void trackComplaint(event) }}>
              <div className="flex-1">
                <label className="label" htmlFor="portal-tracking-id">Tracking ID</label>
                <input id="portal-tracking-id" required maxLength={40} className="input font-mono uppercase" placeholder="CL-..."
                  value={trackingId} onChange={(event) => setTrackingId(event.target.value)} />
              </div>
              <Button type="submit" disabled={busy} className="sm:mt-6"><Search size={15} />{busy ? 'Checking...' : 'Check status'}</Button>
            </form>
            {tracking && (
              <section className="rounded-xl border border-slate-200 bg-slate-50 p-4" aria-live="polite">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <div><p className="text-xs text-slate-500">Tracking ID</p><p className="font-mono font-semibold">{tracking.tracking_id}</p></div>
                  <span className={`rounded-full px-3 py-1 text-sm font-semibold ${tracking.status === 'Resolved' ? 'bg-emerald-100 text-emerald-800' : tracking.status === 'Reopened' ? 'bg-red-100 text-red-800' : 'bg-amber-100 text-amber-800'}`}>
                    {tracking.status}
                  </span>
                </div>
                <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
                  <div><dt className="text-xs text-slate-500">Area</dt><dd>{[tracking.area, tracking.district, tracking.state].filter(Boolean).join(', ')}</dd></div>
                  <div><dt className="text-xs text-slate-500">Category</dt><dd>{tracking.category ? label(tracking.category) : 'Not assigned'}</dd></div>
                  <div><dt className="text-xs text-slate-500">Submitted</dt><dd>{shortDate(tracking.submitted_on)}</dd></div>
                  <div><dt className="text-xs text-slate-500">Resolution date</dt><dd>{tracking.resolution_date ? shortDate(tracking.resolution_date) : 'Not recorded'}</dd></div>
                  {tracking.resolution_action && <div className="sm:col-span-2"><dt className="text-xs text-slate-500">Recorded action</dt><dd>{tracking.resolution_action}</dd></div>}
                </dl>
                <p className="mt-3 border-t border-slate-200 pt-3 text-xs text-slate-500">This is the status recorded in ComplaintLens AI only. It is not a government-service status update.</p>
              </section>
            )}
          </div>
        )}
        {error && <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
      </div>
    </>
  )
}
