<script setup lang="ts">
const rows = [
  { user_id: 'rank_user', risk_score: 0.8, reason_code: 'fast_click', ghosted: false },
  { user_id: 'ghost_user', risk_score: 1.0, reason_code: 'script_pattern', ghosted: true },
];
</script>

<template>
  <el-table :data="rows" border>
    <el-table-column prop="user_id" label="用户" />
    <el-table-column prop="risk_score" label="风险分" />
    <el-table-column prop="reason_code" label="原因" />
    <el-table-column prop="ghosted" label="幽灵限流" />
  </el-table>
</template>
