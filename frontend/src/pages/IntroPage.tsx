import { ArrowRight, BarChart3, BrainCircuit, Database, MapPin, Search, ShieldCheck, Upload } from 'lucide-react'
import { Link, useLocation } from 'react-router-dom'
import Button from '../components/common/Button'
import ProfileId from '../components/layout/ProfileId'

const flow = [
  { icon: Upload, step: '01', title: 'Upload complaints', text: 'Import a de-identified CSV or load the synthetic demo dataset.' },
  { icon: Database, step: '02', title: 'Structure the data', text: 'Clean descriptions, locations, dates, departments and complaint statuses.' },
  { icon: BrainCircuit, step: '03', title: 'AI identifies patterns', text: 'Detect recurring issues, urgency, categories and geographic hotspots.' },
  { icon: MapPin, step: '04', title: 'Act on insights', text: 'View root-cause hypotheses and evidence-based preventive actions.' },
]

export default function IntroPage() {
  const location = useLocation()
  const requestedDestination = (location.state as { continueTo?: unknown } | null)?.continueTo
  const dashboardPath = typeof requestedDestination === 'string'
    && (requestedDestination === '/dashboard' || requestedDestination.startsWith('/dashboard/'))
    ? requestedDestination
    : '/dashboard'

  return (
    <main className="relative min-h-screen overflow-hidden">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_78%_18%,rgba(55,200,183,.12),transparent_30rem)]" />
      <nav className="relative mx-auto flex max-w-7xl items-center justify-between px-5 py-5 md:px-8">
        <div className="flex items-center gap-3">
          <div className="grid h-10 w-10 place-items-center rounded-xl border border-brand-600/30 bg-brand-50">
            <img src="/logo.svg" alt="" className="h-6 w-6" />
          </div>
          <div>
            <p className="font-semibold text-white">ComplaintLens <span className="text-brand-700">AI</span></p>
            <p className="text-[10px] uppercase tracking-[0.2em] text-slate-500">Public Grievance Intelligence</p>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <ProfileId />
          <Link to={dashboardPath}><Button variant="secondary">Open dashboard</Button></Link>
        </div>
      </nav>

      <section className="relative mx-auto grid max-w-7xl items-center gap-10 px-5 pb-14 pt-10 md:px-8 lg:grid-cols-[1.1fr_.9fr] lg:pt-16">
        <div>
          <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-brand-600/20 bg-brand-50 px-3 py-1 text-xs font-medium text-brand-700">
            <ShieldCheck size={14} /> Evidence-led grievance intelligence
          </div>
          <h1 className="max-w-3xl text-4xl font-semibold leading-[1.08] tracking-tight text-white md:text-6xl">
            From repeated complaints to <span className="text-brand-700">clear action.</span>
          </h1>
          <p className="mt-6 max-w-2xl text-base leading-7 text-slate-400 md:text-lg">
            ComplaintLens AI helps teams understand what citizens are facing, where problems are concentrated,
            why issues recur and which interventions can prevent the next complaint.
          </p>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to={dashboardPath}><Button className="px-5 py-3">Explore the dashboard <ArrowRight size={16} /></Button></Link>
          </div>
          <div className="mt-8 grid max-w-xl grid-cols-3 gap-3">
            {[['Area-level', 'Hotspot analysis'], ['Pattern', 'Repeat detection'], ['Decision', 'AI assistance']].map(([title, text]) => (
              <div key={title} className="border-l border-slate-700 pl-3">
                <p className="text-sm font-semibold text-white">{title}</p>
                <p className="mt-1 text-xs text-slate-500">{text}</p>
              </div>))}
          </div>
        </div>

        <div className="relative mx-auto w-full max-w-xl">
          <div className="absolute -inset-8 rounded-full bg-brand-600/[0.04] blur-3xl" />
          <div className="card relative overflow-hidden p-4">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <p className="text-xs text-slate-500">Illustrative map preview</p>
                <p className="mt-1 text-base font-semibold">Bhopal demo example</p>
              </div>
              <span className="rounded-full border border-amber-500/20 bg-amber-500/10 px-2.5 py-1 text-xs text-amber-200">Synthetic example</span>
            </div>
            <div className="relative h-72 overflow-hidden rounded-xl border border-slate-700 bg-[#091524]">
              <div className="absolute inset-0 opacity-30 [background-image:linear-gradient(rgba(91,139,153,.18)_1px,transparent_1px),linear-gradient(90deg,rgba(91,139,153,.18)_1px,transparent_1px)] [background-size:24px_24px]" />
              <svg viewBox="0 0 520 340" className="absolute inset-0 h-full w-full" aria-label="Stylized complaint hotspot map">
                <path d="M85 86 C155 35 225 44 275 82 C345 118 447 92 464 172 C479 244 410 296 328 278 C246 260 188 306 111 264 C45 228 29 133 85 86Z"
                  fill="#0e2634" stroke="#2b5e69" strokeWidth="2" />
                <path d="M104 130 C178 112 208 146 232 198 M232 198 C284 172 324 164 388 206 M232 198 C211 238 180 260 126 243"
                  fill="none" stroke="#31596a" strokeWidth="3" />
                {[{ x: 170, y: 118, r: 20, c: '#f7c86b' }, { x: 278, y: 174, r: 29, c: '#ef6b73' }, { x: 355, y: 224, r: 18, c: '#f7c86b' }, { x: 378, y: 128, r: 14, c: '#55d6a8' }].map((p, i) => (
                  <g key={i}><circle cx={p.x} cy={p.y} r={p.r} fill={p.c} fillOpacity=".12" /><circle cx={p.x} cy={p.y} r={Math.max(5, p.r / 3)} fill={p.c} fillOpacity=".9" /></g>
                ))}
              </svg>
              <div className="absolute left-[52%] top-[47%] rounded-lg border border-red-300/20 bg-[#101e30]/95 px-3 py-2 shadow-xl">
                <p className="text-xs font-semibold text-red-300">Example hotspot</p>
                <p className="mt-0.5 text-[10px] text-slate-400">Ashoka Garden area</p>
              </div>
            </div>
            <div className="mt-3 grid grid-cols-3 gap-2">
              {[['Dataset', 'Synthetic'], ['Location', 'Bhopal'], ['Actual stats', 'After upload']].map(([label, value]) => (
                <div key={label} className="rounded-lg border border-slate-800 bg-slate-900/40 p-2.5">
                  <p className="text-[10px] text-slate-500">{label}</p><p className="mt-1 text-lg font-semibold">{value}</p>
                </div>))}
            </div>
            <p className="mt-3 text-xs text-slate-500">Illustration only. The downloadable Bhopal demo file contains generated complaints, not official records.</p>
          </div>
        </div>
      </section>

      <section className="relative border-y border-slate-800/80 bg-slate-900/20">
        <div className="mx-auto max-w-7xl px-5 py-14 md:px-8">
          <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
            <div><p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand-700">How it works</p><h2 className="mt-2 text-2xl font-semibold md:text-3xl">A complete complaint intelligence workflow</h2></div>
            <Search size={28} className="text-slate-600" />
          </div>
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-4">
            {flow.map(({ icon: Icon, step, title, text }) => (
              <article key={step} className="card p-5">
                <div className="flex items-center justify-between"><div className="grid h-9 w-9 place-items-center rounded-lg bg-brand-50 text-brand-700"><Icon size={18} /></div><span className="text-xs font-semibold text-slate-600">{step}</span></div>
                <h3 className="mt-5 font-semibold">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-500">{text}</p>
              </article>))}
          </div>
        </div>
      </section>

      <footer className="relative mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-5 py-6 text-xs text-slate-500 md:px-8">
        <span>ComplaintLens AI · Responsible analytics for public grievance teams</span>
        <span className="text-center font-medium text-slate-400">Made with ❤️ &amp; ☕️ by Vishal Fulbandhe</span>
        <span className="flex items-center gap-2"><BarChart3 size={13} /> Built for evidence-based decisions</span>
      </footer>
    </main>
  )
}
