import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAuthStore = defineStore('auth', () => {
  const token = useCookie<string | null>('auth_token', { maxAge: 60 * 60 * 24 }) // Expire 24 jam
  const role = useCookie<string | null>('auth_role', { maxAge: 60 * 60 * 24 })
  const email = useCookie<string | null>('auth_email', { maxAge: 60 * 60 * 24 })
  const user = ref<any>(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => role.value === 'ADMIN')

  function setAuth(data: { access: string; role: string; email: string }) {
    token.value = data.access
    role.value = data.role
    email.value = data.email
  }

  function clearAuth() {
    token.value = null
    role.value = null
    email.value = null
    user.value = null
  }

  async function fetchProfile() {
    if (!token.value) return
    try {
      const config = useRuntimeConfig()
      // Panggil endpoint profile /api/auth/me
      const data = await $fetch<any>('http://127.0.0.1:8000/api/auth/me', {
        headers: {
          Authorization: `Bearer ${token.value}`
        }
      })
      user.value = data
    } catch (error) {
      // Jika token expired/invalid, bersihkan session
      clearAuth()
    }
  }

  return {
    token,
    role,
    email,
    user,
    isLoggedIn,
    isAdmin,
    setAuth,
    clearAuth,
    fetchProfile
  }
})
