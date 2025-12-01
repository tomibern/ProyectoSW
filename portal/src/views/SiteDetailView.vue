<template>
  <div class="site-detail-root">
    <!-- Hero Section -->
    <div class="hero-section">
      <button class="btn-back" @click="goBack">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path d="M19 12H5M5 12L12 19M5 12L12 5" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        Volver
      </button>
      
      <div class="hero-content">
        <div class="hero-text">
          <h1 class="site-title">{{ site.name || 'Sitio Histórico' }}</h1>
          <div class="location-badge">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" stroke="currentColor" stroke-width="2"/>
              <circle cx="12" cy="10" r="3" stroke="currentColor" stroke-width="2"/>
            </svg>
            {{ site.ciudad }}, {{ site.provincia }}
          </div>
          
          <!-- Descripción con ver más/menos -->
          <div v-if="site.descripcionCompleta" class="site-description">
            <p :class="{ 'truncated': !showFullDescription && isLongDescription }">
              {{ site.descripcionCompleta }}
            </p>
            <button 
              v-if="isLongDescription" 
              @click="showFullDescription = !showFullDescription" 
              class="btn-toggle-description">
              {{ showFullDescription ? 'Ver menos' : 'Ver más' }}
            </button>
          </div>
          <p class="site-description muted" v-else>No hay descripción disponible.</p>
        </div>
        
        <button class="btn-favorite" :class="{active: isFavorite}" @click="toggleFavorite">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" 
                  :fill="isFavorite ? 'currentColor' : 'none'" 
                  stroke="currentColor" 
                  stroke-width="2"/>
          </svg>
          {{ isFavorite ? 'Favorito' : 'Agregar a Favoritos' }}
        </button>
      </div>
    </div>

    <!-- Gallery -->
    <div class="gallery-section" v-if="images.length">
      <div class="main-image">
        <img :src="images[activeImage]" alt="Imagen del sitio" />
      </div>
      <div class="thumbs" v-if="images.length > 1">
        <button 
          v-for="(img, idx) in images" 
          :key="idx" 
          class="thumb" 
          :class="{active: idx === activeImage}"
          @click="activeImage = idx">
          <img :src="img" alt="Miniatura" />
        </button>
      </div>
    </div>
    <div class="gallery-placeholder" v-else>
      <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2"/>
        <circle cx="8.5" cy="8.5" r="1.5" fill="currentColor"/>
        <path d="M21 15l-5-5L5 21" stroke="currentColor" stroke-width="2"/>
      </svg>
      <p>No hay imágenes disponibles</p>
    </div>

    <!-- Map Section -->
    <div class="map-section" v-if="coordinates.lat && coordinates.lng">
      <h2 class="section-title">Ubicación</h2>
      <SiteMap 
        :lat="coordinates.lat" 
        :lng="coordinates.lng" 
        :siteName="site.name || 'Sitio Histórico'"
      />
    </div>
    <div class="map-placeholder" v-else>
      <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
        <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" stroke="currentColor" stroke-width="2"/>
        <circle cx="12" cy="10" r="3" stroke="currentColor" stroke-width="2"/>
      </svg>
      <p>No hay coordenadas disponibles para este sitio</p>
    </div>

    <!-- Reviews Section -->
    <div class="reviews-section">
      <div class="reviews-header">
        <h2>Reseñas</h2>
        <select v-model="reviewsSort" class="sort-select" @change="loadReviews">
          <option value="fecha_desc">Más recientes</option>
          <option value="fecha_asc">Más antiguas</option>
        </select>
      </div>

      <div v-if="reviews.items && reviews.items.length" class="reviews-list">
        <div v-for="r in reviews.items" :key="r.id" class="review-card">
          <div class="review-header">
            <div class="user-info">
              <div class="user-avatar">{{ (r.usuario_nombre?.[0] || '?').toUpperCase() }}</div>
              <div>
                <div class="user-name">{{ r.usuario_nombre }} {{ r.usuario_apellido }}</div>
                <div class="review-date">{{ formatDate(r.fecha_creacion) }}</div>
              </div>
            </div>
            <div class="rating-badge">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
              </svg>
              {{ r.calificacion }}
            </div>
          </div>
          <p class="review-content">{{ r.contenido }}</p>
        </div>

        <div class="pagination" v-if="reviews.totalPages > 1">
          <button @click="changeReviewsPage(reviews.page - 1)" :disabled="reviews.page === 1" class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
          <span class="page-info">{{ reviews.page }} / {{ reviews.totalPages }}</span>
          <button @click="changeReviewsPage(reviews.page + 1)" :disabled="reviews.page === reviews.totalPages" class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M9 18l6-6-6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
      </div>
      <div v-else class="no-reviews">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
          <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" stroke-width="2"/>
        </svg>
        <p>Aún no hay reseñas para este sitio</p>
      </div>

      <!-- Add Review Form -->
      <div class="add-review-card" v-if="!userHasReview">
        <h3>Escribe tu reseña</h3>
        <div class="rating-input">
          <label>Calificación:</label>
          <div class="star-rating">
            <button 
              v-for="star in 5" 
              :key="star"
              type="button"
              class="star-btn"
              :class="{active: star <= newReview.rating}"
              @click="newReview.rating = star">
              <svg width="24" height="24" viewBox="0 0 24 24">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" 
                      :fill="star <= newReview.rating ? 'currentColor' : 'none'" 
                      stroke="currentColor" 
                      stroke-width="2"/>
              </svg>
            </button>
          </div>
        </div>
        <textarea 
          v-model="newReview.text" 
          placeholder="Comparte tu experiencia sobre este sitio histórico..."
          rows="4"
          class="review-textarea"></textarea>
        <button @click="submitReview" class="btn-submit" :disabled="!newReview.text.trim()">
          Publicar reseña
        </button>
      </div>
      
      <!-- Mensaje cuando el usuario ya tiene una reseña -->
      <div class="already-reviewed-card" v-else-if="userHasReview">
        <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
          <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2"/>
        </svg>
        <p>Ya has dejado una reseña en este sitio</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getSitioPorId, agregar_favorito, quitar_favorito, getReviewsDeSitio, crearResena, isFavorito, getImagenesDeSitio } from '@/api/sitios/sitios'
