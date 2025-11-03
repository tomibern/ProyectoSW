<template>
  <div class="hero text-center">
    <h2 class="text-2xl font-bold mb-2">{{ title }}</h2>
    <div class="flex justify-center">
      <input
        v-model="searchQuery"
        :placeholder="placeholder"
        class="border rounded-l px-3 py-2 w-2/3"
      />
      <button @click="emitSearch" class="bg-blue-600 text-white px-4 rounded-r">
        🔍
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  title: String,
  placeholder: String
})
const emit = defineEmits(['search'])
const searchQuery = ref('')

const emitSearch = () => {
  emit('search', searchQuery.value)
}
</script>
