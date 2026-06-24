<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useApiFetch } from '~/composables/useApi'

const route = useRoute()
const router = useRouter()

// State filters
const activeRole = ref<string | null>(null)
const activeCategoryId = ref<number | null>(null)
const searchQuery = ref<string>('')

// Ambil list kategori
const { data: categories } = useApiFetch<any[]>('/showcase/kategori')

// Sinkronkan state berdasarkan query URL saat pertama dimuat
onMounted(() => {
  if (route.query.role) {
    activeRole.value = route.query.role as string
  }
  if (route.query.kategori) {
    activeCategoryId.value = parseInt(route.query.kategori as string)
  }
  if (route.query.search) {
    searchQuery.value = route.query.search as string
  }
})

// Query data karya secara dinamis menggunakan computed URL / params
const { data: works, pending, error, refresh } = useApiFetch<any[]>('/showcase/karya', {
  query: computed(() => {
    const params: any = {}
    if (activeRole.value) params.role = activeRole.value
    if (activeCategoryId.value) params.kategori_id = activeCategoryId.value
    if (searchQuery.value) params.search = searchQuery.value
    return params
  }),
  // Re-fetch otomatis saat parameter query berubah
  watch: [activeRole, activeCategoryId, searchQuery]
})

// Update query URL agar user bisa share link pencarian
watch([activeRole, activeCategoryId, searchQuery], () => {
  const query: any = {}
  if (activeRole.value) query.role = activeRole.value
  if (activeCategoryId.value) query.kategori = activeCategoryId.value
  if (searchQuery.value) query.search = searchQuery.value
  
  router.push({ query })
})

function clearFilters() {
  activeRole.value = null
  activeCategoryId.value = null
  searchQuery.value = ''
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
    
    <!-- HEADER JELAJAH -->
    <div class="space-y-4">
      <h1 class="text-3xl font-extrabold tracking-tight">Jelajah Karya Teknologi</h1>
      <p class="text-sm text-slate-500 dark:text-slate-400">
        Cari dan saksikan inovasi-inovasi luar biasa dari seluruh sivitas akademika Informatika.
      </p>
    </div>

    <!-- SEARCH BAR & MAIN GRID -->
    <div class="grid grid-cols-1 lg:grid-cols-4 gap-8">
      
      <!-- SIDEBAR FILTER (Kiri) -->
      <div class="lg:col-span-1 space-y-6">
        <FilterSidebar 
          :categories="categories || []"
          :activeRole="activeRole"
          :activeCategoryId="activeCategoryId"
          @update:role="activeRole = $event"
          @update:category="activeCategoryId = $event"
          @clear="clearFilters"
        />
      </div>

      <!-- KONTEN KARYA (Kanan) -->
      <div class="lg:col-span-3 space-y-6">
        
        <!-- Search Input -->
        <div class="relative w-full rounded-2xl bg-white dark:bg-[#111625] border border-slate-200 dark:border-slate-800 p-2 shadow-sm flex items-center">
          <span class="px-3 text-slate-400 text-lg">🔍</span>
          <input 
            v-model="searchQuery" 
            type="text" 
            placeholder="Cari karya berdasarkan judul, deskripsi, atau pembuat..." 
            class="w-full bg-transparent border-none outline-none text-sm px-2 text-slate-800 dark:text-slate-100 placeholder-slate-400"
          />
          <button 
            v-if="searchQuery" 
            @click="searchQuery = ''" 
            class="text-xs font-semibold bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors"
          >
            Bersihkan
          </button>
        </div>

        <!-- Loading State -->
        <div v-if="pending" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <div v-for="n in 6" :key="n" class="h-80 rounded-2xl bg-slate-200 dark:bg-slate-800 animate-pulse"></div>
        </div>

        <!-- Error State -->
        <div v-else-if="error" class="text-center py-16 text-red-500 font-semibold">
          Gagal mengambil data karya dari backend.
        </div>

        <!-- Empty State -->
        <div v-else-if="!works || works.length === 0" class="text-center py-20 text-slate-400 space-y-2">
          <div class="text-3xl">📭</div>
          <div class="font-semibold">Karya tidak ditemukan</div>
          <div class="text-xs text-slate-500">Cobalah untuk mengubah kriteria filter atau kata kunci pencarian Anda.</div>
        </div>

        <!-- Grid Cards -->
        <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          <WorkCard 
            v-for="w in works" 
            :key="w.id"
            :work="w"
          />
        </div>

      </div>

    </div>

  </div>
</template>
