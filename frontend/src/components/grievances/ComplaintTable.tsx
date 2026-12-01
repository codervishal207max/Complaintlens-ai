import type { Complaint } from '../../types/complaint'
import { label, shortDate } from '../../utils/formatters'

const badge = (s: string) => s === 'Resolved' ? 'bg-emerald-100 text-emerald-800' : s === 'Reopened' ? 'bg-red-100 text-red-800' : 'bg-amber-100 text-amber-800'

export default function ComplaintTable({ items, onSelect }: { items: Complaint[]; onSelect: (c: Complaint) => void }) {
  return (
    <div className="card overflow-x-auto">
      <table className="min-w-full divide-y divide-slate-200">
        <thead><tr>{['ID', 'Description', 'Service', 'Location', 'Date', 'Status'].map((h) => <th key={h} className="th">{h}</th>)}</tr></thead>
        <tbody className="divide-y divide-slate-100">
          {items.map((c) => (
            <tr key={c.ref_id} tabIndex={0} onClick={() => onSelect(c)} onKeyDown={(e) => e.key === 'Enter' && onSelect(c)} className="cursor-pointer hover:bg-slate-50">
              <td className="td whitespace-nowrap text-xs text-slate-500">{c.ref_id}</td>
              <td className="td max-w-md">{c.description}<span className="ml-2 text-xs text-slate-400">{c.language}</span></td>
              <td className="td whitespace-nowrap">{label(c.category)}</td>
              <td className="td whitespace-nowrap">{c.ward}, {c.district}</td>
              <td className="td whitespace-nowrap">{shortDate(c.complaint_date)}</td>
              <td className="td"><span className={`rounded-full px-2 py-0.5 text-xs ${badge(c.status)}`}>{c.status}</span></td>
            </tr>))}
        </tbody>
      </table>
    </div>
  )
}
