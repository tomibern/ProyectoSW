<template>
  <div class="sitios-view">
    <!-- Header -->
    <div class="header">
      <h1>Sitios Históricos</h1>
    </div>

    <!-- Contenedor principal -->
    <div class="main-container">
      <!-- Panel de filtros (sidebar en desktop, accordion en mobile) -->
      <aside class="filters-panel" :class="{ 'filters-open': filtersOpen }">
        <div class="filters-header">
          <h2>Filtros</h2>
          <button class="btn-toggle-filters" @click="filtersOpen = !filtersOpen">
            {{ filtersOpen ? '✕' : '☰' }}
          </button>
        </div>

        <div class="filters-content" v-show="filtersOpen || isDesktop">
          <!-- Búsqueda por texto -->
          <div class="filter-group">
            <label>Búsqueda</label>
            <input 
              v-model="filters.q" 
              type="text" 
              placeholder="Buscar por nombre..." 
              @input="debouncedSearch"
            />
          </div>

          <!-- Filtro por ciudad -->
          <div class="filter-group">
            <label>Ciudad</label>
            <select v-model="filters.ciudad" @change="applyFilters">
              <option value="">Todas</option>
              <option v-for="ciudad in opciones.ciudades" :key="ciudad" :value="ciudad">
                {{ ciudad }}
              </option>
            </select>
          </div>

          <!-- Filtro por provincia -->
          <div class="filter-group">
            <label>Provincia</label>
            <select v-model="filters.provincia" @change="applyFilters">
              <option value="">Todas</option>
              <option v-for="provincia in opciones.provincias" :key="provincia" :value="provincia">
                {{ provincia }}
              </option>
            </select>
          </div>

          <!-- Filtro por estado de conservación -->
          <div class="filter-group">
            <label>Estado de Conservación</label>
            <select v-model="filters.estado" @change="applyFilters">
              <option value="">Todos</option>
              <option v-for="estado in opciones.estados" :key="estado" :value="estado">
                {{ estado }}
              </option>
            </select>
          </div>

          <!-- Filtro por tags (multiselección) -->
          <div class="filter-group">
            <label>Tags</label>
            <div class="tags-multiselect">
              <div v-for="tag in opciones.tags" :key="tag.id" class="tag-option">
                <label>
                  <input 
                    type="checkbox" 
                    :value="tag.id" 
                    v-model="filters.tags"
                    @change="applyFilters"
                  />
                  {{ tag.nombre }}
                </label>
              </div>
            </div>
          </div>

          <!-- Filtro solo favoritos -->
          <div class="filter-group" v-if="isAuthenticated">
            <label>
              <input 
                type="checkbox" 
                v-model="filters.solo_favoritos"
                @change="applyFilters"
              />
              Solo favoritos
            </label>
          </div>

          <!-- Ordenamiento -->
          <div class="filter-group">
            <label>Ordenar por</label>
            <select v-model="filters.ordenar_por" @change="applyFilters">
              <option value="fechaDeRegistro">Fecha de registro</option>
              <option value="name">Nombre</option>
            </select>
          </div>

          <div class="filter-group">
            <label>Dirección</label>
            <select v-model="filters.direccion" @change="applyFilters">
              <option value="desc">Descendente</option>
              <option value="asc">Ascendente</option>
            </select>
          </div>

          <!-- Botón limpiar filtros -->
          <button class="btn-clear" @click="clearFilters">
            Limpiar filtros
          </button>
        </div>
      </aside>

      <!-- Contenido principal -->
      <main class="content">
        <!-- Toggle vista lista/mapa -->
        <div class="view-toggle">
          <button 
            @click="viewMode = 'list'" 
            :class="{ active: viewMode === 'list' }"
            class="btn-view"
          >
            Lista
          </button>
          <button 
            @click="viewMode = 'map'" 
            :class="{ active: viewMode === 'map' }"
            class="btn-view"
          >
            Mapa
          </button>
        </div>

        <!-- Resultados -->
        <div class="results-info">
          <p>{{ resultados.total }} sitios encontrados</p>
        </div>

        <!-- Grid de tarjetas -->
        <div class="cards-grid" v-if="viewMode === 'list' && resultados.sitios.length > 0">
          <div 
            v-for="sitio in resultados.sitios" 
            :key="sitio.id" 
            class="site-card"
            @click="goToSitio(sitio.id)"
          >
            <div class="card-image">
              <img :src="sitio.image || '/placeholder.jpg'" :alt="sitio.name" />
            </div>
            <div class="card-content">
              <h3>{{ sitio.name }}</h3>
              <p class="location">{{ sitio.ciudad }}, {{ sitio.provincia }}</p>
              <p class="estado">Estado: {{ sitio.estadoConservacion }}</p>
              <div class="tags" v-if="sitio.tags && sitio.tags.length > 0">
                <span 
                  v-for="(tag, index) in sitio.tags.slice(0, 5)" 
                  :key="tag.id"
                  class="tag"
                >
                  {{ tag.nombre }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <!-- Mensaje cuando no hay resultados -->
        <div v-else-if="viewMode === 'list'" class="no-results">
          <p>No se encontraron sitios con los filtros seleccionados.</p>
        </div>

        <!-- Vista de mapa -->
        <div v-if="viewMode === 'map'" class="map-view">
          <SitiosMap 
            :sitios="resultados.sitios"
            :searchCenter="searchCenter"
            @search-nearby="handleMapSearch"
            @site-click="goToSitio"
          />
        </div>

        <!-- Paginación -->
        <div class="pagination" v-if="viewMode === 'list' && resultados.total_paginas > 1">
          <button 
            @click="cambiarPagina(resultados.page - 1)" 
            :disabled="resultados.page === 1"
            class="btn-page"
          >
            ← Anterior
          </button>
          
          <span class="page-info">
            Página {{ resultados.page }} de {{ resultados.total_paginas }}
          </span>
          
          <button 
            @click="cambiarPagina(resultados.page + 1)" 
            :disabled="resultados.page === resultados.total_paginas"
            class="btn-page"
          >
            Siguiente →
          </button>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { searchSitios, getFiltros, searchNearby } from '@/api/sitios/sitios'
import { useAuth } from '@/composables/useAuth'
import SitiosMap from '@/components/SitiosMap.vue'

const router = useRouter()
const route = useRoute()
const { isAuthenticated } = useAuth()

// Estado
const filtersOpen = ref(false)
const isDesktop = ref(window.innerWidth >= 1024)
const viewMode = ref('list')
const searchCenter = ref(null)
const isMapSearch = ref(false) 

const filters = reactive({
  q: '',
  ciudad: '',
  provincia: '',
  estado: '',
  tags: [],
  solo_favoritos: false,
  ordenar_por: 'fechaDeRegistro',
  direccion: 'desc',
  page: 1,
  per_page: 25
})

const opciones = reactive({
  ciudades: [],
  provincias: [],
  estados: [],
  tags: []
})

const resultados = reactive({
  sitios: [],
  total: 0,
  page: 1,
  per_page: 25,
  total_paginas: 0
})

// Detectar cambio de tamaño de pantalla
const handleResize = () => {
  isDesktop.value = window.innerWidth >= 1024
  if (isDesktop.value) {
    filtersOpen.value = true
  }
}

// Debounce para búsqueda
let searchTimeout = null
const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    applyFilters()
  }, 500)
}

