import React, { createContext, useContext, useEffect, useState } from 'react'
import api from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('escola_user')
    return saved ? JSON.parse(saved) : null
  })
  const [permissions, setPermissions] = useState(() => {
    const saved = localStorage.getItem('escola_perms')
    return saved ? JSON.parse(saved) : []
  })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const token = localStorage.getItem('escola_token')
    if (token && !user) {
      api
        .get('/api/auth/me')
        .then((res) => {
          setUser(res.data.usuario)
          setPermissions(res.data.permissoes || [])
          localStorage.setItem('escola_user', JSON.stringify(res.data.usuario))
          localStorage.setItem('escola_perms', JSON.stringify(res.data.permissoes || []))
        })
        .catch(() => logout())
    }
  }, [])

  const login = async (username, senha) => {
    setLoading(true)
    try {
      const res = await api.post('/api/auth/login', { username, senha })
      const { access_token, usuario, permissoes } = res.data
      localStorage.setItem('escola_token', access_token)
      localStorage.setItem('escola_user', JSON.stringify(usuario))
      localStorage.setItem('escola_perms', JSON.stringify(permissoes || []))
      setUser(usuario)
      setPermissions(permissoes || [])
      return usuario
    } finally {
      setLoading(false)
    }
  }

  const logout = () => {
    localStorage.removeItem('escola_token')
    localStorage.removeItem('escola_user')
    localStorage.removeItem('escola_perms')
    setUser(null)
    setPermissions([])
  }

  const hasPermission = (modulo, acao) => {
    if (!user) return false
    if (user.perfil_nome === 'Administrador') return true
    return permissions.includes(`${modulo}:${acao}`)
  }

  return (
    <AuthContext.Provider value={{ user, permissions, loading, login, logout, hasPermission }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
