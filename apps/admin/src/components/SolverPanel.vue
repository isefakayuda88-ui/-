<script setup lang="ts">
import { Play } from '@lucide/vue';
</script>

<template>
  <el-space direction="vertical" fill>
    <el-progress :percentage="100" status="success" />
    <el-descriptions :column="1" size="small" border>
      <el-descriptions-item label="状态">succeeded</el-descriptions-item>
      <el-descriptions-item label="可解">true</el-descriptions-item>
      <el-descriptions-item label="slot_peak">3</el-descriptions-item>
    </el-descriptions>
    <el-button type="primary" :icon="Play">运行检测</el-button>
  </el-space>
</template>
