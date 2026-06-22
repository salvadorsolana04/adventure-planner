import { useEffect, useState } from 'react'
import api from '../api'

export default function Feed() {
  const [noticias, setNoticias] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/noticias/').then(r => setNoticias(r.data.results ?? r.data)).finally(() => setLoading(false))
  }, [])

  if (loading) return <p className="loading">Cargando…</p>

  return (
    <div>
      <h1 className="page-title">Noticias del club</h1>
      {noticias.length === 0
        ? <div className="card empty-state"><p>📭</p><p>Todavía no hay noticias publicadas.</p></div>
        : noticias.map(n => (
          <div className="card" key={n.id}>
            <h2 className="noticia-titulo">{n.titulo}</h2>
            <p className="noticia-meta">
              {new Date(n.fecha_publicacion).toLocaleString('es-AR')}
              &nbsp;·&nbsp; {n.autor.nombre_completo}
            </p>
            <p className="noticia-cuerpo">{n.contenido}</p>
          </div>
        ))
      }
    </div>
  )
}