import SiteMap from '@/components/SiteMap.vue'

const route = useRoute()
const router = useRouter()
const site = reactive({})
const images = ref([])
const activeImage = ref(0)
const isFavorite = ref(false)
const coordinates = reactive({ lat: null, lng: null })

// Variables para descripción expandible
const showFullDescription = ref(false)
const isLongDescription = computed(() => {
  return site.descripcionCompleta && site.descripcionCompleta.length > 300
})

const reviews = reactive({ items: [], page: 1, totalPages: 1, total: 0 })
const reviewsSort = ref('fecha_desc')
const newReview = reactive({ rating: 5, text: '' })
const userHasReview = ref(false)

async function loadSite() {
  const id = route.params.id
  try {
    const data = await getSitioPorId(id)
    Object.assign(site, data || {})
    
    // Cargar coordenadas directamente del sitio
    coordinates.lat = data?.lat || null
    coordinates.lng = data?.lon || null
    console.log('Coordenadas del sitio:', coordinates)
          
    // Inicializar array de URLs de imágenes
    images.value = []
    
    // Agregar portada primero si existe
    if (data?.image) {
      images.value.push(data.image)
    }
    
    // Obtener imágenes adicionales del endpoint
    try {
      const imagenesData = await getImagenesDeSitio(id)
      if (Array.isArray(imagenesData)) {
        // Extraer solo las URLs de cada objeto imagen
        imagenesData.forEach(img => {
          if (img.url_imagen && img.url_imagen !== data?.image) {
            images.value.push(img.url_imagen)
          }
        })
      }
    } catch (imgErr) {
      console.warn('No se pudieron cargar las imágenes:', imgErr)
    }
    
    const token = localStorage.getItem('access_token')
    if (token && site.id) {
      try {
        const favoriteStatus = await isFavorito(site.id)
        isFavorite.value = favoriteStatus
      } catch (favErr) {
        console.warn('Could not load favorite status:', favErr)
        isFavorite.value = false
      }
    }
  } catch (err) {
    console.error('Error loading site', err)
  }
}

// Función para volver preservando la navegación
function goBack() {
  // Intenta volver a la página anterior, preservando el historial
  if (window.history.length > 1) {
    router.back()
  } else {
    // Si no hay historial, ir a la lista de sitios
    router.push({ name: 'ver-todos' })
  }
}

// Verificar si el usuario está autenticado
function isAuthenticated() {
  const token = localStorage.getItem('access_token')
  if (!token) return false
  
  try {
    const payload = JSON.parse(atob(token.split('.')[1]))
    return payload.exp * 1000 > Date.now()
  } catch {
    return false
  }
}

