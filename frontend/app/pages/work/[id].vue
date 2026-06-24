<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '~/stores/auth'
import { useApiFetch, useApiRaw } from '~/composables/useApi'

const route = useRoute()
const authStore = useAuthStore()
const apiRaw = useApiRaw()

const karyaId = route.params.id

// Fetch detail karya
const { data: work, pending, error, refresh } = useApiFetch<any>(`/showcase/karya/${karyaId}`)

// Form states
const ratingValue = ref<number>(0)
const commentContent = ref<string>('')
const guestName = ref<string>('')
const actionError = ref<string>('')
const commentSuccess = ref<boolean>(false)
const ratingSuccess = ref<boolean>(false)

// Handle kirim rating
async function submitRating(stars: number) {
  ratingValue.value = stars
  actionError.value = ''
  ratingSuccess.value = false
  
  try {
    await apiRaw.fetch(`/showcase/karya/${karyaId}/rating`, {
      method: 'POST',
      body: { nilai: stars }
    })
    ratingSuccess.value = true
    // Refresh data untuk mengupdate avg_rating di UI
    refresh()
  } catch (err: any) {
    actionError.value = err.data?.message || 'Gagal mengirimkan rating.'
  }
}

// Handle kirim komentar
async function submitComment() {
  if (!commentContent.value.trim()) return
  if (!authStore.isLoggedIn && !guestName.value.trim()) {
    actionError.value = 'Silakan isi nama Anda untuk berkomentar.'
    return
  }
  
  actionError.value = ''
  commentSuccess.value = false
  
  try {
    await apiRaw.fetch(`/showcase/karya/${karyaId}/komentar`, {
      method: 'POST',
      body: {
        content: commentContent.value,
        guest_name: authStore.isLoggedIn ? undefined : guestName.value
      }
    })
    commentSuccess.value = true
    commentContent.value = ''
    guestName.value = ''
    // Refresh detail untuk menampilkan komentar baru
    refresh()
  } catch (err: any) {
    actionError.value = err.data?.message || 'Gagal mengirimkan komentar.'
  }
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    
    <!-- Loading State -->
    <div v-if="pending" class="space-y-8 animate-pulse">
      <div class="h-8 w-1/3 bg-slate-200 dark:bg-slate-800 rounded-lg"></div>
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div class="lg:col-span-2 h-96 bg-slate-200 dark:bg-slate-800 rounded-2xl"></div>
        <div class="h-96 bg-slate-200 dark:bg-slate-800 rounded-2xl"></div>
      </div>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="text-center py-20 text-red-500 font-semibold space-y-4">
      <div>⚠️ Gagal memuat detail karya. Karya mungkin tidak ditemukan atau backend mati.</div>
      <NuxtLink to="/explore" class="inline-block bg-slate-100 dark:bg-slate-800 px-4 py-2 rounded-lg text-sm">Kembali Jelajah</NuxtLink>
    </div>

    <!-- Main Detail Content -->
    <div v-else-if="work" class="space-y-12">
      
      <!-- Back navigation & Title -->
      <div class="space-y-4">
        <NuxtLink to="/explore" class="inline-flex items-center text-sm text-slate-500 hover:text-primary transition-colors">
          ← Kembali ke Jelajah Karya
        </NuxtLink>
        <div class="flex flex-wrap items-center gap-3">
          <span class="px-3 py-1 rounded-full text-xs font-bold bg-blue-500/10 text-blue-500">
            📂 {{ work.kategori.nama }}
          </span>
          <span class="px-3 py-1 rounded-full text-xs font-bold bg-amber-500/10 text-amber-500 uppercase tracking-wider">
            ⚙️ {{ work.user.role }}
          </span>
        </div>
        <h1 class="text-3xl sm:text-4xl font-extrabold tracking-tight leading-tight">
          {{ work.judul }}
        </h1>
      </div>

      <!-- Main Layout Grid -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        <!-- MEDIA & DESKRIPSI (Kiri) -->
        <div class="lg:col-span-2 space-y-8">
          
          <!-- Media Box (Video Player or Thumbnail Image) -->
          <div class="overflow-hidden rounded-3xl bg-slate-100 dark:bg-[#111625] border border-slate-200 dark:border-slate-800 shadow-sm aspect-video">
            <video 
              v-if="work.media_file" 
              :src="`http://127.0.0.1:8000${work.media_file}`" 
              controls 
              class="w-full h-full object-contain"
            ></video>
            <img 
              v-else 
              :src="work.thumbnail ? `http://127.0.0.1:8000${work.thumbnail}` : '/Logo.png'" 
              :alt="work.judul" 
              class="w-full h-full object-cover" 
            />
          </div>

          <!-- Deskripsi Karya -->
          <div class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h2 class="text-xl font-bold">Deskripsi Proyek</h2>
            <p class="text-sm text-slate-600 dark:text-slate-300 leading-relaxed whitespace-pre-wrap">
              {{ work.deskripsi }}
            </p>
          </div>

        </div>

        <!-- INFO BAR & RATING (Kanan) -->
        <div class="space-y-8">
          
          <!-- Info Ringkas -->
          <div class="bg-white dark:bg-[#111625] p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-6">
            <h3 class="font-bold text-lg border-b border-slate-100 dark:border-slate-850 pb-3">Informasi Proyek</h3>
            
            <!-- Pembuat Utama -->
            <div class="flex items-center space-x-3">
              <img 
                :src="work.user.avatar ? `http://127.0.0.1:8000${work.user.avatar}` : '/Logo.png'" 
                alt="Avatar" 
                class="h-10 w-10 rounded-full object-cover border border-slate-200" 
              />
              <div>
                <div class="text-xs text-slate-400">Pembuat Utama</div>
                <div class="text-sm font-bold">{{ work.user.first_name }} {{ work.user.last_name }}</div>
                <div class="text-[10px] text-slate-500 font-medium">{{ work.user.email }}</div>
              </div>
            </div>

            <!-- Dosen Pembimbing -->
            <div v-if="work.dosen_pembimbing" class="space-y-1">
              <div class="text-xs text-slate-400">Dosen Pembimbing</div>
              <div class="text-sm font-semibold">👨‍🏫 {{ work.dosen_pembimbing }}</div>
            </div>

            <!-- Tautan Penting -->
            <div class="space-y-2 pt-2">
              <a 
                v-if="work.link_demo" 
                :href="work.link_demo" 
                target="_blank" 
                class="flex items-center justify-center space-x-2 w-full bg-blue-600 hover:bg-blue-700 text-white py-2.5 rounded-xl text-xs font-bold shadow-md transition-colors"
              >
                🌐 Lihat Live Demo
              </a>
              <a 
                v-if="work.link_github" 
                :href="work.link_github" 
                target="_blank" 
                class="flex items-center justify-center space-x-2 w-full bg-slate-800 hover:bg-slate-900 text-white py-2.5 rounded-xl text-xs font-bold transition-colors"
              >
                🐱 Repositori GitHub
              </a>
            </div>
          </div>

          <!-- Anggota Tim -->
          <div v-if="work.anggota_tim && work.anggota_tim.length > 0" class="bg-white dark:bg-[#111625] p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
            <h3 class="font-bold text-lg border-b border-slate-100 dark:border-slate-850 pb-3">Kolaborator Tim</h3>
            <div class="space-y-3">
              <div v-for="member in work.anggota_tim" :key="member.id" class="flex items-center space-x-3">
                <img 
                  :src="member.avatar ? `http://127.0.0.1:8000${member.avatar}` : '/Logo.png'" 
                  alt="Avatar" 
                  class="h-8 w-8 rounded-full object-cover border border-slate-200" 
                />
                <div>
                  <div class="text-xs font-bold">{{ member.first_name }} {{ member.last_name }}</div>
                  <div class="text-[10px] text-slate-400 uppercase tracking-wider font-bold">{{ member.role }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- INTERAKTIF RATING -->
          <div class="bg-white dark:bg-[#111625] p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4 text-center">
            <h3 class="font-bold text-md text-slate-700 dark:text-slate-300">Nilai Karya Ini</h3>
            
            <div class="text-4xl font-extrabold text-slate-800 dark:text-slate-100">
              {{ work.avg_rating ? work.avg_rating.toFixed(1) : '0.0' }}
            </div>
            <div class="text-xs text-slate-400">Rata-rata Rating Bintang</div>
            
            <!-- Bintang Interaktif -->
            <div class="flex justify-center space-x-2 pt-2">
              <button 
                v-for="stars in 5" 
                :key="stars"
                @click="submitRating(stars)"
                class="text-3xl transition-transform hover:scale-110 active:scale-95"
              >
                <span v-if="stars <= (ratingValue || Math.round(work.avg_rating))" class="text-yellow-400">★</span>
                <span v-else class="text-slate-300 dark:text-slate-700">★</span>
              </button>
            </div>
            <div v-if="ratingSuccess" class="text-xs text-emerald-500 font-bold">Terima kasih atas rating Anda!</div>
          </div>

        </div>

      </div>

      <!-- SEKSI KOMENTAR (Bawah) -->
      <section class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-8">
        <h2 class="text-xl font-bold">Komentar & Diskusi ({{ work.komentar_list?.length || 0 }})</h2>
        
        <!-- Error Action display -->
        <div v-if="actionError" class="bg-red-500/10 border border-red-500/20 text-red-500 text-xs px-4 py-2 rounded-xl">
          {{ actionError }}
        </div>

        <!-- Add Comment Form -->
        <div class="space-y-4">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4" v-if="!authStore.isLoggedIn">
            <div>
              <label class="block text-xs font-bold text-slate-400 uppercase mb-2">Nama Pengunjung (Wajib untuk Guest)</label>
              <input 
                v-model="guestName" 
                type="text" 
                placeholder="Masukkan nama lengkap Anda..."
                class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-sm focus:ring-1 focus:ring-blue-500 outline-none"
              />
            </div>
          </div>
          <div>
            <label class="block text-xs font-bold text-slate-400 uppercase mb-2">Tulis Komentar</label>
            <textarea 
              v-model="commentContent" 
              rows="4" 
              placeholder="Tuliskan apresiasi, saran, atau pertanyaan diskusi Anda di sini..."
              class="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-sm focus:ring-1 focus:ring-blue-500 outline-none resize-none"
            ></textarea>
          </div>
          <div class="flex justify-end">
            <button 
              @click="submitComment" 
              class="bg-blue-600 hover:bg-blue-700 text-white font-bold px-6 py-2.5 rounded-xl text-xs shadow-md transition-colors"
            >
              Kirim Komentar
            </button>
          </div>
        </div>

        <!-- Comments List -->
        <div class="space-y-6 pt-4 border-t border-slate-100 dark:border-slate-850">
          <div v-if="!work.komentar_list || work.komentar_list.length === 0" class="text-center py-8 text-slate-400 text-sm">
            Belum ada komentar untuk karya ini. Mari mulai diskusinya!
          </div>
          <div 
            v-else 
            v-for="comment in work.komentar_list" 
            :key="comment.id"
            class="flex items-start space-x-3 p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/50 border border-slate-100 dark:border-slate-850"
          >
            <img 
              :src="comment.user?.avatar ? `http://127.0.0.1:8000${comment.user.avatar}` : '/Logo.png'" 
              alt="Avatar" 
              class="h-8 w-8 rounded-full object-cover border border-slate-200" 
            />
            <div class="space-y-1 w-full">
              <div class="flex items-center justify-between">
                <div class="flex items-center space-x-2">
                  <span class="text-xs font-bold">
                    {{ comment.user ? `${comment.user.first_name} ${comment.user.last_name}` : comment.guest_name }}
                  </span>
                  <span 
                    v-if="comment.user" 
                    class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-blue-500/15 text-blue-500 uppercase"
                  >
                    {{ comment.user.role }}
                  </span>
                </div>
                <span class="text-[10px] text-slate-450">
                  {{ new Date(comment.created_at).toLocaleString('id-ID', { dateStyle: 'short', timeStyle: 'short' }) }}
                </span>
              </div>
              <p class="text-xs text-slate-600 dark:text-slate-350 leading-relaxed whitespace-pre-wrap">
                {{ comment.content }}
              </p>
            </div>
          </div>
        </div>

      </section>

    </div>

  </div>
</template>
