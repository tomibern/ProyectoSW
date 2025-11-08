<template>
  <div class="site-card border rounded-lg p-2 shadow hover:shadow-md transition">
    <div class="bg-gray-200 h-24 rounded mb-2"></div>
    <h4 class="font-semibold">{{ site.name }}</h4>
    <p class="text-sm text-gray-600">{{ site.city }}</p>
    <p v-if="site.rating" class="text-yellow-500 text-sm">⭐ {{ site.rating }}</p>
  </div>
</template>

<script setup>
defineProps({
  site: Object
})
</script>
