<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useApiFetch } from '~/composables/useApi'

// Fetch karya terbaru/terpopuler dari API (Cache-Aside Redis)
const { data: featuredWorks, pending, error } = useApiFetch<any[]>('/showcase/karya')

// Statistik Prodi (dummy data untuk kelengkapan visual)
const stats = ref([
  { id: 1, label: 'Karya Sivitas', value: '150+' },
  { id: 2, label: 'Prestasi Nasional', value: '45' },
  { id: 3, label: 'Prestasi Internasional', value: '12' },
  { id: 4, label: 'Kategori Riset', value: '8' }
])

// Kategori Sivitas Akademika untuk Shortcut
const shortcuts = ref([
  {
    role: 'MAHASISWA',
    title: 'Karya Mahasiswa',
    description: 'Jelajahi tugas akhir, proyek matakuliah, aplikasi, dan portofolio buatan mahasiswa Informatika.',
    icon: '👨‍🎓',
    colorClass: 'from-blue-500 to-cyan-500 shadow-blue-500/10'
  },
  {
    role: 'DOSEN',
    title: 'Karya Dosen',
    description: 'Lihat publikasi riset, pengabdian masyarakat, buku, dan proyek teknologi unggulan para dosen.',
    icon: '👨‍🏫',
    colorClass: 'from-indigo-500 to-purple-500 shadow-indigo-500/10'
  },
  {
    role: 'TENDIK',
    title: 'Karya Tendik / Laboran',
    description: 'Saksikan karya inovasi sistem, panduan lab, dan kontribusi staf kependidikan untuk kemajuan prodi.',
    icon: '🛠️',
    colorClass: 'from-emerald-500 to-teal-500 shadow-emerald-500/10'
  }
])

// Slider State & Logic
const currentSlide = ref(0)
const totalSlides = 3
let autoPlayInterval: any = null

function nextSlide() {
  currentSlide.value = (currentSlide.value + 1) % totalSlides
  resetAutoPlay()
}

function prevSlide() {
  currentSlide.value = (currentSlide.value - 1 + totalSlides) % totalSlides
  resetAutoPlay()
}

function setSlide(index: number) {
  currentSlide.value = index
  resetAutoPlay()
}

function startAutoPlay() {
  autoPlayInterval = setInterval(() => {
    currentSlide.value = (currentSlide.value + 1) % totalSlides
  }, 5000)
}

function resetAutoPlay() {
  if (autoPlayInterval) clearInterval(autoPlayInterval)
  startAutoPlay()
}

onMounted(() => {
  startAutoPlay()
})

onUnmounted(() => {
  if (autoPlayInterval) clearInterval(autoPlayInterval)
})
</script>

