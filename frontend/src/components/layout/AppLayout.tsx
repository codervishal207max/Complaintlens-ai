import { Outlet } from 'react-router-dom'
import Header from './Header'
import HelpChatWidget from './HelpChatWidget'
import Sidebar from './Sidebar'

export default function AppLayout() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <Header />
        <main className="mx-auto w-full max-w-7xl flex-1 p-4 md:p-6"><Outlet /></main>
      </div>
      <HelpChatWidget />
    </div>
  )
}
