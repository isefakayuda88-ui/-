<script setup lang="ts">
import { Save } from '@lucide/vue';

import CanvasBoard from '../components/CanvasBoard.vue';
import LayerPanel from '../components/LayerPanel.vue';
import PublishDrawer from '../components/PublishDrawer.vue';
import SolverPanel from '../components/SolverPanel.vue';
import TilePalette from '../components/TilePalette.vue';
</script>

<template>
  <section class="page">
    <div class="split">
      <div class="panel">
        <div class="panel-header">
          <strong>关卡编辑器</strong>
          <el-button type="primary" :icon="Save" />
        </div>
        <div class="panel-body">
          <CanvasBoard />
        </div>
      </div>
      <aside class="panel">
        <div class="panel-header"><strong>编辑工具</strong></div>
        <div class="panel-body">
          <el-tabs model-value="tiles">
            <el-tab-pane label="牌组" name="tiles"><TilePalette /></el-tab-pane>
            <el-tab-pane label="属性" name="layers"><LayerPanel /></el-tab-pane>
            <el-tab-pane label="检测" name="solver"><SolverPanel /></el-tab-pane>
            <el-tab-pane label="发布" name="publish"><PublishDrawer /></el-tab-pane>
          </el-tabs>
        </div>
      </aside>
    </div>
  </section>
</template>
