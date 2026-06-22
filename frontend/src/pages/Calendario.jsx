import { useEffect, useState } from 'react'
import api from '../api'

export default function Calendario() {
  const [proximos, setProximos] = useState([])
  const [jugados, setJugados] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const hoy = new Date().toISOString().slice(0, 10)
    Promise.all([
      api.get('/partidos/', { params: { estado: 'programado' } }),
      api.get('/partidos/', { params: { estado: 'con_resultado' } }),
    ]).then(([p, j]) => {
      setProximos(p.data.results ?? p.data)
      setJugados(j.data.results ?? j.data)
    }).finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="loading">Cargando…</p>

  return (
    <div>
      <h1 className="page-title">Calendario</h1>

      <div className="card">
        <p className="card-title">Próximos partidos</p>
        {proximos.length === 0
          ? <p className="empty-text">No hay partidos programados próximamente.</p>
          : <table className="tabla">
            <thead><tr><th>Fecha</th><th>Hora</th><th>Local</th><th>Visitante</th><th>Sede</th><th>Torneo</th></tr></thead>
            <tbody>
              {proximos.map(p => (
                <tr key={p.id}>
                  <td>{new Date(p.fecha + 'T00:00').toLocaleDateString('es-AR')}</td>
                  <td>{p.hora?.slice(0, 5) ?? '—'}</td>
                  <td><strong>{p.equipo_local_nombre}</strong></td>
                  <td>{p.equipo_visitante_nombre}</td>
                  <td className="muted">{p.sede || '—'}</td>
                  <td className="muted">{p.torneo_nombre}</td>
                </tr>
              ))}
            </tbody>
          </table>
        }
      </div>

      <div className="card">
        <p className="card-title">Resultados recientes</p>
        {jugados.length === 0
          ? <p className="empty-text">Aún no hay resultados cargados.</p>
          : <table className="tabla">
            <thead><tr><th>Fecha</th><th>Local</th><th>Resultado</th><th>Visitante</th><th>Torneo</th></tr></thead>
            <tbody>
              {jugados.map(p => (
                <tr key={p.id}>
                  <td>{new Date(p.fecha + 'T00:00').toLocaleDateString('es-AR')}</td>
                  <td>{p.equipo_local_nombre}</td>
                  <td style={{ textAlign: 'center', fontWeight: 700 }}>{p.resultado}</td>
                  <td>{p.equipo_visitante_nombre}</td>
                  <td className="muted">{p.torneo_nombre}</td>
                </tr>
              ))}
            </tbody>
          </table>
        }
      </div>
    </div>
  )
}
