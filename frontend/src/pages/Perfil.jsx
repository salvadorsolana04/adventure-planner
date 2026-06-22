import { useEffect, useState } from 'react'
import api from '../api'

export default function Perfil() {
  const [data, setData] = useState(null)

  useEffect(() => {
    api.get('/perfil/').then(r => setData(r.data))
  }, [])

  if (!data) return <p className="loading">Cargando…</p>
  const { usuario, habilitacion, cuotas } = data

  return (
    <div>
      <h1 className="page-title">Mi Perfil</h1>

      <div className="card">
        <p className="card-title">Datos personales</p>
        <table className="tabla-perfil">
          <tbody>
            <tr><td className="muted">Nombre</td><td><strong>{usuario.nombre_completo}</strong></td></tr>
            <tr><td className="muted">Usuario</td><td>{usuario.username}</td></tr>
            <tr><td className="muted">Email</td><td>{usuario.email}</td></tr>
            <tr><td className="muted">Rol</td><td>{usuario.rol_club_display}</td></tr>
          </tbody>
        </table>
      </div>

      <div className="card">
        <p className="card-title">Habilitación para jugar</p>
        {habilitacion ? (
          <>
            <span className={`badge ${habilitacion.estado === 'habilitado' ? 'badge-green' : 'badge-yellow'}`} style={{ marginBottom: '.75rem', display: 'inline-block' }}>
              {habilitacion.estado === 'habilitado' ? '✓ Habilitado' : '⚠ Con requisitos pendientes'}
            </span>
            <table className="tabla-perfil">
              <tbody>
                <tr><td className="muted">Apto físico</td><td><span className={`badge ${habilitacion.apto_fisico ? 'badge-green' : 'badge-red'}`}>{habilitacion.apto_fisico ? 'Sí' : 'No'}</span></td></tr>
                <tr><td className="muted">Ficha médica</td><td><span className={`badge ${habilitacion.ficha_medica ? 'badge-green' : 'badge-red'}`}>{habilitacion.ficha_medica ? 'Sí' : 'No'}</span></td></tr>
                <tr><td className="muted">Seguro</td><td><span className={`badge ${habilitacion.seguro ? 'badge-green' : 'badge-red'}`}>{habilitacion.seguro ? 'Sí' : 'No'}</span></td></tr>
              </tbody>
            </table>
          </>
        ) : <p className="empty-text">No hay información de habilitación cargada. Contactá a secretaría.</p>}
      </div>

      <div className="card">
        <p className="card-title">Estado de cuotas</p>
        {cuotas.length === 0
          ? <p className="empty-text">No hay cuotas registradas. Contactá a contaduría.</p>
          : <table className="tabla">
            <thead><tr><th>Período</th><th>Monto</th><th>Estado</th></tr></thead>
            <tbody>
              {cuotas.map(c => (
                <tr key={c.id}>
                  <td>{c.periodo}</td>
                  <td>${c.monto}</td>
                  <td>
                    <span className={`badge ${c.estado === 'pagada' ? 'badge-green' : c.estado === 'pendiente' ? 'badge-yellow' : 'badge-red'}`}>
                      {c.estado_display}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        }
      </div>
    </div>
  )
}
