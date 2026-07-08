<template>
  <el-form label-position="top">
    <el-form-item label="namespace">
      <el-input model-value="gameplay" />
    </el-form-item>
    <el-form-item label="schema_json">
      <el-input
        type="textarea"
        :autosize="{ minRows: 5, maxRows: 8 }"
        model-value='{"type":"object","properties":{"slot_capacity":{"type":"integer"}}}'
      />
    </el-form-item>
    <el-form-item label="value_json">
      <el-input
        type="textarea"
        :autosize="{ minRows: 5, maxRows: 8 }"
        model-value='{"slot_capacity":7}'
      />
    </el-form-item>
  </el-form>
</template>
