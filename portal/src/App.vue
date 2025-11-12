<template>
  <div class="min-h-screen flex flex-col bg-gray-50 text-gray-800">
    <!-- Header -->
    <header class="bg-white shadow-md">
      <div class="max-w-6xl mx-auto px-4 py-4 flex justify-between items-center">
        <h1 class="text-2xl font-bold text-blue-700">Portal de Sitios</h1>
        <nav class="space-x-6 text-gray-600">
          <RouterLink
            to="/"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Inicio</RouterLink
          >
          <RouterLink
            to="/about"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Acerca de</RouterLink
          >
          <RouterLink
            to="/map"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Mapa</RouterLink
          >
          <RouterLink
            to="/sitios"
            class="hover:text-blue-700 transition-colors"
            active-class="font-semibold text-blue-700"
            >Sitios Historicos</RouterLink
          >
        </nav>
      </div>
    </header>

    <!-- Main content -->
    <main class="flex-1 max-w-6xl mx-auto px-4 py-8">
      <RouterView />
    </main>

    <!-- Footer -->
    <footer class="bg-gray-100 border-t text-center py-4 text-sm text-gray-500">
      © 2025 Portal de Sitios
    </footer>
  </div>
</template>

<script setup>
import { RouterLink, RouterView } from 'vue-router'
</script>

