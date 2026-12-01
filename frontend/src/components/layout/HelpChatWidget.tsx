import { Bot, MessageCircle, Send, X } from 'lucide-react'
import { FormEvent, useState } from 'react'
import { Link } from 'react-router-dom'

type Message = {
  id: number
  from: 'assistant' | 'user'
  text: string
  action?: { label: string; to: string }
}

const suggestions = [
  'How do I upload a CSV?',
  'How do I add a complaint?',
  'What does the dashboard show?',
]

function getAnswer(question: string): Omit<Message, 'id' | 'from'> {
  const q = question.toLowerCase()

  if (/(csv|upload|file|dataset|डेटा|अपलोड)/i.test(q)) {
    return {
      text: 'Open Dataset & Processing from the sidebar. Choose a CSV with description, district, ward, and complaint_date columns, then select Upload & analyze. You can also load the synthetic demo dataset there. Please remove personal information before uploading.',
      action: { label: 'Go to Dataset & Processing', to: '/dashboard/upload' },
    }
  }
  if (/(new complaint|add complaint|create complaint|submit complaint|complaint kaise|शिकायत|complaint enter)/i.test(q)) {
    return {
      text: 'Open Submit / Track Demo. Enter a fictional complaint and its state, district, ward/area, and date; the app will generate a tracking ID. This is only recorded in ComplaintLens AI, not sent to government. Do not enter names, phone numbers, or exact addresses.',
      action: { label: 'Submit / Track Demo', to: '/dashboard/complaint-portal' },
    }
  }
  if (/(map|area|location|hotspot|ward|जगह|नक्शा)/i.test(q)) {
    return {
      text: 'The Overview page includes the hotspot map. Select an area to inspect complaint analytics. The map searches for places, but complaint counts come only from the dataset you loaded; place search does not fetch city complaint records.',
      action: { label: 'Open Overview', to: '/dashboard' },
    }
  }
  if (/(root cause|root-cause|कारण|cause|hypothes)/i.test(q)) {
    return {
      text: 'Root-Cause Intelligence groups recurring issues and presents possible causes with supporting evidence. These are hypotheses, not confirmed findings. Review them as a human and record whether each needs revision, is accepted, or is rejected.',
      action: { label: 'Open Root-Cause Intelligence', to: '/dashboard/root-cause' },
    }
  }
  if (/(repeat|reopen|बार बार|दोबारा)/i.test(q)) {
    return {
      text: 'Repeat Complaints shows recurrence patterns and resolution-quality indicators from the records currently loaded. Use it to identify service or area patterns—not to rank or blame individuals.',
      action: { label: 'Open Repeat Complaints', to: '/dashboard/repeat' },
    }
  }
  if (/(action|intervention|prevent|रोकथाम)/i.test(q)) {
    return {
      text: 'Use Preventive Actions to review suggested steps, and Intervention Impact to record an intervention and compare complaint recurrence before and after. A before/after comparison shows association, not proof that the action caused the change.',
      action: { label: 'Open Preventive Actions', to: '/dashboard/actions' },
    }
  }
  if (/(dashboard|overview|start|शुरू|कैसे use|how.*work)/i.test(q)) {
    return {
      text: 'Start on Overview to see complaint totals, trends, repeat rates, and the hotspot map. Load or upload data from Dataset & Processing, review individual records in Grievance Explorer, then inspect recurring patterns and possible causes.',
      action: { label: 'Open Overview', to: '/dashboard' },
    }
  }

  return {
    text: 'I can guide you through the dashboard, CSV uploads, adding complaints, the hotspot map, repeat patterns, root-cause review, and preventive actions. What would you like help with?',
  }
}

export default function HelpChatWidget() {
  const [open, setOpen] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 0,
      from: 'assistant',
      text: 'Hi! I can help you use ComplaintLens AI. Ask me about uploading a CSV, adding a complaint, or understanding the dashboard.',
    },
  ])

  const ask = (text: string) => {
    const trimmed = text.trim()
    if (!trimmed) return
    const answer = getAnswer(trimmed)
    setMessages((current) => [
      ...current,
      { id: Date.now(), from: 'user', text: trimmed },
      { id: Date.now() + 1, from: 'assistant', ...answer },
    ])
    setQuestion('')
  }

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    ask(question)
  }

  return (
    <div className="fixed bottom-5 right-5 z-50">
      {open && (
        <section
          aria-label="ComplaintLens AI help chat"
          className="mb-3 flex h-[min(34rem,calc(100vh-7rem))] w-[min(23rem,calc(100vw-2.5rem))] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl"
        >
          <header className="flex items-center justify-between bg-slate-900 px-4 py-3 text-white">
            <div className="flex items-center gap-2">
              <span className="grid h-9 w-9 place-items-center rounded-full bg-teal-500/20 text-teal-300"><Bot size={20} /></span>
              <div>
                <h2 className="text-sm font-semibold">ComplaintLens Help</h2>
                <p className="text-xs text-slate-300">Guidance for using the dashboard</p>
              </div>
            </div>
            <button type="button" onClick={() => setOpen(false)} aria-label="Close help chat" className="rounded-lg p-2 text-slate-300 hover:bg-white/10 hover:text-white">
              <X size={18} />
            </button>
          </header>

          <div className="flex-1 space-y-3 overflow-y-auto bg-slate-50 p-3" aria-live="polite">
            {messages.map((message) => (
              <div key={message.id} className={`flex ${message.from === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[90%] rounded-2xl px-3 py-2 text-sm leading-5 ${message.from === 'user' ? 'rounded-br-sm bg-teal-700 text-white' : 'rounded-bl-sm border border-slate-200 bg-white text-slate-700'}`}>
                  <p>{message.text}</p>
                  {message.action && (
                    <Link
                      to={message.action.to}
                      onClick={() => setOpen(false)}
                      className="mt-2 inline-flex rounded-lg bg-teal-50 px-2.5 py-1.5 text-xs font-semibold text-teal-800 hover:bg-teal-100"
                    >
                      {message.action.label}
                    </Link>
                  )}
                </div>
              </div>
            ))}
            {messages.length === 1 && (
              <div className="flex flex-wrap gap-2 pt-1">
                {suggestions.map((suggestion) => (
                  <button key={suggestion} type="button" onClick={() => ask(suggestion)} className="rounded-full border border-teal-200 bg-white px-3 py-1.5 text-left text-xs text-teal-800 hover:bg-teal-50">
                    {suggestion}
                  </button>
                ))}
              </div>
            )}
          </div>

          <form onSubmit={submit} className="flex items-center gap-2 border-t border-slate-200 bg-white p-3">
            <label className="sr-only" htmlFor="help-chat-question">Ask how to use ComplaintLens AI</label>
            <input
              id="help-chat-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask how to use the app..."
              className="min-w-0 flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
            />
            <button type="submit" disabled={!question.trim()} aria-label="Send message" className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-teal-700 text-white hover:bg-teal-800 disabled:cursor-not-allowed disabled:opacity-50">
              <Send size={16} />
            </button>
          </form>
        </section>
      )}
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        aria-label={open ? 'Close help chat' : 'Open ComplaintLens help chat'}
        aria-expanded={open}
        className="ml-auto flex items-center gap-2 rounded-full bg-teal-700 px-4 py-3 text-sm font-semibold text-white shadow-lg transition hover:bg-teal-800 focus:outline-none focus:ring-4 focus:ring-teal-200"
      >
        {open ? <X size={19} /> : <MessageCircle size={19} />}
        <span>{open ? 'Close help' : 'AI Help'}</span>
      </button>
    </div>
  )
}
