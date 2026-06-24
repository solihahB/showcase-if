<script setup lang="ts">
interface Kategori {
  id: number
  nama: string
  slug: string
}

defineProps<{
  categories: Kategori[]
  activeRole: string | null
  activeCategoryId: number | null
}>()

const emit = defineEmits<{
  (e: 'update:role', value: string | null): void
  (e: 'update:category', value: number | null): void
  (e: 'clear'): void
}>()

const roles = [
  { value: 'MAHASISWA', label: '👨‍🎓 Mahasiswa' },
  { value: 'DOSEN', label: '👨‍🏫 Dosen' },
  { value: 'TENDIK', label: '🛠️ Tenaga Kependidikan' }
]
</script>

<template>
  <div class="space-y-8 bg-white dark:bg-[#111625] p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm">
    
    <div class="flex items-center justify-between">
      <h3 class="font-bold text-lg">Filter Pencarian</h3>
      <button 
        @click="emit('clear')" 
        class="text-xs font-semibold text-red-500 hover:text-red-600 transition-colors"
      >
        Reset Filter
      </button>
    </div>

    <!-- Filter Berdasarkan Sivitas -->
    <div class="space-y-3">
      <h4 class="text-xs font-bold text-slate-400 uppercase tracking-wider">Sivitas Akademika</h4>
      <div class="flex flex-col space-y-2">
        <button
          v-for="r in roles"
          :key="r.value"
          @click="emit('update:role', activeRole === r.value ? null : r.value)"
          :class="[
            'w-full text-left px-4 py-2.5 rounded-xl text-xs font-semibold border transition-all duration-200',
            activeRole === r.value 
              ? 'bg-blue-600 border-blue-600 text-white shadow-md shadow-blue-500/10' 
              : 'border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
          ]"
        >
          {{ r.label }}
        </button>
      </div>
    </div>

    <!-- Filter Berdasarkan Kategori Proyek -->
    <div class="space-y-3">
      <h4 class="text-xs font-bold text-slate-400 uppercase tracking-wider">Kategori Bidang</h4>
      <div class="flex flex-col space-y-2 max-h-60 overflow-y-auto pr-1">
        <button
          v-for="cat in categories"
          :key="cat.id"
          @click="emit('update:category', activeCategoryId === cat.id ? null : cat.id)"
          :class="[
            'w-full text-left px-4 py-2.5 rounded-xl text-xs font-semibold border transition-all duration-200',
            activeCategoryId === cat.id 
              ? 'bg-blue-600 border-blue-600 text-white shadow-md shadow-blue-500/10' 
              : 'border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-300'
          ]"
        >
          📂 {{ cat.nama }}
        </button>
      </div>
    </div>

  </div>
</template>
