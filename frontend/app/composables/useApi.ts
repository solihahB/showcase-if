import { useAuthStore } from '~/stores/auth'

export const useApiFetch = <T>(path: string, opts: any = {}) => {
  const authStore = useAuthStore()
  const headers = { ...opts.headers }
  
  if (authStore.token) {
    headers['Authorization'] = `Bearer ${authStore.token}`
  }
  
  return useFetch<T>(path, {
    baseURL: 'http://127.0.0.1:8000/api',
    ...opts,
    headers
  })
}

export const useApiRaw = () => {
  const authStore = useAuthStore()
  
  const customFetch = async <T>(path: string, opts: any = {}): Promise<T> => {
    const headers = { ...opts.headers }
    if (authStore.token) {
      headers['Authorization'] = `Bearer ${authStore.token}`
    }
    
    return $fetch<T>(path, {
      baseURL: 'http://127.0.0.1:8000/api',
      ...opts,
      headers
    })
  }
  
  return {
    fetch: customFetch
  }
}
