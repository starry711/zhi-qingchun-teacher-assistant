import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    isAuthenticated: false
  }),

  getters: {
    userRole: (state) => state.user?.role || '',
    isAdmin: (state) => state.user?.role === 'admin',
    isTeacher: (state) => state.user?.role === 'teacher',
    isStudent: (state) => state.user?.role === 'student',
    canAccessAllFeatures() {
      return this.isAdmin || this.isTeacher
    }
  },
  
  actions: {
    login(userData) {
      this.user = userData
      this.isAuthenticated = true
      localStorage.setItem('user', JSON.stringify(userData))
      localStorage.setItem('isAuthenticated', 'true')
    },
    
    logout() {
      this.user = null
      this.isAuthenticated = false
      localStorage.removeItem('user')
      localStorage.removeItem('isAuthenticated')
    },
    
    checkAuth() {
      const savedUser = localStorage.getItem('user')
      const isAuthenticated = localStorage.getItem('isAuthenticated')
      
      if (savedUser && isAuthenticated === 'true') {
        try {
          this.user = JSON.parse(savedUser)
          this.isAuthenticated = true
        } catch (e) {
          this.user = null
          this.isAuthenticated = false
          localStorage.removeItem('user')
          localStorage.removeItem('isAuthenticated')
        }
      }
    }
  }
})
