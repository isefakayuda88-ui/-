<script setup lang="ts">
import { ChartNoAxesCombined, Database, Layers, Settings, Shield } from '@lucide/vue';
import { computed } from 'vue';

import ConfigCenterPage from './pages/ConfigCenterPage.vue';
import DataDashboardPage from './pages/DataDashboardPage.vue';
import LevelEditorPage from './pages/LevelEditorPage.vue';
import RiskAuditPage from './pages/RiskAuditPage.vue';
import { type AdminPage, useAdminShellStore } from './stores/adminShell';

const shell = useAdminShellStore();
const pages: Array<{ key: AdminPage; label: string; icon: unknown }> = [
  { key: 'dashboard', label: '数据看板', icon: ChartNoAxesCombined },
  { key: 'levels', label: '关卡编辑', icon: Layers },
  { key: 'config', label: '配置中心', icon: Settings },
  { key: 'risk', label: '风控审计', icon: Shield },
];

const activeComponent = computed(() => {
  if (shell.activePage === 'dashboard') {
    return DataDashboardPage;
  }
  if (shell.activePage === 'config') {
    return ConfigCenterPage;
  }
  if (shell.activePage === 'risk') {
    return RiskAuditPage;
  }
  return LevelEditorPage;
});
</script>

<template>
  <div class="admin-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>麻将胡了</strong>
        <small>运营后台</small>
      </div>
      <nav class="nav-list">
        <button
          v-for="page in pages"
          :key="page.key"
          type="button"
          class="nav-button"
          :class="{ 'is-active': shell.activePage === page.key }"
          @click="shell.open(page.key)"
        >
          <component :is="page.icon" :size="18" />
          <span>{{ page.label }}</span>
        </button>
      </nav>
    </aside>
    <main class="main">
      <header class="toolbar">
        <el-space>
          <Database :size="18" />
          <strong>{{ pages.find((page) => page.key === shell.activePage)?.label }}</strong>
        </el-space>
        <el-tag type="success">{{ shell.adminUser }}</el-tag>
      </header>
      <component :is="activeComponent" />
    </main>
  </div>
</template>
