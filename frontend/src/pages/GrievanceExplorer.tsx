import { Plus } from 'lucide-react'
import { useState } from 'react'
import Button from '../components/common/Button'
import EmptyState, { ErrorState } from '../components/common/EmptyState'
import Loader from '../components/common/Loader'
import Modal from '../components/common/Modal'
import ComplaintDetails from '../components/grievances/ComplaintDetails'
import ComplaintFilters, { type FilterState } from '../components/grievances/ComplaintFilters'
import ComplaintTable from '../components/grievances/ComplaintTable'
import IntakeForm from '../components/grievances/IntakeForm'
import PageHeader from '../components/layout/PageHeader'
import { useFilterOptions } from '../hooks/useDashboard'
import { useComplaints } from '../hooks/useComplaints'

export default function GrievanceExplorer() {
  const [f, setF] = useState<FilterState>({})
  const [page, setPage] = useState(1)
  const [sel, setSel] = useState<string | null>(null)
  const [intake, setIntake] = useState(false)
  const { data, loading, error, reload } = useComplaints({ ...f, page, page_size: 20 })
  const { data: opts, reload: reloadOpts } = useFilterOptions()
  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1
  return (
    <>
      <PageHeader title="Grievance Explorer" subtitle="Browse complaints, inspect similar complaints across Hindi/English/Hinglish, and submit new grievances."
        actions={<Button onClick={() => setIntake(true)}><Plus size={16} /> New complaint</Button>} />
      <ComplaintFilters value={f} onChange={(v) => { setF(v); setPage(1) }} options={opts} showStatus showSearch />
      {loading && <Loader />}
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && !data.items.length && <EmptyState title="No complaints found" hint="Adjust filters or load a dataset." />}
      {data && data.items.length > 0 && (
        <>
          <ComplaintTable items={data.items} onSelect={(c) => setSel(c.ref_id)} />
          <div className="mt-3 flex items-center justify-between text-sm">
            <span className="text-slate-500">{data.total.toLocaleString('en-IN')} complaints · page {page} of {pages}</span>
            <div className="flex gap-2"><Button variant="secondary" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</Button>
              <Button variant="secondary" disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</Button></div>
          </div>
        </>)}
      {sel && <Modal wide title="Complaint details" onClose={() => setSel(null)}><ComplaintDetails refId={sel} onChanged={reload} /></Modal>}
      {intake && <Modal title="Smart grievance intake" onClose={() => setIntake(false)}><IntakeForm options={opts} onDone={() => { reload(); reloadOpts() }} /></Modal>}
    </>
  )
}
