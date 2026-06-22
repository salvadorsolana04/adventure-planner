import { Navigate, Route, Routes } from 'react-router-dom'
import { isAuthenticated } from './auth'
import Nav from './components/Nav'
import Login from './pages/Login'
import Feed from './pages/Feed'
import Calendario from './pages/Calendario'
import Mensajes from './pages/Mensajes'
import Perfil from './pages/Perfil'

function RequireAuth({ children }) {
  return isAuthenticated() ? children : <Navigate to="/login" replace />
}

function Layout({ children }) {
  return (
    <>
      <Nav />
      <main className="main-content">{children}</main>
    </>
  )
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/*"
        element={
          <RequireAuth>
            <Layout>
              <Routes>
                <Route path="/" element={<Navigate to="/feed" replace />} />
                <Route path="/feed" element={<Feed />} />
                <Route path="/calendario" element={<Calendario />} />
                <Route path="/mensajes" element={<Mensajes />} />
                <Route path="/perfil" element={<Perfil />} />
              </Routes>
            </Layout>
          </RequireAuth>
        }
      />
    </Routes>
  )
}
