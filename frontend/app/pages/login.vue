<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '~/stores/auth'
import { useApiRaw } from '~/composables/useApi'

const authStore = useAuthStore()
const apiRaw = useApiRaw()

const isLoginTab = ref(true)
const errorMessage = ref('')
const successMessage = ref('')

// Form Inputs
const email = ref('')
const password = ref('')
const firstName = ref('')
const lastName = ref('')
const role = ref('MAHASISWA')
const nimNip = ref('')
const bio = ref('')
const linkedinUrl = ref('')
const githubUrl = ref('')

// Roles mapping
const rolesList = [
  { value: 'MAHASISWA', label: 'Mahasiswa (email: @mhs.kampus.ac.id)' },
  { value: 'DOSEN', label: 'Dosen (email: @kampus.ac.id)' },
  { value: 'TENDIK', label: 'Tenaga Kependidikan (email: @kampus.ac.id)' }
]

async function handleLogin() {
  errorMessage.value = ''
  successMessage.value = ''
  
  if (!email.value || !password.value) {
    errorMessage.value = 'Silakan isi email dan password Anda.'
    return
  }
  
  try {
    const data = await apiRaw.fetch<any>('/auth/login', {
      method: 'POST',
      body: {
        email: email.value,
        password: password.value
      }
    })
    // Save to Pinia and redirect
    authStore.setAuth(data)
    navigateTo('/dashboard')
  } catch (err: any) {
    errorMessage.value = err.data?.message || 'Login gagal. Periksa kembali email & password Anda.'
  }
}

async function handleRegister() {
  errorMessage.value = ''
  successMessage.value = ''
  
  if (!email.value || !password.value || !firstName.value || !lastName.value) {
    errorMessage.value = 'Harap isi seluruh field bertanda bintang (*).'
    return
  }
  
  try {
    const response = await apiRaw.fetch<any>('/auth/register', {
      method: 'POST',
      body: {
        email: email.value,
        password: password.value,
        first_name: firstName.value,
        last_name: lastName.value,
        role: role.value,
        nim_nip: nimNip.value,
        bio: bio.value,
        linkedin_url: linkedinUrl.value,
        github_url: githubUrl.value
      }
    })
    successMessage.value = response.message || 'Registrasi berhasil! Silakan masuk menggunakan akun baru Anda.'
    // Reset Form
    isLoginTab.value = true
    password.value = ''
  } catch (err: any) {
    errorMessage.value = err.data?.message || 'Registrasi gagal.'
  }
}
</script>

<template>
  <div class="max-w-md mx-auto px-4 py-20">
    <div class="bg-white dark:bg-[#111625] p-8 rounded-3xl border border-slate-200 dark:border-slate-800 shadow-xl space-y-8">
      
      <!-- TABS LOGIN/REGISTRASI -->
      <div class="flex border-b border-slate-250 dark:border-slate-800">
        <button
          @click="isLoginTab = true; errorMessage = ''; successMessage = ''"
          :class="[
            'w-1/2 pb-3 text-center text-sm font-bold border-b-2 transition-all',
            isLoginTab ? 'border-blue-600 text-blue-600 dark:text-blue-400 dark:border-blue-400' : 'border-transparent text-slate-400'
          ]"
        >
          Masuk
        </button>
        <button
          @click="isLoginTab = false; errorMessage = ''; successMessage = ''"
          :class="[
            'w-1/2 pb-3 text-center text-sm font-bold border-b-2 transition-all',
            !isLoginTab ? 'border-blue-600 text-blue-600 dark:text-blue-400 dark:border-blue-400' : 'border-transparent text-slate-400'
          ]"
        >
          Daftar Akun
        </button>
      </div>

      <!-- MESSAGES -->
      <div v-if="errorMessage" class="bg-red-500/10 border border-red-500/20 text-red-500 text-xs px-4 py-3 rounded-xl">
        {{ errorMessage }}
      </div>
      <div v-if="successMessage" class="bg-emerald-500/10 border border-emerald-500/20 text-emerald-500 text-xs px-4 py-3 rounded-xl">
        {{ successMessage }}
      </div>

      <!-- FORM LOGIN -->
      <form v-if="isLoginTab" @submit.prevent="handleLogin" class="space-y-5">
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">Email Kampus</label>
          <input 
            v-model="email" 
            type="email" 
            placeholder="nama@mhs.kampus.ac.id atau @kampus.ac.id"
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm focus:ring-1 focus:ring-blue-500 outline-none"
          />
        </div>
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">Password</label>
          <input 
            v-model="password" 
            type="password" 
            placeholder="••••••••"
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm focus:ring-1 focus:ring-blue-500 outline-none"
          />
        </div>
        <button 
          type="submit" 
          class="w-full bg-gradient-to-r from-blue-600 to-indigo-600 text-white font-bold py-3 rounded-xl text-sm shadow-md hover:shadow-lg shadow-blue-500/10 transition-all"
        >
          Masuk Sekarang
        </button>
      </form>

      <!-- FORM REGISTRASI -->
      <form v-else @submit.prevent="handleRegister" class="space-y-4">
        <!-- Role -->
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">Status Peran</label>
          <select 
            v-model="role" 
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
          >
            <option v-for="r in rolesList" :key="r.value" :value="r.value">{{ r.label }}</option>
          </select>
        </div>

        <!-- Nama Depan / Belakang -->
        <div class="grid grid-cols-2 gap-4">
          <div class="space-y-1">
            <label class="block text-xs font-bold text-slate-400 uppercase">Nama Depan *</label>
            <input 
              v-model="firstName" 
              type="text" 
              placeholder="John"
              class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
            />
          </div>
          <div class="space-y-1">
            <label class="block text-xs font-bold text-slate-400 uppercase">Nama Belakang *</label>
            <input 
              v-model="lastName" 
              type="text" 
              placeholder="Doe"
              class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
            />
          </div>
        </div>

        <!-- NIM/NIP -->
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">NIM / NIP / NIDN</label>
          <input 
            v-model="nimNip" 
            type="text" 
            placeholder="Contoh: 064002100012"
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
          />
        </div>

        <!-- Email -->
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">Email Kampus Aktif *</label>
          <input 
            v-model="email" 
            type="email" 
            placeholder="Contoh: john@mhs.kampus.ac.id"
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
          />
        </div>

        <!-- Password -->
        <div class="space-y-1">
          <label class="block text-xs font-bold text-slate-400 uppercase">Buat Password *</label>
          <input 
            v-model="password" 
            type="password" 
            placeholder="Minimal 6 karakter"
            class="w-full px-4 py-2.5 rounded-xl bg-slate-50 dark:bg-slate-900 border border-slate-250 dark:border-slate-800 text-sm outline-none"
          />
        </div>

        <button 
          type="submit" 
          class="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 rounded-xl text-sm shadow-md transition-all pt-2"
        >
          Daftarkan Akun
        </button>
      </form>

    </div>
  </div>
</template>
