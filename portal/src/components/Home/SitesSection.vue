<template>
  <section class="sites-section">
    <div class="flex justify-between items-center mb-2">
      <h3 class="text-lg font-semibold">{{ title }}</h3>
      <a href="#" class="text-blue-600 text-sm">Ver todos ›</a>
    </div>

    <div v-if="sites.length" class="grid grid-cols-2 gap-3">
      <SiteCard v-for="site in sites" :key="site.id" :site="site" />
    </div>
    <div v-else class="text-gray-500 text-sm">No hay contenido</div>
  </section>
</template>

<script setup>
import SiteCard from './SiteCard.vue'

defineProps({
  title: String,
  sites: {
    type: Array,
    default: () => []
  }
})
</script>