// Cargar opciones de filtros
const loadFilterOptions = async () => {
  try {
    const data = await getFiltros()
    Object.assign(opciones, data)
  } catch (err) {
    console.error('Error cargando opciones de filtros:', err)
  }
}

// Aplicar filtros y buscar
const applyFilters = async () => {
  filters.page = 1 // Reset a primera página
  await buscarSitios()
  updateURL()
}

// Buscar sitios
const buscarSitios = async () => {
  try {
    const params = {
      q: filters.q || undefined,
      ciudad: filters.ciudad || undefined,
      provincia: filters.provincia || undefined,
      'tags[]': filters.tags.length > 0 ? filters.tags : undefined,
      estado: filters.estado || undefined,
      solo_favoritos: filters.solo_favoritos || undefined,
      ordenar_por: filters.ordenar_por,
      direccion: filters.direccion,
      page: filters.page,
      per_page: filters.per_page
    }

    const data = await searchSitios(params)
    Object.assign(resultados, data)
  } catch (err) {
    console.error('Error buscando sitios:', err)
  }
}

// Cambiar página
const cambiarPagina = async (page) => {
  if (page < 1 || page > resultados.total_paginas) return
  filters.page = page
  await buscarSitios()
  updateURL()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

// Limpiar filtros
const clearFilters = () => {
  filters.q = ''
  filters.ciudad = ''
  filters.provincia = ''
  filters.estado = ''
  filters.tags = []
  filters.solo_favoritos = false
  filters.ordenar_por = 'fechaDeRegistro'
  filters.direccion = 'desc'
  filters.page = 1
  applyFilters()
}

// Navegar a detalle de sitio
const goToSitio = (id) => {
  router.push({ name: 'sitios', params: { id } })
}

// Manejar búsqueda por mapa
const handleMapSearch = async ({ lat, lng, radius }) => {
  isMapSearch.value = true
  searchCenter.value = { lat, lng }
  
  try {
    const params = {
      lat,
      lng,
      radius,
      ciudad: filters.ciudad || undefined,
      provincia: filters.provincia || undefined,
      'tags[]': filters.tags.length > 0 ? filters.tags : undefined,
      estado: filters.estado || undefined,
      ordenar_por: 'distancia',
      page: filters.page,
      per_page: filters.per_page
    }

    const data = await searchNearby(params)
    Object.assign(resultados, data)
    
    // Actualizar URL con búsqueda geográfica
    updateURLWithMap(lat, lng, radius)
  } catch (err) {
    console.error('Error buscando sitios cercanos:', err)
  }
}

// Sincronizar con URL
const updateURL = () => {
  const query = {}
  if (filters.q) query.q = filters.q
  if (filters.ciudad) query.ciudad = filters.ciudad
  if (filters.provincia) query.provincia = filters.provincia
  if (filters.estado) query.estado = filters.estado
  if (filters.tags.length > 0) query.tags = filters.tags.join(',')
  if (filters.solo_favoritos) query.favoritos = 'true'
  if (filters.ordenar_por !== 'fechaDeRegistro') query.orden = filters.ordenar_por
  if (filters.direccion !== 'desc') query.dir = filters.direccion
  if (filters.page > 1) query.page = filters.page

  router.replace({ query })
}

// Actualizar URL con búsqueda de mapa
const updateURLWithMap = (lat, lng, radius) => {
  const query = {
    ...route.query,
    lat,
    lng,
    radius,
    view: 'map'
  }
  router.replace({ query })
}

// Leer filtros desde URL
const loadFromURL = () => {
  const query = route.query
  if (query.q) filters.q = query.q
  if (query.ciudad) filters.ciudad = query.ciudad
  if (query.provincia) filters.provincia = query.provincia
  if (query.estado) filters.estado = query.estado
  if (query.tags) filters.tags = query.tags.split(',').map(Number)
  if (query.favoritos) filters.solo_favoritos = query.favoritos === 'true'
  if (query.orden) filters.ordenar_por = query.orden
  if (query.dir) filters.direccion = query.dir
  if (query.page) filters.page = parseInt(query.page)
  
  // Cargar vista de mapa si está en la URL
  if (query.view === 'map') {
    viewMode.value = 'map'
  }
  
  // Cargar búsqueda por mapa si hay coordenadas
  if (query.lat && query.lng) {
    const lat = parseFloat(query.lat)
    const lng = parseFloat(query.lng)
    const radius = query.radius ? parseFloat(query.radius) : 5
    
    searchCenter.value = { lat, lng }
    isMapSearch.value = true
    
    // Ejecutar búsqueda por mapa
    handleMapSearch({ lat, lng, radius })
    return // No ejecutar búsqueda normal
  }
}

// Lifecycle
onMounted(async () => {
  window.addEventListener('resize', handleResize)
  if (isDesktop.value) {
    filtersOpen.value = true
  }
  
  await loadFilterOptions()
  loadFromURL()
  await buscarSitios()
})
</script>

<style scoped>
/* MOBILE FIRST */
.sitios-view {
  min-height: 100vh;
  background: #f5f5f5;
}

.header {
  background: white;
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header h1 {
  margin: 0;
  font-size: 24px;
  color: #333;
}

.main-container {
  display: flex;
  flex-direction: column;
}

/* Filtros - Mobile */
.filters-panel {
  background: white;
  border-bottom: 1px solid #e0e0e0;
}

.filters-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.filters-header h2 {
  margin: 0;
  font-size: 18px;
}

.btn-toggle-filters {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  padding: 4px 8px;
}

.filters-content {
  padding: 16px;
}

.filter-group {
  margin-bottom: 16px;
}

.filter-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
}

.filter-group input[type="text"],
.filter-group select {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.tags-multiselect {
  max-height: 200px;
  overflow-y: auto;
  border: 1px solid #ddd;
  border-radius: 6px;
  padding: 8px;
}

.tag-option {
  padding: 6px 0;
}

.tag-option label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-weight: normal;
}

.btn-clear {
  width: 100%;
  padding: 12px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
  margin-top: 8px;
}

.btn-clear:hover {
  background: #dc2626;
}

/* Contenido */
.content {
  padding: 16px;
}

/* Toggle vista lista/mapa */
.view-toggle {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.btn-view {
  padding: 10px 20px;
  border: 2px solid hsla(160, 100%, 37%, 0.3);
  background: var(--color-background);
  color: var(--color-text);
  cursor: pointer;
  border-radius: 8px;
  font-weight: 500;
  font-size: 14px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.btn-view:hover {
  background: hsla(160, 100%, 37%, 0.1);
  border-color: hsla(160, 100%, 37%, 0.6);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.btn-view.active {
  background: hsla(160, 100%, 37%, 1);
  color: white;
  border-color: hsla(160, 100%, 37%, 1);
  box-shadow: 0 4px 12px hsla(160, 100%, 37%, 0.3);
}

.results-info {
  margin-bottom: 16px;
}

.results-info p {
  color: #666;
  font-size: 14px;
}

/* Grid de tarjetas */
.cards-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
  margin-bottom: 24px;
}

.site-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: all 0.3s ease;
}

.site-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.card-image {
  width: 100%;
  height: 200px;
  overflow: hidden;
}

.card-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.card-content {
  padding: 16px;
}

.card-content h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  color: #333;
}

.location {
  color: #666;
  font-size: 14px;
  margin: 4px 0;
}

.estado {
  color: #666;
  font-size: 13px;
  margin: 4px 0;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 12px;
}

.tag {
  display: inline-block;
  padding: 4px 10px;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.no-results {
  text-align: center;
  padding: 48px 16px;
  color: #666;
}

/* Paginación */
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
}

.btn-page {
  padding: 10px 16px;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
}

.btn-page:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.page-info {
  color: #666;
  font-size: 14px;
}

/* TABLET - 768px */
@media (min-width: 768px) {
  .cards-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 20px;
  }

  .header h1 {
    font-size: 28px;
  }

  .content {
    padding: 24px;
  }
}

/* DESKTOP - 1024px */
@media (min-width: 1024px) {
  .main-container {
    flex-direction: row;
    align-items: flex-start;
  }

  .filters-panel {
    width: 300px;
    min-height: calc(100vh - 80px);
    position: sticky;
    top: 0;
    border-bottom: none;
    border-right: 1px solid #e0e0e0;
  }

  .btn-toggle-filters {
    display: none;
  }

  .filters-header {
    border-bottom: 1px solid #e0e0e0;
  }

  .content {
    flex: 1;
    padding: 32px;
  }

  .cards-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 24px;
  }

  .header h1 {
    font-size: 32px;
  }
}

/* DESKTOP LARGE - 1440px */
@media (min-width: 1440px) {
  .cards-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>
