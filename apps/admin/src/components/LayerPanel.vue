<template>
  <el-form label-position="top">
    <el-form-item label="层级">
      <el-input-number :model-value="1" :min="0" :max="12" />
    </el-form-item>
    <el-form-item label="X / Y">
      <el-space>
        <el-input-number :model-value="120" :min="0" />
        <el-input-number :model-value="160" :min="0" />
      </el-space>
    </el-form-item>
    <el-form-item label="slot_hash">
      <el-input model-value="slot_hash_preview" />
    </el-form-item>
  </el-form>
</template>