<template>
  <div class="relative w-full h-[calc(100vh-4rem)] overflow-hidden bg-slate-50 dark:bg-[#0b0f19]">
    
    <!-- SLIDER CONTAINER -->
    <div 
      class="flex w-full h-full transition-transform duration-700 ease-in-out"
      :style="`transform: translateX(-${currentSlide * 100}%);`"
    >
      
      <!-- SLIDE 1: HERO (Selamat Datang) -->
      <div class="w-full h-full flex-shrink-0 relative overflow-hidden flex items-center justify-center bg-slate-900 text-white px-4 sm:px-6 lg:px-8">
        <!-- Glow background circles -->
        <div class="absolute -top-40 -left-40 w-96 h-96 bg-blue-600 rounded-full blur-[150px] opacity-30"></div>
        <div class="absolute -bottom-40 -right-40 w-96 h-96 bg-indigo-600 rounded-full blur-[150px] opacity-30"></div>

        <div class="relative z-10 text-center space-y-6 max-w-7xl mx-auto w-full">
          <img src="/Logo.png" alt="Informatics Showcase Logo" class="h-24 sm:h-28 w-auto mx-auto mb-4 animate-fade-in" />
          <span class="inline-flex items-center px-4 py-1.5 rounded-full text-xs sm:text-sm font-semibold bg-blue-500/10 text-blue-400 border border-blue-500/20">
            Informatics Showcase Platform
          </span>
          <h1 class="text-4xl sm:text-5xl md:text-7xl font-extrabold tracking-tight leading-tight max-w-5xl mx-auto">
            Selamat Datang <br/>
            <span class="bg-gradient-to-r from-blue-400 to-indigo-300 bg-clip-text text-transparent">
              Showcase Informatika FTI Universitas Trisakti
            </span>
          </h1>
          <p class="text-lg sm:text-xl text-slate-300 max-w-3xl mx-auto font-light leading-relaxed">
            Apresiasi dan dokumentasi portofolio terbaik berupa aplikasi, riset, produk teknologi, serta penghargaan kompetisi dari seluruh sivitas akademika.
          </p>

          <div class="pt-8 flex flex-wrap justify-center gap-4">
            <NuxtLink to="/explore" class="bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-700 hover:to-indigo-700 text-white px-8 py-3.5 rounded-xl font-bold shadow-lg shadow-blue-500/25 transition-all transform hover:-translate-y-0.5">
              Mulai Menjelajah
            </NuxtLink>
            <NuxtLink to="/achievements" class="bg-slate-800/80 hover:bg-slate-800 text-slate-200 border border-slate-700 px-8 py-3.5 rounded-xl font-bold transition-all backdrop-blur-md">
              Lihat Prestasi
            </NuxtLink>
          </div>
        </div>
      </div>

      <!-- SLIDE 2: KARYA UNGGULAN -->
      <div class="w-full h-full flex-shrink-0 flex flex-col justify-center px-4 sm:px-6 lg:px-8 bg-slate-50 dark:bg-[#0b0f19] overflow-y-auto pt-16 pb-20">
        <div class="max-w-7xl mx-auto w-full space-y-10">
          <div class="flex flex-col sm:flex-row sm:items-end justify-between border-b border-slate-200 dark:border-slate-800 pb-5 gap-4">
            <div class="space-y-2">
              <h2 class="text-3xl sm:text-4xl font-bold tracking-tight text-slate-900 dark:text-slate-100">Karya Unggulan</h2>
              <p class="text-base text-slate-500 dark:text-slate-400">
                Karya-karya teknologi terbaik yang siap dipamerkan.
              </p>
            </div>
            <NuxtLink to="/explore" class="text-sm font-semibold text-blue-600 dark:text-blue-400 hover:underline">
              Lihat Semua Karya →
            </NuxtLink>
          </div>

          <!-- Loading State -->
          <div v-if="pending" class="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div v-for="n in 3" :key="n" class="h-[26rem] rounded-2xl bg-slate-200 dark:bg-slate-800 animate-pulse"></div>
          </div>

          <!-- Error State -->
          <div v-else-if="error" class="text-center py-20 text-red-500 font-semibold bg-red-50 dark:bg-red-900/10 rounded-3xl border border-red-200 dark:border-red-900/30">
            Gagal memuat karya unggulan. Silakan cek koneksi ke backend.
          </div>

          <!-- Empty State -->
          <div v-else-if="!featuredWorks || featuredWorks.length === 0" class="text-center py-24 text-slate-400 bg-white dark:bg-[#111625] rounded-3xl border border-slate-200 dark:border-slate-800">
            Belum ada karya yang diunggah dan terverifikasi.
          </div>

          <!-- Grid Cards -->
          <div v-else class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-8">
            <div 
              v-for="work in featuredWorks.slice(0, 3)" 
              :key="work.id"
              class="group flex flex-col justify-between overflow-hidden rounded-3xl bg-white dark:bg-[#111625] border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-xl hover:shadow-blue-500/5 transition-all transform hover:-translate-y-1 h-[28rem]"
            >
              <div>
                <div class="h-48 w-full overflow-hidden bg-slate-100 dark:bg-slate-800 relative">
                  <img 
                    :src="work.thumbnail ? `http://127.0.0.1:8000${work.thumbnail}` : '/Logo.png'" 
                    :alt="work.judul" 
                    class="h-full w-full object-cover transition-transform duration-700 group-hover:scale-110" 
                  />
                  <span class="absolute top-4 left-4 inline-flex items-center px-3 py-1.5 rounded-lg text-xs font-bold bg-black/60 text-white backdrop-blur-md border border-white/10">
                    {{ work.kategori.nama }}
                  </span>
                </div>
                
                <div class="p-6 space-y-4">
                  <div class="flex items-center justify-between text-xs text-slate-400">
                    <span class="truncate pr-2">{{ work.user.first_name }} {{ work.user.last_name }}</span>
                    <span class="px-2 py-0.5 rounded text-[10px] uppercase font-bold bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 border border-blue-100 dark:border-blue-800/50 flex-shrink-0">
                      {{ work.user.role }}
                    </span>
                  </div>
                  <h3 class="text-xl font-extrabold group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors line-clamp-2 text-slate-900 dark:text-slate-100 leading-tight">
                    {{ work.judul }}
                  </h3>
                  <!-- Average Rating Display -->
                  <div class="flex items-center text-amber-400 text-sm font-bold bg-amber-50 dark:bg-amber-900/10 inline-flex px-2.5 py-1 rounded-lg border border-amber-100 dark:border-amber-900/30">
                    <span class="mr-1.5">⭐</span>
                    <span class="text-amber-600 dark:text-amber-400">
                      {{ work.avg_rating ? work.avg_rating.toFixed(1) : '0.0' }}
                    </span>
                  </div>
                </div>
              </div>
              <div class="px-6 pb-6 pt-2">
                <NuxtLink 
                  :to="`/work/${work.id}`" 
                  class="flex items-center justify-center w-full bg-slate-50 hover:bg-blue-600 dark:bg-slate-800/50 dark:hover:bg-blue-600 hover:text-white text-slate-700 dark:text-slate-300 text-sm font-bold py-3.5 rounded-xl transition-all border border-slate-200 dark:border-slate-700 hover:border-blue-600"
                >
                  Lihat Detail Proyek
                </NuxtLink>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- SLIDE 3: PRESTASI & KOLEKSI SIVITAS -->
      <div class="w-full h-full flex-shrink-0 flex flex-col justify-center px-4 sm:px-6 lg:px-8 bg-slate-50 dark:bg-[#0b0f19] overflow-y-auto pt-16 pb-20">
        <div class="max-w-7xl mx-auto w-full space-y-12">
          
          <div class="text-center space-y-4 max-w-3xl mx-auto">
            <h2 class="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-slate-100">Koleksi Berdasarkan Sivitas</h2>
            <p class="text-base sm:text-lg text-slate-500 dark:text-slate-400 leading-relaxed">
              Jelajahi kontribusi khusus dan prestasi dari masing-masing kelompok sivitas akademika Informatika Trisakti.
            </p>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div 
              v-for="item in shortcuts" 
              :key="item.role" 
              class="group relative flex flex-col justify-between p-8 sm:p-10 rounded-3xl bg-white dark:bg-[#111625] border border-slate-200 dark:border-slate-800 hover:border-blue-300 dark:hover:border-blue-700 transition-all hover:shadow-2xl hover:shadow-blue-500/10 transform hover:-translate-y-2 h-[26rem]"
            >
              <div class="space-y-6">
                <!-- Icon with colored gradient background -->
                <div :class="`inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br ${item.colorClass} text-3xl shadow-xl border border-white/20`">
                  {{ item.icon }}
                </div>
                <h3 class="text-2xl font-extrabold text-slate-900 dark:text-slate-100">{{ item.title }}</h3>
                <p class="text-base text-slate-500 dark:text-slate-400 leading-relaxed">
                  {{ item.description }}
                </p>
              </div>
              <div class="pt-8">
                <NuxtLink 
                  :to="`/explore?role=${item.role}`" 
                  class="inline-flex items-center text-sm font-extrabold text-blue-600 dark:text-blue-400 group-hover:underline bg-blue-50 dark:bg-blue-900/20 px-4 py-2.5 rounded-xl group-hover:bg-blue-100 dark:group-hover:bg-blue-900/40 transition-colors"
                >
                  Jelajahi Koleksi 
                  <span class="ml-2 transition-transform group-hover:translate-x-1.5">→</span>
                </NuxtLink>
              </div>
            </div>
          </div>

          <!-- STATS SECTION -->
          <div class="bg-gradient-to-br from-blue-600 via-indigo-600 to-purple-700 dark:from-blue-900/60 dark:via-indigo-900/60 dark:to-purple-900/60 rounded-3xl p-8 sm:p-12 text-white shadow-2xl relative overflow-hidden border border-white/10 mt-8">
            <div class="absolute top-0 right-0 w-64 h-64 bg-white/10 rounded-full blur-[80px] -mr-32 -mt-32"></div>
            <div class="relative z-10 grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
              <div v-for="stat in stats" :key="stat.id" class="space-y-3">
                <div class="text-4xl sm:text-5xl lg:text-6xl font-black tracking-tighter drop-shadow-md">
                  {{ stat.value }}
                </div>
                <div class="text-xs sm:text-sm font-bold text-blue-100/80 uppercase tracking-widest">
                  {{ stat.label }}
                </div>
              </div>
            </div>
          </div>

        </div>
      </div>
      
    </div>

    <!-- ARROW NAVIGATION -->
    <button 
      @click="prevSlide"
      class="absolute left-4 top-1/2 -translate-y-1/2 p-3 sm:p-4 rounded-full bg-slate-200/50 dark:bg-black/30 hover:bg-white/80 dark:hover:bg-black/50 text-slate-800 dark:text-white backdrop-blur-md shadow-lg transition-all z-20 hover:scale-110 active:scale-95 border border-white/30 dark:border-white/10"
      aria-label="Previous Slide"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5">
        <path stroke-linecap="round" stroke-linejoin="round" d="M15 19l-7-7 7-7" />
      </svg>
    </button>
    <button 
      @click="nextSlide"
      class="absolute right-4 top-1/2 -translate-y-1/2 p-3 sm:p-4 rounded-full bg-slate-200/50 dark:bg-black/30 hover:bg-white/80 dark:hover:bg-black/50 text-slate-800 dark:text-white backdrop-blur-md shadow-lg transition-all z-20 hover:scale-110 active:scale-95 border border-white/30 dark:border-white/10"
      aria-label="Next Slide"
    >
      <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2.5">
        <path stroke-linecap="round" stroke-linejoin="round" d="M9 5l7 7-7 7" />
      </svg>
    </button>

    <!-- DOTS NAVIGATION -->
    <div class="absolute bottom-8 left-1/2 -translate-x-1/2 flex items-center space-x-3 sm:space-x-4 z-20">
      <button 
        v-for="(n, idx) in totalSlides" 
        :key="idx"
        @click="setSlide(idx)"
        class="group relative"
        :aria-label="'Go to slide ' + (idx + 1)"
      >
        <span 
          :class="[
            'block transition-all duration-300 rounded-full',
            currentSlide === idx 
              ? 'w-10 sm:w-12 h-2.5 sm:h-3 bg-blue-500 shadow-md shadow-blue-500/50' 
              : 'w-2.5 sm:w-3 h-2.5 sm:h-3 bg-slate-400/80 dark:bg-slate-600 hover:bg-blue-400/80 dark:hover:bg-slate-400'
          ]"
        ></span>
      </button>
    </div>

  </div>
</template>
