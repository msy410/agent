import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', redirect: '/dashboard' },
    { path: '/dashboard', name: 'dashboard', component: () => import('@/views/DashboardView.vue') },
    { path: '/profile', name: 'profile', component: () => import('@/views/ProfileView.vue') },
    { path: '/resources', name: 'resources', component: () => import('@/views/ResourceView.vue') },
    { path: '/plan', name: 'plan', component: () => import('@/views/PlanView.vue') },
    { path: '/recommend', name: 'recommend', component: () => import('@/views/RecommendView.vue') },
    { path: '/quiz', name: 'quiz', component: () => import('@/views/QuizView.vue') },
    { path: '/code', name: 'code', component: () => import('@/views/CodeView.vue') },
    { path: '/visualize', name: 'visualize', component: () => import('@/views/VisualizeView.vue') },
    { path: '/tutor', name: 'tutor', component: () => import('@/views/TutorView.vue') },
    { path: '/assessment', name: 'assessment', component: () => import('@/views/AssessmentView.vue') },
  ],
})

export default router
