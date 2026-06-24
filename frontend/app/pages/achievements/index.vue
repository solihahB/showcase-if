<script setup lang="ts">
import { ref, computed } from 'vue'
import { useApiFetch } from '~/composables/useApi'

// State filter tingkat & tahun
const activeTingkat = ref<string | null>(null)
const filterTahun = ref<number | null>(null)

// Tipe tingkatan prestasi
const tingkatTypes = [
  { value: null, label: '🏆 Semua Tingkat' },
  { value: 'LOKAL', label: '📍 Lokal' },
  { value: 'NASIONAL', label: '🇮🇩 Nasional' },
  { value: 'INTERNASIONAL', label: '🌍 Internasional' }
]

// Query ke API prestasi
const { data: achievements, pending, error } = useApiFetch<any[]>('/showcase/prestasi', {
  query: computed(() => {
    const params: any = {}
    if (activeTingkat.value) params.tingkat = activeTingkat.value
    if (filterTahun.value) params.tahun = filterTahun.value
    return params
  }),
  watch: [activeTingkat, filterTahun]
})

// Urutkan tahun prestasi unik untuk dropdown filter
const yearsList = computed(() => {
  // Return list tahun statis/dinamis untuk dropdown
  return [2026, 2025, 2024, 2023, 2022]
})
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-10">
    
    <!-- HEADER -->
    <div class="space-y-4">
      <h1 class="text-3xl font-extrabold tracking-tight">Prestasi & Penghargaan</h1>
      <p class="text-sm text-slate-500 dark:text-slate-400">
        Apresiasi atas dedikasi dan prestasi gemilang sivitas akademika Informatika di berbagai kompetisi lokal, nasional, hingga internasional.
      </p>
    </div>

    <!-- FILTER BAR -->
    <div class="flex flex-wrap items-center justify-between gap-4 bg-white dark:bg-[#111625] p-4 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
      <!-- Tabs Tingkat -->
      <div class="flex flex-wrap gap-2">
        <button
          v-for="t in tingkatTypes"
          :key="t.value"
          @click="activeTingkat = t.value"
          :class="[
            'px-4 py-2 rounded-xl text-xs font-bold transition-all duration-200',
            activeTingkat === t.value
              ? 'bg-blue-600 text-white shadow-md shadow-blue-500/10'
              : 'bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'
          ]"
        >
          {{ t.label }}
        </button>
      </div>

      <!-- Dropdown Filter Tahun -->
      <div class="flex items-center space-x-2">
        <span class="text-xs font-semibold text-slate-400">Tahun:</span>
        <select 
          v-model="filterTahun"
          class="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-bold outline-none text-slate-700 dark:text-slate-300"
        >
          <option :value="null">Semua Tahun</option>
          <option v-for="y in yearsList" :key="y" :value="y">{{ y }}</option>
        </select>
      </div>
    </div>

    <!-- CONTENT DISPLAY -->
    <!-- Loading State -->
    <div v-if="pending" class="space-y-6">
      <div v-for="n in 3" :key="n" class="h-40 rounded-2xl bg-slate-200 dark:bg-slate-800 animate-pulse"></div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center py-20 text-red-500 font-semibold">
      Gagal memuat daftar prestasi. Silakan periksa koneksi backend.
    </div>

    <!-- Empty State -->
    <div v-else-if="!achievements || achievements.length === 0" class="text-center py-20 text-slate-400 space-y-2">
      <div class="text-3xl">🏆</div>
      <div class="font-semibold">Prestasi belum terdata</div>
      <div class="text-xs text-slate-500">Belum ada prestasi yang terdaftar untuk kriteria filter ini.</div>
    </div>

    <!-- Achievements Cards List -->
    <div v-else class="space-y-6">
      <div 
        v-for="achievement in achievements" 
        :key="achievement.id"
        class="group flex flex-col md:flex-row items-start md:items-center justify-between p-6 rounded-2xl bg-white dark:bg-[#111625] border border-slate-200 dark:border-slate-800 hover:border-slate-350 transition-all hover:shadow-md"
      >
        <!-- Info Prestasi -->
        <div class="flex items-start space-x-4">
          <!-- Trophy Icon Circle -->
          <div class="hidden sm:flex items-center justify-center h-14 w-14 rounded-2xl bg-amber-500/10 text-amber-500 text-2xl flex-shrink-0">
            🥇
          </div>
          <div class="space-y-2">
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-xs font-bold text-slate-400">{{ achievement.tahun }}</span>
              <span class="h-3 w-[1px] bg-slate-300 dark:bg-slate-700"></span>
              <!-- Badge Tingkatan -->
              <span 
                :class="[
                  'px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wide',
                  achievement.tingkat === 'INTERNASIONAL' ? 'bg-purple-500/10 text-purple-500' :
                  achievement.tingkat === 'NASIONAL' ? 'bg-blue-500/10 text-blue-500' : 'bg-emerald-500/10 text-emerald-500'
                ]"
              >
                {{ achievement.tingkat }}
              </span>
            </div>
            
            <h3 class="text-lg font-bold group-hover:text-blue-500 dark:group-hover:text-blue-400 transition-colors">
              {{ achievement.judul }}
            </h3>
            
            <p class="text-xs text-slate-500 dark:text-slate-400 max-w-2xl leading-relaxed">
              {{ achievement.deskripsi }}
            </p>

            <!-- Profil Peraih Prestasi -->
            <div class="flex items-center space-x-2 pt-1">
              <img 
                :src="achievement.user.avatar ? `http://127.0.0.1:8000${achievement.user.avatar}` : '/Logo.png'" 
                alt="Avatar" 
                class="h-6 w-6 rounded-full object-cover border border-slate-200" 
              />
              <span class="text-xs text-slate-600 dark:text-slate-350 font-bold">
                {{ achievement.user.first_name }} {{ achievement.user.last_name }}
              </span>
              <span class="text-[9px] font-semibold text-slate-400 uppercase">
                ({{ achievement.user.role }})
              </span>
            </div>
          </div>
        </div>

        <!-- Tombol Aksi / Sertifikat (Kanan) -->
        <div class="mt-4 md:mt-0 w-full md:w-auto flex-shrink-0 pt-4 md:pt-0 border-t border-slate-100 dark:border-slate-850 md:border-none">
          <a 
            v-if="achievement.sertifikat"
            :href="`http://127.0.0.1:8000${achievement.sertifikat}`"
            target="_blank"
            class="inline-flex items-center justify-center w-full md:w-auto bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 text-xs font-bold px-5 py-2.5 rounded-xl transition-all"
          >
            📄 Lihat Bukti Sertifikat
          </a>
          <span v-else class="text-xs text-slate-400 italic">Tidak ada lampiran</span>
        </div>

      </div>
    </div>

  </div>
</template>
