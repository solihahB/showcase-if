<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '~/stores/auth'
import { useApiFetch, useApiRaw } from '~/composables/useApi'

const authStore = useAuthStore()
const apiRaw = useApiRaw()

// Proteksi Khusus Admin
onMounted(() => {
  if (!authStore.isLoggedIn) {
    navigateTo('/login')
  } else if (!authStore.isAdmin) {
    navigateTo('/dashboard')
  } else {
    fetchQueue()
    fetchUsers()
  }
})

// UI Tabs
const activeTab = ref('moderation') // moderation | data-entry

// State Data
const moderationQueue = ref<any[]>([])
const queueLoading = ref(false)
const usersList = ref<any[]>([])

// State Form Data Entry Sentral
const targetUserId = ref<number | null>(null)
const entryType = ref('karya') // karya | prestasi

// Form Karya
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
  return usersList.value.filter(u => 
    u.id !== targetUserId.value && // exclude target user
    !selectedAnggotaTim.value.find(s => s.id === u.id) && // exclude already selected
    (u.first_name.toLowerCase().includes(q) || u.last_name.toLowerCase().includes(q) || u.email.toLowerCase().includes(q))
  ).slice(0, 5)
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

// Form Prestasi
const presJudul = ref('')
const presDeskripsi = ref('')
const presTingkat = ref('LOKAL')
const presTahun = ref(new Date().getFullYear())
const presSertifikatFile = ref<File | null>(null)

const actionLoading = ref(false)
const actionError = ref('')
const actionSuccess = ref(false)

// Fetch semua karya untuk disaring moderasi
async function fetchQueue() {
  queueLoading.value = true
  try {
    const allWorks = await apiRaw.fetch<any[]>('/showcase/karya')
    moderationQueue.value = allWorks
  } catch (err) {
    console.error('Gagal mengambil antrean moderasi.')
  } finally {
    queueLoading.value = false
  }
}

// Fetch list user sivitas akademika
async function fetchUsers() {
  try {
    const users = await apiRaw.fetch<any[]>('/users')
    usersList.value = users
  } catch (err) {
    console.error('Gagal mengambil daftar pengguna.')
  }
}

// Approve/Reject moderasi
async function handleModerasi(karyaId: number, status: string) {
  try {
    await apiRaw.fetch(`/showcase/admin/karya/${karyaId}/moderasi?status=${status}`, {
      method: 'POST'
    })
    fetchQueue()
  } catch (err) {
    alert('Gagal memproses moderasi karya.')
  }
}

// Event File input
function onThumbnailChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) thumbnailFile.value = files[0]
}

function onMediaChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) mediaFile.value = files[0]
}

function onSertifikatChange(e: Event) {
  const files = (e.target as HTMLInputElement).files
  if (files && files.length > 0) presSertifikatFile.value = files[0]
}

// Submit Data Entry Karya mewakili user lain
async function submitEntryKarya() {
  actionError.value = ''
  actionSuccess.value = false
  
  if (!targetUserId.value || !judul.value || !deskripsi.value || !kategoriNama.value || !thumbnailFile.value) {
    actionError.value = 'Silakan pilih user sasaran, isi field wajib, dan unggah thumbnail.'
    return
  }
  
  actionLoading.value = true
  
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
    
    await apiRaw.fetch(`/showcase/admin/karya/create-as-admin?target_user_id=${targetUserId.value}`, {
      method: 'POST',
      body: formData
    })
    
    actionSuccess.value = true
    
    // Reset Form
    judul.value = ''
    deskripsi.value = ''
    kategoriNama.value = ''
    thumbnailFile.value = null
    mediaFile.value = null
    linkDemo.value = ''
    linkGithub.value = ''
    dosenPembimbingList.value = []
    dosenInput.value = ''
    selectedAnggotaTim.value = []
    targetUserId.value = null
    
    fetchQueue()
  } catch (err: any) {
    actionError.value = err.data?.message || 'Gagal menyimpan entri karya admin.'
  } finally {
    actionLoading.value = false
  }
}

