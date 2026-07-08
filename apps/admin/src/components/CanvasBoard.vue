<script setup lang="ts">
import { onMounted, ref } from 'vue';

const canvasRef = ref<HTMLCanvasElement | null>(null);

onMounted(() => {
  const canvas = canvasRef.value;
  const context = canvas?.getContext('2d');
  if (!canvas || !context) {
    return;
  }
  context.fillStyle = '#eaf1f8';
  context.fillRect(0, 0, canvas.width, canvas.height);
  const tiles = [
    { x: 60, y: 48, type: '一条', layer: 0 },
    { x: 150, y: 48, type: '一条', layer: 0 },
    { x: 240, y: 72, type: '一条', layer: 1 },
  ];
  for (const tile of tiles) {
    context.fillStyle = tile.layer > 0 ? '#fef3c7' : '#ffffff';
    context.strokeStyle = '#334155';
    context.lineWidth = 2;
    context.fillRect(tile.x, tile.y, 72, 96);
    context.strokeRect(tile.x, tile.y, 72, 96);
    context.fillStyle = '#111827';
    context.font = 'bold 16px sans-serif';
    context.textAlign = 'center';
    context.fillText(tile.type, tile.x + 36, tile.y + 54);
  }
});
</script>

<template>
  <canvas ref="canvasRef" class="canvas-board" width="720" height="540" aria-label="关卡画布" />
</template>
