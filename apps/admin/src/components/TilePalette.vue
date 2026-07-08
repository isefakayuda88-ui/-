<script setup lang="ts">
const tiles = ['一条', '二条', '三条', '东风', '发财', '白板'];
</script>

<template>
  <div class="tile-palette">
    <button v-for="tile in tiles" :key="tile" class="tile-swatch" type="button">
      {{ tile }}
    </button>
  </div>
</template>