// Submit Data Entry Prestasi mewakili user lain
async function submitEntryPrestasi() {
  actionError.value = ''
  actionSuccess.value = false
  
  if (!targetUserId.value || !presJudul.value || !presDeskripsi.value || !presTahun.value) {
    actionError.value = 'Silakan pilih user sasaran dan isi field wajib prestasi.'
    return
  }
  
  actionLoading.value = true
  
  try {
    const formData = new FormData()
    formData.append('judul', presJudul.value)
    formData.append('deskripsi', presDeskripsi.value)
    formData.append('tingkat', presTingkat.value)
    formData.append('tahun', String(presTahun.value))
    
    if (presSertifikatFile.value) {
      formData.append('sertifikat', presSertifikatFile.value)
    }
    
    await apiRaw.fetch(`/showcase/admin/prestasi/create-as-admin?target_user_id=${targetUserId.value}`, {
      method: 'POST',
      body: formData
    })
    
    actionSuccess.value = true
    
    // Reset Form
    presJudul.value = ''
    presDeskripsi.value = ''
    presTingkat.value = 'LOKAL'
    presTahun.value = new Date().getFullYear()
    presSertifikatFile.value = null
    targetUserId.value = null
  } catch (err: any) {
    actionError.value = err.data?.message || 'Gagal menyimpan entri prestasi admin.'
  } finally {
    actionLoading.value = false
  }
}
</script>

