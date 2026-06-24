<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuthStore } from '~/stores/auth'

const authStore = useAuthStore()
const isMobileMenuOpen = ref(false)
const isDarkMode = ref(true) // Default Dark Mode untuk estetika premium

// Toggle Dark Mode
function toggleDarkMode() {
  isDarkMode.value = !isDarkMode.value
  const html = document.documentElement
  if (isDarkMode.value) {
    html.classList.add('dark')
    localStorage.setItem('theme', 'dark')
  } else {
    html.classList.remove('dark')
    localStorage.setItem('theme', 'light')
  }
}

onMounted(() => {
  // Sync dengan LocalStorage/Default
  const savedTheme = localStorage.getItem('theme')
  const html = document.documentElement
  if (savedTheme === 'light') {
    isDarkMode.value = false
    html.classList.remove('dark')
  } else {
    isDarkMode.value = true
    html.classList.add('dark')
  }
  
  // Ambil profil jika token tersedia
  if (authStore.isLoggedIn) {
    authStore.fetchProfile()
  }
})
</script>

<template>
  <div class="min-h-screen bg-slate-50 text-slate-900 dark:bg-[#0b0f19] dark:text-slate-100 flex flex-col font-sans transition-colors duration-300">
    
    <!-- HEADER (Glassmorphism & Sticky) -->
    <header class="sticky top-0 z-40 w-full border-b border-slate-200/80 dark:border-slate-800/80 bg-white/70 dark:bg-[#0b0f19]/70 backdrop-blur-md transition-colors duration-300">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        
        <!-- Logo & Brand -->
        <NuxtLink to="/" class="flex items-center space-x-3 group">
          <img src="/trisaktilogo.png" alt="Trisakti Logo" class="h-9 w-auto" />
          <div class="h-6 w-[1px] bg-slate-300 dark:bg-slate-700"></div>
          <span class="text-lg font-bold tracking-tight bg-gradient-to-r from-blue-600 to-indigo-500 dark:from-blue-400 dark:to-indigo-300 bg-clip-text text-transparent group-hover:opacity-85 transition-opacity">
            Showcase IF
          </span>
        </NuxtLink>

        <!-- Desktop Navigation -->
        <nav class="hidden md:flex items-center space-x-6 text-sm font-medium">
          <NuxtLink to="/" class="hover:text-primary transition-colors">Beranda</NuxtLink>
          <NuxtLink to="/explore" class="hover:text-primary transition-colors">Jelajah Karya</NuxtLink>
          <NuxtLink to="/achievements" class="hover:text-primary transition-colors">Prestasi</NuxtLink>
          <NuxtLink v-if="authStore.isLoggedIn" to="/dashboard" class="hover:text-primary transition-colors text-indigo-600 dark:text-indigo-400">Dashboard</NuxtLink>
        </nav>

        <!-- Right Side Actions (Desktop) -->
        <div class="hidden md:flex items-center space-x-4">
          <!-- Toggle Dark Mode -->
          <button @click="toggleDarkMode" class="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors" aria-label="Toggle Theme">
            <span v-if="isDarkMode" class="text-yellow-400">☀️</span>
            <span v-else class="text-slate-600">🌙</span>
          </button>

          <!-- Login/Profile -->
          <div v-if="authStore.isLoggedIn" class="flex items-center space-x-3">
            <NuxtLink to="/dashboard" class="flex items-center space-x-2 p-1 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
              <img :src="authStore.user?.avatar || '/Logo.png'" alt="Avatar" class="h-8 w-8 rounded-full object-cover border border-slate-300 dark:border-slate-600" />
              <span class="text-xs font-semibold">{{ authStore.user?.first_name || authStore.email }}</span>
            </NuxtLink>
            <button @click="authStore.clearAuth(); navigateTo('/')" class="text-xs bg-red-500/10 hover:bg-red-500/20 text-red-600 dark:text-red-400 px-3 py-1.5 rounded-lg font-medium transition-colors">
              Keluar
            </button>
          </div>
          <NuxtLink v-else to="/login" class="text-sm bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white px-4 py-2 rounded-lg font-semibold shadow-md shadow-blue-500/10 hover:shadow-blue-500/20 transition-all">
            Masuk
          </NuxtLink>
        </div>

        <!-- Hamburger Icon (Mobile) -->
        <div class="flex items-center space-x-3 md:hidden">
          <button @click="toggleDarkMode" class="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors">
            <span v-if="isDarkMode" class="text-yellow-400">☀️</span>
            <span v-else class="text-slate-600">🌙</span>
          </button>
          <button @click="isMobileMenuOpen = !isMobileMenuOpen" class="p-2 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors" aria-label="Toggle Menu">
            <span class="text-xl">☰</span>
          </button>
        </div>

      </div>
    </header>

    <!-- MOBILE SIDEBAR -->
    <Transition
      enter-active-class="transition-opacity duration-300"
      leave-active-class="transition-opacity duration-200"
    >
      <div v-if="isMobileMenuOpen" class="md:hidden fixed inset-0 z-50 bg-black/50 backdrop-blur-sm" @click="isMobileMenuOpen = false">
        <div class="fixed right-0 top-0 bottom-0 w-64 bg-white dark:bg-[#0e1322] p-6 shadow-xl flex flex-col justify-between" @click.stop>
          <div>
            <div class="flex items-center justify-between mb-8">
              <span class="text-lg font-bold text-gradient">Menu</span>
              <button @click="isMobileMenuOpen = false" class="p-2 text-slate-500 hover:text-slate-700">✕</button>
            </div>
            
            <nav class="flex flex-col space-y-4 font-semibold text-sm">
              <NuxtLink to="/" @click="isMobileMenuOpen = false" class="hover:text-primary py-2 border-b border-slate-100 dark:border-slate-800">Beranda</NuxtLink>
              <NuxtLink to="/explore" @click="isMobileMenuOpen = false" class="hover:text-primary py-2 border-b border-slate-100 dark:border-slate-800">Jelajah Karya</NuxtLink>
              <NuxtLink to="/achievements" @click="isMobileMenuOpen = false" class="hover:text-primary py-2 border-b border-slate-100 dark:border-slate-800">Prestasi</NuxtLink>
              <NuxtLink v-if="authStore.isLoggedIn" to="/dashboard" @click="isMobileMenuOpen = false" class="hover:text-primary py-2 text-indigo-500">Dashboard</NuxtLink>
            </nav>
          </div>

          <div class="mt-8 border-t border-slate-100 dark:border-slate-800 pt-4">
            <div v-if="authStore.isLoggedIn" class="flex flex-col space-y-3">
              <div class="flex items-center space-x-3">
                <img :src="authStore.user?.avatar || '/Logo.png'" alt="Avatar" class="h-10 w-10 rounded-full border border-slate-300" />
                <div>
                  <div class="text-sm font-bold">{{ authStore.user?.first_name }}</div>
                  <div class="text-xs text-slate-500">{{ authStore.email }}</div>
                </div>
              </div>
              <button @click="authStore.clearAuth(); isMobileMenuOpen = false; navigateTo('/')" class="w-full bg-red-500 text-white py-2 rounded-lg font-semibold text-sm">
                Keluar
              </button>
            </div>
            <NuxtLink v-else to="/login" @click="isMobileMenuOpen = false" class="block w-full text-center bg-blue-600 text-white py-2.5 rounded-lg font-semibold text-sm shadow-md">
              Masuk
            </NuxtLink>
          </div>
        </div>
      </div>
    </Transition>

    <!-- MAIN CONTENT -->
    <main class="flex-grow">
      <slot />
    </main>

    <!-- FOOTER -->
    <footer class="bg-white dark:bg-[#080b13] border-t border-slate-200 dark:border-slate-900 transition-colors duration-300 py-12">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <div class="flex items-center space-x-3 mb-4">
              <img src="/trisaktilogo.png" alt="Trisakti Logo" class="h-8 w-auto" />
              <span class="text-md font-bold tracking-wider text-slate-800 dark:text-slate-200">PRODI INFORMATIKA</span>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Showcase portofolio karya, hasil proyek, dan prestasi sivitas akademika Program Studi Informatika Universitas Trisakti.
            </p>
          </div>
          <div>
            <h3 class="text-sm font-bold text-slate-800 dark:text-slate-200 tracking-wide uppercase mb-4">Tautan Cepat</h3>
            <ul class="space-y-2 text-xs font-semibold text-slate-500 dark:text-slate-400">
              <li><NuxtLink to="/" class="hover:text-primary transition-colors">Beranda</NuxtLink></li>
              <li><NuxtLink to="/explore" class="hover:text-primary transition-colors">Jelajah Karya</NuxtLink></li>
              <li><NuxtLink to="/achievements" class="hover:text-primary transition-colors">Prestasi Alumni & Mahasiswa</NuxtLink></li>
            </ul>
          </div>
          <div>
            <h3 class="text-sm font-bold text-slate-800 dark:text-slate-200 tracking-wide uppercase mb-4">Kontak Kami</h3>
            <p class="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
              Fakultas Teknologi Industri, Universitas Trisakti<br/>
              Gedung F&G Kampus A, Jl. Kyai Tapa No. 1, Grogol, Jakarta Barat<br/>
              Email: informatika@trisakti.ac.id
            </p>
          </div>
        </div>
        <div class="mt-8 pt-8 border-t border-slate-100 dark:border-slate-900 text-center text-xs text-slate-400 dark:text-slate-500">
          &copy; {{ new Date().getFullYear() }} Program Studi Informatika - Universitas Trisakti. All rights reserved.
        </div>
      </div>
    </footer>

  </div>
</template>

<style scoped>
.text-gradient {
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
</style>