async function toggleFavorite() {
  // Punto 9: Verificar autenticación antes de agregar favorito
  if (!isAuthenticated()) {
    alert('Debes iniciar sesión para agregar favoritos')
    router.push({ name: 'home', query: { redirect: route.fullPath } })
    return
  }

  try {
    if (isFavorite.value) {
      await quitar_favorito(site.id)
      isFavorite.value = false
    } else {
      await agregar_favorito(site.id)
      isFavorite.value = true
    }
  } catch (err) {
    console.error('Error al cambiar favorito:', err)
    alert('No se pudo actualizar el favorito. Intenta nuevamente.')
  }
}

function changeReviewsPage(page) {
  if (page < 1 || page > reviews.totalPages) return
  reviews.page = page
  loadReviews()
}

async function loadReviews() {
  if (!site.id) {
    console.warn("No site ID available yet")
    return
  }

  try {
    const data = await getReviewsDeSitio(site.id, {
      page: reviews.page,
      limit: 5,
      sort: reviewsSort.value
    })

    // Manejar tanto el formato antiguo como el nuevo
    if (data.reviews) {
      reviews.items = data.reviews || []
      userHasReview.value = data.tiene_resena || false
    } else {
      // Formato antiguo (array directo o con items)
      reviews.items = Array.isArray(data) ? data : (data.items || [])
      userHasReview.value = false
    }
    reviews.total = data.total || reviews.items.length
    reviews.totalPages = data.total_paginas || 1
  } catch (err) {
    console.error("Error cargando reseñas:", err)
    reviews.items = []
    reviews.total = 0
    reviews.totalPages = 1
  }
}

async function submitReview() {
  // Punto 8: Verificar autenticación antes de enviar reseña
  if (!isAuthenticated()) {
    alert('Debes iniciar sesión para escribir una reseña')
    router.push({ name: 'home', query: { redirect: route.fullPath } })
    return
  }

  if (userHasReview.value) {
    alert('Ya has dejado una reseña en este sitio')
    return
  }

  if (!newReview.text.trim()) {
    alert('Por favor escribe una reseña')
    return
  }

  try {
    await crearResena(site.id, {
      calificacion: newReview.rating,
      contenido: newReview.text
    })
    
    newReview.text = ''
    newReview.rating = 5
    reviews.page = 1
    await loadReviews()
    alert('¡Reseña publicada exitosamente!')
  } catch (err) {
    console.error('Error al enviar reseña:', err)
    const errorMsg = err.response?.data?.error || err.message || 'Intenta nuevamente.'
    alert('No se pudo publicar la reseña. ' + errorMsg)
  }
}

function formatDate(isoString) {
  if (!isoString) return ''
  const date = new Date(isoString)
  return date.toLocaleDateString('es-AR', { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric' 
  })
}

onMounted(async () => {
  await loadSite()
  await loadReviews()
})
</script>

<style scoped>
.site-detail-root {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
  background: #f9fafb;
}

/* Hero Section */
.hero-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 32px;
  color: white;
  margin-bottom: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.btn-back {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  padding: 8px 16px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s;
  margin-bottom: 20px;
}

.btn-back:hover {
  background: rgba(255, 255, 255, 0.3);
}

.hero-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 24px;
}

.hero-text {
  flex: 1;
}

.site-title {
  margin: 0 0 12px 0;
  font-size: 2.5rem;
  font-weight: 700;
  line-height: 1.2;
}

.location-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(255, 255, 255, 0.2);
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  margin-bottom: 16px;
}

.site-description {
  margin: 16px 0 0 0;
}

.site-description p {
  font-size: 16px;
  line-height: 1.6;
  margin: 0 0 8px 0;
  opacity: 0.95;
  transition: all 0.3s ease;
}

.site-description p.truncated {
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-toggle-description {
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  color: white;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  margin-top: 8px;
}

.btn-toggle-description:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-1px);
}

.muted {
  opacity: 0.7;
  font-style: italic;
}

