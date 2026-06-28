import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useProfileStore = defineStore('profile', () => {
  const profile = ref<any>(null)

  const setProfile = (p: any) => {
    profile.value = p
    localStorage.setItem('learningProfile', JSON.stringify(p))
  }

  const loadProfile = () => {
    const saved = localStorage.getItem('learningProfile')
    if (saved) profile.value = JSON.parse(saved)
  }

  return { profile, setProfile, loadProfile }
})
