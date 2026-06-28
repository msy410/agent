<script setup lang="ts">
import { RouterView } from 'vue-router'
import { onMounted } from 'vue'
import { useProfileStore } from '@/stores/profile'
import { useLearningStore } from '@/stores/learning'

const profileStore = useProfileStore()
const learningStore = useLearningStore()

onMounted(() => {
  profileStore.loadProfile()
  learningStore.load()
})
</script>

<template>
  <el-container style="min-height:100vh">
    <el-header class="app-header">
      <span class="app-title">算法课智能学习系统</span>
      <el-menu
        mode="horizontal"
        :ellipsis="false"
        background-color="#409eff"
        text-color="#fff"
        active-text-color="#ffd04b"
        router
        class="app-menu"
      >
        <el-menu-item index="/dashboard">学习总览</el-menu-item>
        <el-menu-item index="/profile">学习画像</el-menu-item>
        <el-menu-item index="/resources">资源生成</el-menu-item>
        <el-menu-item index="/plan">路径规划</el-menu-item>
        <el-menu-item index="/recommend">知识推荐</el-menu-item>
        <el-menu-item index="/quiz">能力测评</el-menu-item>
        <el-menu-item index="/code">代码执行</el-menu-item>
        <el-menu-item index="/visualize">算法可视化</el-menu-item>
        <el-menu-item index="/tutor">智能答疑</el-menu-item>
        <el-menu-item index="/assessment">学习评估</el-menu-item>
      </el-menu>
    </el-header>
    <el-main>
      <RouterView />
    </el-main>
  </el-container>
</template>

<style>
* { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.app-header {
  background:#409eff;
  display:flex;
  align-items:center;
  gap:18px;
  padding:0 18px;
}
.app-title {
  color:white;
  font-size:18px;
  font-weight:700;
  white-space:nowrap;
}
.app-menu {
  border:none;
  flex:1;
  min-width:0;
}
</style>