.btn-favorite {
  display: flex;
  align-items: center;
  gap: 8px;
  background: white;
  color: #667eea;
  border: none;
  padding: 12px 24px;
  border-radius: 12px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.2s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.btn-favorite:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-favorite.active {
  background: #ffd54f;
  color: #c67c00;
}

/* Gallery */
.gallery-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.main-image {
  width: 100%;
  height: 400px;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 16px;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.thumbs {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding: 4px 0;
}

.thumb {
  flex-shrink: 0;
  width: 80px;
  height: 60px;
  border: 3px solid transparent;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.2s;
  padding: 0;
  background: transparent;
}

.thumb:hover {
  transform: scale(1.05);
  border-color: #667eea;
}

.thumb.active {
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.gallery-placeholder {
  background: white;
  border: 2px dashed #e5e7eb;
  border-radius: 16px;
  padding: 60px 20px;
  text-align: center;
  color: #9ca3af;
  margin-bottom: 24px;
}

.gallery-placeholder svg {
  margin-bottom: 12px;
  opacity: 0.5;
}

/* Map Section */
.map-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.section-title {
  margin: 0 0 20px 0;
  font-size: 1.5rem;
  color: #1f2937;
  font-weight: 700;
}

.map-placeholder {
  background: white;
  border: 2px dashed #e5e7eb;
  border-radius: 16px;
  padding: 60px 20px;
  text-align: center;
  color: #9ca3af;
  margin-bottom: 24px;
}

.map-placeholder svg {
  margin-bottom: 12px;
  opacity: 0.5;
}

.map-placeholder p {
  margin: 0;
  font-size: 15px;
}

/* Reviews Section */
.reviews-section {
  background: white;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.reviews-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f3f4f6;
}

.reviews-header h2 {
  margin: 0;
  font-size: 1.75rem;
  color: #1f2937;
}

.sort-select {
  padding: 8px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: white;
  cursor: pointer;
  font-size: 14px;
}

.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.review-card {
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.2s;
}

.review-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: #d1d5db;
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 16px;
}

.user-name {
  font-weight: 600;
  color: #1f2937;
  font-size: 15px;
}

.review-date {
  font-size: 13px;
  color: #6b7280;
}

.rating-badge {
  display: flex;
  align-items: center;
  gap: 4px;
  background: #ffd54f;
  color: #c67c00;
  padding: 6px 12px;
  border-radius: 20px;
  font-weight: 600;
  font-size: 14px;
}

.review-content {
  color: #374151;
  line-height: 1.6;
  margin: 0;
  font-size: 15px;
}

.no-reviews {
  text-align: center;
  padding: 60px 20px;
  color: #9ca3af;
}

.no-reviews svg {
  margin-bottom: 12px;
  opacity: 0.5;
}

.no-reviews p {
  margin: 0;
  font-size: 16px;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  padding: 16px 0;
}

.page-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: white;
  cursor: pointer;
  transition: all 0.2s;
}

.page-btn:hover:not(:disabled) {
  background: #f9fafb;
  border-color: #667eea;
  color: #667eea;
}

.page-btn:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-info {
  font-size: 14px;
  color: #6b7280;
  font-weight: 500;
}

/* Add Review */
.add-review-card {
  margin-top: 32px;
  padding-top: 32px;
  border-top: 2px solid #f3f4f6;
}

.add-review-card h3 {
  margin: 0 0 20px 0;
  font-size: 1.25rem;
  color: #1f2937;
}

/* Already Reviewed Message */
.already-reviewed-card {
  margin-top: 32px;
  padding: 40px 20px;
  border-top: 2px solid #f3f4f6;
  text-align: center;
  background: #f0fdf4;
  border-radius: 12px;
}

.already-reviewed-card svg {
  color: #10b981;
  margin-bottom: 16px;
}

.already-reviewed-card p {
  margin: 0;
  font-size: 16px;
  color: #059669;
  font-weight: 500;
}

.rating-input {
  margin-bottom: 16px;
}

.rating-input label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #374151;
}

.star-rating {
  display: flex;
  gap: 4px;
}

.star-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  padding: 0;
  color: #d1d5db;
  transition: all 0.2s;
}

.star-btn.active {
  color: #ffd54f;
}

.star-btn:hover {
  transform: scale(1.1);
}

.review-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-family: inherit;
  font-size: 15px;
  line-height: 1.5;
  resize: vertical;
  margin-bottom: 16px;
}

.review-textarea:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.btn-submit {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 12px 32px;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-submit:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Responsive */
@media (max-width: 768px) {
  .site-detail-root {
    padding: 16px;
  }

  .hero-section {
    padding: 24px 20px;
  }

  .hero-content {
    flex-direction: column;
  }

  .site-title {
    font-size: 1.75rem;
  }

  .main-image {
    height: 250px;
  }

  .reviews-section {
    padding: 20px;
  }

  .reviews-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }
}
</style>
