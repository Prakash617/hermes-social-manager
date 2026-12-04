import Link from 'next/link'
import { useRouter } from 'next/router'

export default function Layout({ children }) {
  const router = useRouter()
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('hm_token') : null
  const username = typeof localStorage !== 'undefined' ? localStorage.getItem('hm_user') : null

  if (!token) {
    return children
  }

  return (
    <div className="app">
      <nav className="topbar">
        <Link href="/">Hermes Social Manager</Link>
        <div className="user">{username}</div>
        <button onClick={() => { localStorage.clear(); router.push('/login') }}>Sign out</button>
      </nav>
      <div className="layout">
        <aside className="sidebar">
          <ul>
            <li><Link href="/" className={router.pathname === '/' ? 'active' : ''}>Overview</Link></li>
            <li><Link href="/projects" className={router.pathname === '/projects' ? 'active' : ''}>Projects</Link></li>
            <li><Link href="/social-accounts" className={router.pathname === '/social-accounts' ? 'active' : ''}>Social Accounts</Link></li>
          </ul>
        </aside>
        <main className="content">{children}</main>
      </div>
    </div>
  )
}
