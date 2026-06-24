<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '~/stores/auth'
import { useApiFetch, useApiRaw } from '~/composables/useApi'

const authStore = useAuthStore()
const apiRaw = useApiRaw()

// Proteksi Route sederhana
onMounted(() => {
  if (!authStore.isLoggedIn) {
    navigateTo('/login')
  } else {
    authStore.fetchProfile()
    fetchMyWorks()
    fetchAllUsers()
  }
})

// Tab State
const activeTab = ref('works') // works | achievements | upload

// My Content States
const myWorks = ref<any[]>([])
const myWorksLoading = ref(false)

// Data Users
const allUsers = ref<any[]>([])
async function fetchAllUsers() {
  try {
    allUsers.value = await apiRaw.fetch<any[]>('/users')
  } catch (err) {
    console.error('Gagal mengambil daftar pengguna', err)
  }
}

// Form Upload Karya States
const judul = ref('')
const deskripsi = ref('')
const kategoriNama = ref('')
const kategoriOptions = ['Capstone', 'Tugas Akhir', 'Magang', 'Studi Independen']
const linkDemo = ref('')
const linkGithub = ref('')

// Multiple Dosen Pembimbing
const dosenPembimbingList = ref<string[]>([])
const dosenInput = ref('')
function addDosen() {
  if (dosenInput.value.trim() && !dosenPembimbingList.value.includes(dosenInput.value.trim())) {
    dosenPembimbingList.value.push(dosenInput.value.trim())
    dosenInput.value = ''
  }
}
function removeDosen(idx: number) {
  dosenPembimbingList.value.splice(idx, 1)
}

// Multiple Kontributor (Anggota Tim)
const selectedAnggotaTim = ref<any[]>([])
const searchKontributor = ref('')
const filteredKontributor = computed(() => {
  const q = searchKontributor.value.toLowerCase()
  return allUsers.value.filter(u => 
    u.id !== authStore.user?.id && // exclude self
    !selectedAnggotaTim.value.find(s => s.id === u.id) && // exclude already selected
    (u.first_name.toLowerCase().includes(q) || u.last_name.toLowerCase().includes(q) || u.email.toLowerCase().includes(q))
  ).slice(0, 5) // limit 5 results
})
function addKontributor(user: any) {
  selectedAnggotaTim.value.push(user)
  searchKontributor.value = ''
}
function removeKontributor(idx: number) {
  selectedAnggotaTim.value.splice(idx, 1)
}

const thumbnailFile = ref<File | null>(null)
const mediaFile = ref<File | null>(null)
const uploadLoading = ref(false)
const uploadError = ref('')
const uploadSuccess = ref(false)

// Form Upload Prestasi States
const presJudul = ref('')
const presDeskripsi = ref('')
const presTingkat = ref('LOKAL')
const presTahun = ref<number>(new Date().getFullYear())
const presSertifikatFile = ref<File | null>(null)

// Fetch karya saya
async function fetchMyWorks() {
  myWorksLoading.value = true
  try {
    const allWorks = await apiRaw.fetch<any[]>('/showcase/karya')
    myWorks.value = allWorks.filter(w => w.user.email === authStore.email)
  } catch (err) {
    console.error('Gagal mengambil data karya saya.')
  } finally {
    myWorksLoading.value = false
  }
}

// Handler File input
function onThumbnailChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) {
    thumbnailFile.value = files[0]
  }
}

function onMediaChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) {
    mediaFile.value = files[0]
  }
}

function onSertifikatChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) {
    presSertifikatFile.value = files[0]
  }
}