<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
    <div v-if="authStore.isAdmin" class="space-y-8">
      
      <!-- HEADER PANEL -->
      <div class="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 dark:border-slate-800 pb-5">
        <div class="space-y-1">
          <h1 class="text-3xl font-extrabold tracking-tight">🛡️ Panel Administrasi</h1>
          <p class="text-sm text-slate-500 dark:text-slate-400">Verifikasi portofolio prodi dan masukkan data sentral mewakili sivitas akademika.</p>
        </div>
        
        <!-- Toggle Tabs -->
        <div class="flex bg-slate-100 dark:bg-slate-900 p-1 rounded-xl text-xs font-bold shadow-inner">
          <button 
            @click="activeTab = 'moderation'"
            :class="['px-5 py-2.5 rounded-lg transition-all', activeTab === 'moderation' ? 'bg-white dark:bg-[#111625] text-blue-600 shadow-sm' : 'text-slate-500']"
          >
            Antrean Moderasi
          </button>
          <button 
            @click="activeTab = 'data-entry'"
            :class="['px-5 py-2.5 rounded-lg transition-all', activeTab === 'data-entry' ? 'bg-white dark:bg-[#111625] text-blue-600 shadow-sm' : 'text-slate-500']"
          >
            ✍️ Data Entry Sentral
          </button>
        </div>
      </div>

      <!-- MESSAGES DISPLAY -->
      <div v-if="actionError" class="bg-red-500/10 border border-red-500/20 text-red-500 text-xs px-4 py-3 rounded-xl">
        {{ actionError }}
      </div>
      <div v-if="actionSuccess" class="bg-emerald-500/10 border border-emerald-500/20 text-emerald-500 text-xs px-4 py-3 rounded-xl">
        Aksi berhasil diselesaikan dan disimpan!
      </div>

      <!-- TAB: MODERASI KARYA -->
      <div v-if="activeTab === 'moderation'" class="space-y-6">
        <div v-if="queueLoading" class="space-y-4">
          <div v-for="n in 3" :key="n" class="h-20 bg-slate-200 dark:bg-slate-800 rounded-xl animate-pulse"></div>
        </div>
        
        <div v-else-if="moderationQueue.length === 0" class="text-center py-16 bg-white dark:bg-[#111625] rounded-3xl border border-slate-200 dark:border-slate-800 text-slate-400 text-sm">
          ✅ Semua karya sudah terverifikasi. Tidak ada antrean.
        </div>
        
        <div v-else class="bg-white dark:bg-[#111625] rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm overflow-hidden">
          <table class="w-full text-left border-collapse text-xs">
            <thead>
              <tr class="bg-slate-50 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-slate-400 font-bold uppercase tracking-wider">
                <th class="p-4">Karya</th>
                <th class="p-4">Kategori</th>
                <th class="p-4">Pengunggah</th>
                <th class="p-4">Status</th>
                <th class="p-4 text-center">Aksi Moderasi</th>
              </tr>
            </thead>
            <tbody>
              <tr 
                v-for="work in moderationQueue" 
                :key="work.id" 
                class="border-b border-slate-100 dark:border-slate-850 hover:bg-slate-50/50 dark:hover:bg-slate-900/30"
              >
                <!-- Detail Karya -->
                <td class="p-4">
                  <div class="flex items-center space-x-3">
                    <img :src="work.thumbnail ? `http://127.0.0.1:8000${work.thumbnail}` : '/Logo.png'" class="h-10 w-16 object-cover rounded" />
                    <div>
                      <div class="font-bold text-sm text-slate-800 dark:text-slate-100">{{ work.judul }}</div>
                      <div class="text-[10px] text-slate-400">ID: {{ work.id }}</div>
                    </div>
                  </div>
                </td>
                
                <td class="p-4 font-semibold text-slate-650">{{ work.kategori.nama }}</td>
                
                <!-- Pengunggah -->
                <td class="p-4">
                  <div class="font-semibold">{{ work.user.first_name }} {{ work.user.last_name }}</div>
                  <div class="text-[10px] text-slate-450 uppercase font-bold">{{ work.user.role }}</div>
                </td>
                
                <!-- Status -->
                <td class="p-4">
                  <span 
                    :class="[
                      'px-2 py-0.5 rounded font-bold uppercase text-[9px]',
                      work.status_moderasi === 'PUBLISHED' ? 'bg-emerald-500/10 text-emerald-500' :
                      work.status_moderasi === 'REJECTED' ? 'bg-red-500/10 text-red-500' : 'bg-amber-500/10 text-amber-500'
                    ]"
                  >
                    {{ work.status_moderasi }}
                  </span>
                </td>
                
                <!-- Tombol Moderasi -->
                <td class="p-4 text-center">
                  <div class="flex justify-center space-x-2">
                    <button 
                      v-if="work.status_moderasi !== 'PUBLISHED'" 
                      @click="handleModerasi(work.id, 'PUBLISHED')"
                      class="bg-emerald-500 hover:bg-emerald-600 text-white font-bold px-3 py-1.5 rounded-lg"
                    >
                      Setujui (Publish)
                    </button>
                    <button 
                      v-if="work.status_moderasi !== 'REJECTED'" 
                      @click="handleModerasi(work.id, 'REJECTED')"
                      class="bg-red-500 hover:bg-red-600 text-white font-bold px-3 py-1.5 rounded-lg"
                    >
                      Tolak
                    </button>
                  </div>
                </td>

              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- TAB: DATA ENTRY SENTRAL (PROXY DATA ENTRY) -->
      <div v-else-if="activeTab === 'data-entry'" class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-8 overflow-visible">
        
        <div class="space-y-4">
          <h2 class="text-xl font-bold border-b border-slate-100 dark:border-slate-850 pb-3">Formulir Data Entry Sentral</h2>
          
          <!-- Pilihan Sivitas Akademika -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-2">
              <label class="block text-xs font-bold text-slate-400 uppercase">Pilih Sivitas Akademika Sasaran *</label>
              <select 
                v-model="targetUserId" 
                class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none font-semibold text-slate-800 dark:text-slate-100"
              >
                <option :value="null">-- Cari & Pilih User --</option>
                <option v-for="user in usersList" :key="user.id" :value="user.id">
                  {{ user.first_name }} {{ user.last_name }} ({{ user.role }}) - {{ user.email }}
                </option>
              </select>
            </div>
            
            <div class="space-y-2">
              <label class="block text-xs font-bold text-slate-400 uppercase">Tipe Data Entry *</label>
              <div class="flex space-x-4 pt-1">
                <label class="flex items-center space-x-2 text-sm font-semibold cursor-pointer">
                  <input type="radio" v-model="entryType" value="karya" class="h-4 w-4 text-blue-600"/>
                  <span>Karya / Proyek Teknologi</span>
                </label>
                <label class="flex items-center space-x-2 text-sm font-semibold cursor-pointer">
                  <input type="radio" v-model="entryType" value="prestasi" class="h-4 w-4 text-blue-600"/>
                  <span>Prestasi / Penghargaan</span>
                </label>
              </div>
            </div>
          </div>
        </div>

        <!-- SUB FORM: ENTRY KARYA -->
        <form v-if="entryType === 'karya'" @submit.prevent="submitEntryKarya" class="space-y-6 border-t border-slate-100 dark:border-slate-850 pt-6">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Judul Karya *</label>
              <input v-model="judul" type="text" placeholder="Masukkan judul karya..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
            </div>
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Kategori Bidang *</label>
              <select v-model="kategoriNama" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none">
                <option value="">-- Pilih Kategori --</option>
                <option v-for="kat in kategoriOptions" :key="kat" :value="kat">{{ kat }}</option>
              </select>
            </div>
          </div>

          <div class="space-y-1">
            <label class="block text-xs font-bold text-slate-400 uppercase">Deskripsi Detail Karya *</label>
            <textarea v-model="deskripsi" rows="5" placeholder="Tuliskan isi deskripsi proyek teknologi..." class="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none resize-none"></textarea>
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

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mt-4">
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Tautan Demo (URL)</label>
              <input v-model="linkDemo" type="url" placeholder="https://demo.com" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
            </div>
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Tautan GitHub (URL)</label>
              <input v-model="linkGithub" type="url" placeholder="https://github.com/..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6 pt-4 border-t border-slate-100 dark:border-slate-850">
            <div class="space-y-2">
              <label class="block text-xs font-bold text-slate-400 uppercase">Unggah Thumbnail Gambar *</label>
              <input type="file" accept="image/*" @change="onThumbnailChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
            </div>
            <div class="space-y-2">
              <label class="block text-xs font-bold text-slate-400 uppercase">Unggah Video Demo Proyek</label>
              <input type="file" accept="video/*" @change="onMediaChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
            </div>
          </div>

          <button 
            type="submit" 
            :disabled="actionLoading"
            class="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-sm transition-all"
          >
            {{ actionLoading ? 'Sedang Menyimpan...' : 'Simpan Karya Mewakili Pengguna' }}
          </button>
        </form>

        <!-- SUB FORM: ENTRY PRESTASI -->
        <form v-else @submit.prevent="submitEntryPrestasi" class="space-y-6 border-t border-slate-100 dark:border-slate-850 pt-6">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Nama Penghargaan / Juara *</label>
              <input v-model="presJudul" type="text" placeholder="Contoh: Juara 2 Cybersecurity Competition..." class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
            </div>
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Tingkatan *</label>
              <select v-model="presTingkat" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none">
                <option value="LOKAL">Lokal</option>
                <option value="NASIONAL">Nasional</option>
                <option value="INTERNASIONAL">Internasional</option>
              </select>
            </div>
            <div class="space-y-1">
              <label class="block text-xs font-bold text-slate-400 uppercase">Tahun Perolehan *</label>
              <input v-model="presTahun" type="number" class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"/>
            </div>
          </div>

          <div class="space-y-1">
            <label class="block text-xs font-bold text-slate-400 uppercase">Deskripsi Prestasi *</label>
            <textarea v-model="presDeskripsi" rows="4" placeholder="Tuliskan rincian pencapaian kompetisi..." class="w-full px-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none resize-none"></textarea>
          </div>

          <div class="space-y-2">
            <label class="block text-xs font-bold text-slate-400 uppercase">Unggah Dokumen Sertifikat Bukti</label>
            <input type="file" accept="image/*,application/pdf" @change="onSertifikatChange" class="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-xs file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"/>
          </div>

          <button 
            type="submit" 
            :disabled="actionLoading"
            class="w-full bg-indigo-600 hover:bg-indigo-700 text-white font-bold py-3 rounded-xl text-sm transition-all"
          >
            {{ actionLoading ? 'Sedang Menyimpan...' : 'Simpan Prestasi Mewakili Pengguna' }}
          </button>
        </form>

      </div>

    </div>
  </div>
</template>
