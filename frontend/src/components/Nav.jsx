import { Link, NavLink, useNavigate } from 'react-router-dom'
import { logout } from '../auth'
import { useEffect, useState } from 'react'
import api from '../api'

export default function Nav() {
  const navigate = useNavigate()
  const [noLeidos, setNoLeidos] = useState(0)

  useEffect(() => {
    api.get('/mensajes/no-leidos/').then(r => setNoLeidos(r.data.no_leidos)).catch(() => {})
  }, [])

  function handleLogout() {
    logout()
    navigate('/login')
  }

  const linkClass = ({ isActive }) =>
    'nav-link' + (isActive ? ' active' : '')

  return (
    <nav className="navbar">
      <Link className="brand" to="/">Club La Tablada</Link>
      <div className="nav-links">
        <NavLink to="/feed" className={linkClass}>Noticias</NavLink>
        <NavLink to="/calendario" className={linkClass}>Calendario</NavLink>
        <NavLink to="/mi-division" className={linkClass}>Mi División</NavLink>
        <NavLink to="/gimnasio" className={linkClass}>Gimnasio</NavLink>
        <NavLink to="/mensajes" className={linkClass} style={{ position: 'relative' }}>
          Mensajes
          {noLeidos > 0 && (
            <span className="badge-notif">{noLeidos}</span>
          )}
        </NavLink>
        <NavLink to="/perfil" className={linkClass}>Mi Perfil</NavLink>
        <span className="sep">|</span>
        <button onClick={handleLogout} className="nav-link btn-link">Salir</button>
      </div>
    </nav>
  )
}