// Kirim Karya Baru (Multipart Form Data)
async function submitKarya() {
  uploadError.value = ''
  uploadSuccess.value = false
  
  if (!judul.value || !deskripsi.value || !kategoriNama.value || !thumbnailFile.value) {
    uploadError.value = 'Silakan isi kolom bertanda bintang (*) dan unggah thumbnail.'
    return
  }
  
  uploadLoading.value = true
  
  try {
    const formData = new FormData()
    formData.append('judul', judul.value)
    formData.append('deskripsi', deskripsi.value)
    formData.append('kategori_nama', kategoriNama.value)
    formData.append('thumbnail', thumbnailFile.value)
    
    if (mediaFile.value) formData.append('media', mediaFile.value)
    if (linkDemo.value) formData.append('link_demo', linkDemo.value)
    if (linkGithub.value) formData.append('link_github', linkGithub.value)
    
    if (dosenPembimbingList.value.length > 0) {
      formData.append('dosen_pembimbing', dosenPembimbingList.value.join(', '))
    }
    
    selectedAnggotaTim.value.forEach(user => {
      formData.append('anggota_tim_ids', user.id)
    })
    
    await apiRaw.fetch('/showcase/karya', {
      method: 'POST',
      body: formData
    })
    
    uploadSuccess.value = true
    // Reset Form
    judul.value = ''
    deskripsi.value = ''
    kategoriNama.value = ''
    linkDemo.value = ''
    linkGithub.value = ''
    dosenPembimbingList.value = []
    dosenInput.value = ''
    selectedAnggotaTim.value = []
    thumbnailFile.value = null
    mediaFile.value = null
    
    // Refresh list karya
    fetchMyWorks()
    activeTab.value = 'works'
  } catch (err: any) {
    uploadError.value = err.data?.message || 'Gagal mengunggah karya.'
  } finally {
    uploadLoading.value = false
  }
}

