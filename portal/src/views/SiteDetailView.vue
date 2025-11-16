<template>
  <div class="site-detail-root">
    <div class="top">
      <button class="btn-link" @click="$router.back()">← Volver</button>
      <div class="title-area">
        <h1 class="site-title">{{ site.name || 'Sitio' }}</h1>
        <div class="meta">
          <span class="location">{{ site.ciudad }}, {{ site.provincia }}</span>
          <button class="fav-btn" :class="{active: isFavorite}" @click="toggleFavorite">
            <span v-if="isFavorite">★ Favorito</span>
            <span v-else>☆ Marcar favorito</span>
          </button>
        </div>
      </div>
    </div>

    <div class="layout">
      <aside class="gallery">
        <div class="main-image" v-if="images.length">
          <img :src="images[activeImage]" alt="Imagen principal" />
        </div>
        <div class="placeholder" v-else>
          <div class="img-placeholder">No hay imágenes</div>
        </div>
        <div class="thumbs">
          <button v-for="(img, idx) in images" :key="idx" class="thumb" @click="activeImage = idx">
            <img :src="img" alt="thumb" />
          </button>
        </div>
      </aside>

      <section class="main">
        <div class="summary">
          <h2>Descripción</h2>
          <p v-if="site.description">{{ site.description }}</p>
          <p v-else class="muted">No hay descripción disponible.</p>
        </div>

        <div class="map" id="site-map">
          <!-- Aquí irá el mapa (placeholder) -->
          <div class="map-placeholder">MAPA - pendiente de integrar</div>
        </div>

        <div class="reviews">
          <div class="reviews-header">
            <h3>Reseñas</h3>
            <div class="reviews-controls">
              <select v-model="reviewsSort">
                <option value="fecha_desc">Fecha: más nueva</option>
                <option value="fecha_asc">Fecha: más antigua</option>
              </select>
            </div>
          </div>

          <div v-if="reviews.items && reviews.items.length">
            <ul class="review-list">
              <li v-for="r in reviews.items" :key="r.id" class="review-item">
                <div class="review-head">
                  <strong>{{ r.usuario_nombre }} {{ r.usuario_apellido }}</strong>
                  <span class="rating">{{ r.calificacion }} / 5</span>
                </div>
                <div class="review-body">{{ r.contenido || r.extracto || '...' }}</div>
                <div class="review-meta">{{ r.fecha || r.fecha_creacion }}</div>
              </li>
            </ul>

            <div class="pager">
              <button @click="changeReviewsPage(reviews.page - 1)" :disabled="reviews.page === 1">Anterior</button>
              <span>Página {{ reviews.page }} / {{ reviews.totalPages }}</span>
              <button @click="changeReviewsPage(reviews.page + 1)" :disabled="reviews.page === reviews.totalPages">Siguiente</button>
            </div>
          </div>
          <div v-else class="no-reviews">Aún no hay reseñas.</div>

          <div class="add-review">
            <h4>Agregar reseña (esqueleto)</h4>
            <textarea v-model="newReview.text" placeholder="Escribe tu reseña aquí..." rows="4"></textarea>
            <div class="add-actions">
              <select v-model.number="newReview.rating">
                <option :value="5">5</option>
                <option :value="4">4</option>
                <option :value="3">3</option>
                <option :value="2">2</option>
                <option :value="1">1</option>
              </select>
              <button @click="submitReview" class="btn-primary">Enviar reseña</button>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getSitioPorId, agregar_favorito, quitar_favorito, isFavorito, getReviewsDeSitio } from '@/api/sitios/sitios'

const route = useRoute()
const site = reactive({})
const images = ref([])
const activeImage = ref(0)
const isFavorite = ref(false)

const reviews = reactive({ items: [], page: 1, totalPages: 1, total: 0 })
const reviewsSort = ref('fecha_desc')
const newReview = reactive({ rating: 5, text: '' })

async function loadSite() {
  const id = route.params.id
  try {
    const data = await getSitioPorId(id)
    Object.assign(site, data || {})
    images.value = []
    // intentar poblar imágenes desde distintos campos
    if (data) {
      if (data.image) images.value.push(data.image)
      if (data.images && Array.isArray(data.images)) images.value.push(...data.images)
    }
    
    // Solo verificar favorito si hay usuario autenticado
    const token = localStorage.getItem('access_token')
    if (token && site.id) {
      try {
        isFavorite.value = await isFavorito(site.id)
      } catch (favErr) {
        console.warn('Could not load favorite status:', favErr)
        isFavorite.value = false
      }
    }

  } catch (err) {
    console.error('Error loading site', err)
  }
}

async function toggleFavorite() {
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
  const page = reviews.page
  const per_page = 5
  
  // Asegurar que site.id existe antes de llamar
  if (!site.id) {
    console.warn("No site ID available yet")
    return
  }

  try {
    const data = await getReviewsDeSitio(site.id, page, per_page)

    reviews.items = data.items || []
    reviews.total = data.total || 0
    reviews.totalPages = data.total_paginas || 1
  } catch (err) {
    console.error("Error cargando reseñas:", err)
    reviews.items = []
    reviews.total = 0
    reviews.totalPages = 1
  }
}


async function submitReview() {
  // placeholder: integrar envío de reseña
  alert('Enviar reseña no implementado — esqueleto guardado localmente')
}

onMounted(async () => {
  await loadSite()
  await loadReviews()
})
</script>

<style scoped>
.site-detail-root { max-width:1100px; margin: 0 auto; padding: 18px }
.top { display:flex; align-items:flex-start; gap:16px }
.btn-link { background:transparent; border:none; color:#0b5fff; cursor:pointer }
.title-area { flex:1 }
.site-title { margin:0; font-size:1.6rem }
.meta { display:flex; gap:12px; align-items:center; margin-top:6px }
.fav-btn { background:#fff; border:1px solid #ddd; padding:6px 10px; border-radius:6px; cursor:pointer }
.fav-btn.active { background: #ffefc6; border-color:#ffcf4d }
.layout { display:grid; grid-template-columns: 340px 1fr; gap:18px; margin-top:18px }
.gallery { background:#fff; padding:12px; border:1px solid #eee; border-radius:8px }
.main-image img { width:100%; height:220px; object-fit:cover; border-radius:6px }
.thumbs { display:flex; gap:8px; margin-top:8px; overflow:auto }
.thumb img { width:64px; height:48px; object-fit:cover; border-radius:4px }
.thumb { background:transparent; border:none; padding:0; cursor:pointer }
.map { margin-top:16px }
.map-placeholder { height:240px; background:#f3f4f6; border:1px dashed #d1d5db; display:flex; align-items:center; justify-content:center; color:#6b7280 }
.reviews { margin-top:18px; }
.review-list { list-style:none; padding:0; margin:0 }
.review-item { padding:12px; border:1px solid #eee; border-radius:6px; margin-bottom:8px; background:#fff }
.review-head { display:flex; justify-content:space-between; align-items:center }
.add-review textarea { width:100%; margin-top:8px }
.add-actions { display:flex; gap:8px; align-items:center; margin-top:8px }
.btn-primary { background:#0b5fff; color:#fff; border:none; padding:8px 12px; border-radius:6px }
.muted { color:#6b7280 }

@media (max-width: 900px) {
  .layout { grid-template-columns: 1fr }
}
</style>
