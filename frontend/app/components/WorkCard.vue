<script setup lang="ts">
defineProps<{
  work: {
    id: number
    judul: string
    thumbnail?: string
    kategori: {
      nama: string
    }
    user: {
      first_name: string
      last_name: string
      role: string
    }
    avg_rating: number
    created_at: string
  }
}>()
</script>

<template>
  <div class="group flex flex-col justify-between overflow-hidden rounded-2xl bg-white dark:bg-[#111625] border border-slate-200 dark:border-slate-800 shadow-sm hover:shadow-md transition-all duration-300 transform hover:-translate-y-0.5">
    <div>
      <!-- Thumbnail & Badge -->
      <div class="aspect-video w-full overflow-hidden bg-slate-100 dark:bg-slate-800 relative">
        <img 
          :src="work.thumbnail ? `http://127.0.0.1:8000${work.thumbnail}` : '/Logo.png'" 
          :alt="work.judul" 
          class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-105" 
        />
        <span class="absolute top-4 left-4 inline-flex items-center px-2.5 py-1 rounded-md text-xs font-semibold bg-black/60 text-white backdrop-blur-md">
          {{ work.kategori.nama }}
        </span>
      </div>
      
      <!-- Content Info -->
      <div class="p-6 space-y-3">
        <div class="flex items-center space-x-2 text-xs text-slate-400">
          <span class="font-medium">{{ work.user.first_name }} {{ work.user.last_name }}</span>
          <span>•</span>
          <span class="uppercase font-bold text-blue-500 text-[10px] tracking-wider">{{ work.user.role }}</span>
        </div>
        
        <h3 class="text-lg font-bold group-hover:text-blue-500 dark:group-hover:text-blue-400 transition-colors line-clamp-2">
          {{ work.judul }}
        </h3>
        
        <!-- Stars Rating -->
        <div class="flex items-center text-xs text-yellow-500">
          <span>⭐</span>
          <span class="ml-1 text-slate-600 dark:text-slate-300 font-bold">
            {{ work.avg_rating ? work.avg_rating.toFixed(1) : '0.0' }}
          </span>
          <span class="ml-2 text-slate-400 font-normal">
            ({{ new Date(work.created_at).toLocaleDateString('id-ID', { year: 'numeric', month: 'short' }) }})
          </span>
        </div>
      </div>
    </div>

    <!-- Link Detail Button -->
    <div class="px-6 pb-6 pt-2">
      <NuxtLink 
        :to="`/work/${work.id}`" 
        class="block text-center w-full bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-xs font-bold py-2.5 rounded-xl transition-all"
      >
        Lihat Detail Proyek
      </NuxtLink>
    </div>
  </div>
</template>
