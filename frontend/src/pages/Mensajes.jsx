import { useEffect, useState } from 'react'
import api from '../api'

export default function Mensajes() {
  const [msgs, setMsgs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/mensajes/').then(r => setMsgs(r.data.results ?? r.data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="loading">Cargando…</p>

  return (
    <div>
      <h1 className="page-title">Mensajes</h1>
      {msgs.length === 0
        ? <div className="card empty-state"><p>✉️</p><p>No tenés mensajes recibidos.</p></div>
        : msgs.map(m => (
          <div className="card" key={m.id} style={m.leido ? {} : { borderLeft: '3px solid #1a4c2e' }}>
            <div className="msg-header">
              <div style={{ display: 'flex', gap: '.5rem', alignItems: 'center' }}>
                {!m.leido && <span className="badge badge-green" style={{ fontSize: '.7rem' }}>Nuevo</span>}
                <strong>{m.autor.nombre_completo}</strong>
                <span className="muted" style={{ fontSize: '.8rem' }}>· {m.autor.rol_club}</span>
              </div>
              <span className="muted" style={{ fontSize: '.78rem' }}>
                {new Date(m.fecha).toLocaleString('es-AR')}
              </span>
            </div>
            <p style={{ lineHeight: 1.65, whiteSpace: 'pre-wrap', marginTop: '.4rem' }}>{m.contenido}</p>
          </div>
        ))
      }
    </div>
  )
}