// Kirim Prestasi Baru (Multipart Form Data)
async function submitPrestasi() {
  uploadError.value = ''
  uploadSuccess.value = false
  
  if (!presJudul.value || !presDeskripsi.value || !presTahun.value) {
    uploadError.value = 'Harap lengkapi formulir prestasi.'
    return
  }
  
  uploadLoading.value = true
  
  try {
    const formData = new FormData()
    formData.append('judul', presJudul.value)
    formData.append('deskripsi', presDeskripsi.value)
    formData.append('tingkat', presTingkat.value)
    formData.append('tahun', String(presTahun.value))
    
    if (presSertifikatFile.value) {
      formData.append('sertifikat', presSertifikatFile.value)
    }
    
    await apiRaw.fetch('/showcase/prestasi', {
      method: 'POST',
      body: formData
    })
    
    uploadSuccess.value = true
    presJudul.value = ''
    presDeskripsi.value = ''
    presTingkat.value = 'LOKAL'
    presTahun.value = new Date().getFullYear()
    presSertifikatFile.value = null
    
    activeTab.value = 'works'
  } catch (err: any) {
    uploadError.value = err.data?.message || 'Gagal mengunggah prestasi.'
  } finally {
    uploadLoading.value = false
  }
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    <div v-if="authStore.isLoggedIn" class="grid grid-cols-1 lg:grid-cols-4 gap-8">
      
      <!-- PROFILE SIDEBAR (Kiri) -->
      <div class="lg:col-span-1 space-y-6">
        <div class="bg-white dark:bg-[#111625] p-6 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm text-center space-y-4">
          <div class="relative inline-block">
            <img 
              :src="authStore.user?.avatar || '/Logo.png'" 
              alt="Avatar" 
              class="h-24 w-24 rounded-full object-cover border-2 border-blue-500 mx-auto" 
            />
            <span class="absolute bottom-0 right-0 bg-emerald-500 text-white text-[10px] font-bold px-2 py-0.5 rounded-full border border-white">
              Online
            </span>
          </div>
          <div>
            <h3 class="font-extrabold text-lg">{{ authStore.user?.first_name }} {{ authStore.user?.last_name }}</h3>
            <span class="inline-block mt-1 px-3 py-1 rounded-full text-[10px] font-bold bg-blue-500/10 text-blue-500 uppercase tracking-wider">
              {{ authStore.role }}
            </span>
          </div>
          
          <div class="text-left space-y-3 pt-4 border-t border-slate-100 dark:border-slate-850 text-xs">
            <div v-if="authStore.user?.nim_nip" class="flex justify-between">
              <span class="text-slate-400">NIM / NIP:</span>
              <span class="font-bold">{{ authStore.user.nim_nip }}</span>
            </div>
            <div class="flex justify-between">
              <span class="text-slate-400">Email:</span>
              <span class="font-semibold truncate max-w-[150px]">{{ authStore.email }}</span>
            </div>
            <p v-if="authStore.user?.bio" class="text-slate-500 dark:text-slate-400 italic leading-relaxed pt-2">
              "{{ authStore.user.bio }}"
            </p>
          </div>
          
          <!-- Tombol Navigasi khusus Admin -->
          <NuxtLink 
            v-if="authStore.isAdmin" 
            to="/admin" 
            class="block w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-2.5 rounded-xl text-xs shadow-md transition-colors"
          >
            🛡️ Halaman Panel Admin
          </NuxtLink>
        </div>
      </div>

      <!-- MAIN AREA (Kanan) -->
      <div class="lg:col-span-3 space-y-8">
        
        <!-- HEADER & TABS -->
        <div class="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-4">
          <div class="space-y-1">
            <h1 class="text-2xl font-extrabold tracking-tight">Dashboard Kontributor</h1>
            <p class="text-xs text-slate-500 dark:text-slate-400">Kelola publikasi karya inovasi dan penghargaan prestasi Anda.</p>
          </div>
          
          <!-- Navigation Tabs -->
          <div class="flex bg-slate-100 dark:bg-slate-900 p-1 rounded-xl text-xs font-bold">
            <button 
              @click="activeTab = 'works'"
              :class="['px-4 py-2 rounded-lg transition-all', activeTab === 'works' ? 'bg-white dark:bg-[#111625] text-blue-600 shadow-sm' : 'text-slate-500']"
            >
              Karya Saya
            </button>
            <button 
              @click="activeTab = 'upload-work'"
              :class="['px-4 py-2 rounded-lg transition-all', activeTab === 'upload-work' ? 'bg-white dark:bg-[#111625] text-blue-600 shadow-sm' : 'text-slate-500']"
            >
              ➕ Unggah Karya
            </button>
            <button 
              @click="activeTab = 'upload-prestasi'"
              :class="['px-4 py-2 rounded-lg transition-all', activeTab === 'upload-prestasi' ? 'bg-white dark:bg-[#111625] text-blue-600 shadow-sm' : 'text-slate-500']"
            >
              ➕ Unggah Prestasi
            </button>
          </div>
        </div>

        <!-- ERROR/SUCCESS UPLOAD INFO -->
        <div v-if="uploadError" class="bg-red-500/10 border border-red-500/20 text-red-500 text-xs px-4 py-3 rounded-xl">
          {{ uploadError }}
        </div>
        <div v-if="uploadSuccess" class="bg-emerald-500/10 border border-emerald-500/20 text-emerald-500 text-xs px-4 py-3 rounded-xl">
          Pengunggahan data berhasil diajukan!
        </div>

        <!-- TAB CONTENT: MY WORKS LIST -->
        <div v-if="activeTab === 'works'" class="space-y-6">
          <div v-if="myWorksLoading" class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div v-for="n in 2" :key="n" class="h-48 rounded-2xl bg-slate-200 dark:bg-slate-800 animate-pulse"></div>
          </div>
          <div v-else-if="myWorks.length === 0" class="text-center py-16 bg-white dark:bg-[#111625] rounded-3xl border border-slate-200 dark:border-slate-800 text-slate-400 text-sm">
            📂 Anda belum mengunggah karya apa pun.
          </div>
          <div v-else class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div 
              v-for="work in myWorks" 
              :key="work.id"
              class="p-5 rounded-2xl bg-white dark:bg-[#111625] border border-slate-250 dark:border-slate-800 shadow-sm flex space-x-4 items-center"
            >
              <img 
                :src="work.thumbnail ? `http://127.0.0.1:8000${work.thumbnail}` : '/Logo.png'" 
                alt="Thumbnail" 
                class="h-20 w-28 object-cover rounded-lg bg-slate-100 dark:bg-slate-850" 
              />
              <div class="space-y-1">
                <span class="px-2 py-0.5 rounded bg-blue-500/10 text-blue-500 text-[9px] font-bold uppercase">{{ work.kategori.nama }}</span>
                <h4 class="font-bold text-sm line-clamp-1">{{ work.judul }}</h4>
                <div class="flex items-center text-[10px] text-slate-400 space-x-2">
                  <span>Rating: ⭐ {{ work.avg_rating.toFixed(1) }}</span>
                  <span>•</span>
                  <!-- Status Moderasi badge -->
                  <span 
                    :class="[
                      'font-bold uppercase text-[8px]',
                      work.status_moderasi === 'PUBLISHED' ? 'text-emerald-500' :
                      work.status_moderasi === 'REJECTED' ? 'text-red-500' : 'text-amber-500'
                    ]"
                  >
                    {{ work.status_moderasi === 'PUBLISHED' ? 'Aktif' : work.status_moderasi === 'REJECTED' ? 'Ditolak' : 'Menunggu Review' }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- TAB CONTENT: UPLOAD KARYA FORM -->
        <div v-else-if="activeTab === 'upload-work'" class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-visible">
          <form @submit.prevent="submitKarya" class="space-y-6">
            <h2 class="text-lg font-bold border-b border-slate-100 dark:border-slate-850 pb-3">Formulir Unggah Karya</h2>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Judul Karya *</label>
                <input v-model="judul" type="text" placeholder="Masukkan judul karya teknologi Anda..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
              </div>
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Kategori Karya *</label>
                <select v-model="kategoriNama" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none">
                  <option value="">-- Pilih Kategori --</option>
                  <option v-for="kat in kategoriOptions" :key="kat" :value="kat">{{ kat }}</option>
                </select>
              </div>
            </div>

            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Deskripsi Detail Karya *</label>
              <textarea v-model="deskripsi" rows="6" placeholder="Tuliskan latar belakang, fitur utama, dan penyelesaian solusi dari karya Anda..." class="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none resize-none"></textarea>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Dosen Pembimbing (Bisa lebih dari satu)</label>
                <div class="flex items-center space-x-2">
                  <input v-model="dosenInput" @keydown.enter.prevent="addDosen" type="text" placeholder="Ketik nama dosen dan tekan Enter..." class="flex-1 px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
                  <button type="button" @click="addDosen" class="px-3 py-2 bg-blue-100 text-blue-600 rounded-lg hover:bg-blue-200 text-sm font-bold">+</button>
                </div>
                <div v-if="dosenPembimbingList.length > 0" class="flex flex-wrap gap-2 pt-2">
                  <span v-for="(dosen, idx) in dosenPembimbingList" :key="idx" class="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-indigo-50 text-indigo-600 border border-indigo-200">
                    {{ dosen }}
                    <button type="button" @click="removeDosen(idx)" class="ml-1.5 text-indigo-400 hover:text-indigo-800">×</button>
                  </span>
                </div>
              </div>
              <div class="space-y-1 relative">
                <label class="block text-xs font-bold text-slate-400 uppercase">Kontributor / Anggota Tim</label>
                <input v-model="searchKontributor" type="text" placeholder="Ketik nama atau email kontributor..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
                
                <!-- Dropdown Search Result -->
                <div v-if="searchKontributor && filteredKontributor.length > 0" class="absolute z-10 w-full mt-1 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-lg max-h-48 overflow-y-auto">
                  <div 
                    v-for="user in filteredKontributor" :key="user.id" 
                    @click="addKontributor(user)"
                    class="px-4 py-2 hover:bg-blue-50 dark:hover:bg-slate-700 cursor-pointer text-sm flex justify-between items-center"
                  >
                    <span>{{ user.first_name }} {{ user.last_name }}</span>
                    <span class="text-xs text-slate-400">{{ user.email }}</span>
                  </div>
                </div>
                <div v-if="searchKontributor && filteredKontributor.length === 0" class="absolute z-10 w-full mt-1 bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-xl shadow-lg px-4 py-2 text-sm text-slate-500">
                  Kontributor tidak ditemukan.
                </div>

                <!-- Selected Kontributor Tags -->
                <div v-if="selectedAnggotaTim.length > 0" class="flex flex-wrap gap-2 pt-2">
                  <span v-for="(user, idx) in selectedAnggotaTim" :key="user.id" class="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-blue-50 text-blue-600 border border-blue-200">
                    {{ user.first_name }} {{ user.last_name }}
                    <button type="button" @click="removeKontributor(idx)" class="ml-1.5 text-blue-400 hover:text-blue-800">×</button>
                  </span>
                </div>
              </div>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Tautan Demo (URL)</label>
                <input v-model="linkDemo" type="url" placeholder="https://demoapp.com" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
              </div>
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Tautan Repositori GitHub (URL)</label>
                <input v-model="linkGithub" type="url" placeholder="https://github.com/user/repo" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
              </div>
            </div>

            <!-- Upload File Inputs -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 border-t border-slate-100 dark:border-slate-850 pt-6">
              <div class="space-y-2">
                <label class="block text-xs font-bold text-slate-400 uppercase">Unggah Gambar Thumbnail * (Rekomendasi 16:9)</label>
                <input type="file" accept="image/*" @change="onThumbnailChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
              </div>
              <div class="space-y-2">
                <label class="block text-xs font-bold text-slate-400 uppercase">Unggah File Media Pendukung (Video Demo / Gambar Tambahan)</label>
                <input type="file" accept="video/*,image/*" @change="onMediaChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
              </div>
            </div>

            <button type="submit" :disabled="uploadLoading" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 rounded-xl text-sm transition-all">
              {{ uploadLoading ? 'Sedang Mengunggah...' : 'Ajukan Karya Sekarang' }}
            </button>
          </form>
        </div>

        <!-- TAB CONTENT: UPLOAD PRESTASI FORM -->
        <div v-else-if="activeTab === 'upload-prestasi'" class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm">
          <form @submit.prevent="submitPrestasi" class="space-y-6">
            <h2 class="text-lg font-bold border-b border-slate-100 dark:border-slate-850 pb-3">Formulir Unggah Prestasi</h2>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Judul Penghargaan / Juara Lomba *</label>
                <input v-model="presJudul" type="text" placeholder="Contoh: Juara 1 Gemastik Bidang Pemrograman..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
              </div>
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Tingkat Prestasi *</label>
                <select v-model="presTingkat" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none">
                  <option value="LOKAL">Lokal</option>
                  <option value="NASIONAL">Nasional</option>
                  <option value="INTERNASIONAL">Internasional</option>
                </select>
              </div>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Tahun Perolehan *</label>
                <input v-model="presTahun" type="number" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
              </div>
              <div class="space-y-1">
                <label class="block text-xs font-bold text-slate-400 uppercase">Unggah Dokumen/Sertifikat Bukti</label>
                <input type="file" accept="image/*,application/pdf" @change="onSertifikatChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
              </div>
            </div>

            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Deskripsi Ringkas Pencapaian *</label>
              <textarea v-model="presDeskripsi" rows="5" placeholder="Ceritakan ringkasan kompetisi, jumlah peserta, dan penyelenggara acara penghargaan tersebut..." class="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none resize-none"></textarea>
            </div>

            <button type="submit" :disabled="uploadLoading" class="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 rounded-xl text-sm transition-all">
              {{ uploadLoading ? 'Sedang Mengunggah...' : 'Simpan Data Prestasi' }}
            </button>
          </form>
        </div>

      </div>

    </div>
  </div>
</template>
