<template>
  <div class="profile-root">
    <!-- Hero Header -->
    <header class="profile-header">
      <div class="avatar-wrapper">
        <img 
          v-if="avatarSrc" 
          :src="avatarSrc" 
          :alt="profileName" 
          class="avatar" 
          @error="onAvatarError" 
        />
        <div v-else class="avatar-placeholder">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <circle cx="12" cy="10" r="3" fill="currentColor"/>
            <path d="M6.168 18.849A4 4 0 0110 16h4a4 4 0 013.834 2.855" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
      </div>
      <div class="profile-info">
        <h1 class="name">{{ profileName }}</h1>
        <p v-if="profileEmail" class="email">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
            <rect x="3" y="5" width="18" height="14" rx="2" stroke="currentColor" stroke-width="2"/>
            <path d="M3 7l9 6 9-6" stroke="currentColor" stroke-width="2"/>
          </svg>
          {{ profileEmail }}
        </p>
      </div>
    </header>

    <!-- Tabs Navigation -->
    <nav class="tabs">
      <button 
        :class="{active: activeTab==='reviews'}" 
        @click="switchTab('reviews')"
        class="tab-btn">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" stroke-width="2"/>
        </svg>
        Mis reseñas
      </button>
      <button 
        :class="{active: activeTab==='favorites'}" 
        @click="switchTab('favorites')"
        class="tab-btn">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
          <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" stroke="currentColor" stroke-width="2"/>
        </svg>
        Mis sitios favoritos
      </button>
    </nav>

    <!-- Controls -->
    <section class="controls">
      <label class="sort-label">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
          <path d="M3 6h18M7 12h10M11 18h2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        Ordenar:
        <select v-model="order" @change="reloadCurrent()" class="sort-select">
          <option value="desc">Fecha: más nueva</option>
          <option value="asc">Fecha: más antigua</option>
        </select>
      </label>
    </section>

    <!-- Content Area -->
    <main class="list-area">
      <!-- Reviews Tab -->
      <div v-if="activeTab === 'reviews'">
        <div class="items-grid" v-if="reviews.items && reviews.items.length > 0">
          <div v-for="r in reviews.items" :key="r.id" class="item-card">
            <div class="card-header">
              <h3 class="site-title">{{ r.nombre_sitio || r.sitio_nombre || 'Sitio sin nombre' }}</h3>
              <div class="rating-badge">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
                </svg>
                {{ r.rating || r.calificacion || 0 }}
              </div>
            </div>
            <div class="card-meta">
              <div class="meta-item">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                  <path d="M12 6v6l4 2" stroke="currentColor" stroke-width="2"/>
                </svg>
                {{ formatDate(r.fecha || r.created_at || r.fecha_creacion) }}
              </div>
              <span :class="['estado-badge', getEstadoBadgeClass(r.estado)]">
                {{ getEstadoTexto(r.estado) }}
              </span>
            </div>
            
            <!-- Motivo de rechazo (solo si está rechazada) -->
            <div v-if="r.estado && r.estado.toUpperCase() === 'RECHAZADA' && r.motivo_rechazo" class="motivo-rechazo">
              <div class="motivo-header">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                  <path d="M12 8v4M12 16h.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                <strong>Motivo del rechazo:</strong>
              </div>
              <p class="motivo-texto">{{ r.motivo_rechazo }}</p>
            </div>
            <p class="card-excerpt">{{ r.extracto  }}</p>
            
            <div class="card-actions">
              <button @click="goToSite(r.site?.id || r.sitio_id)" class="btn-view" :disabled="!r.site?.id && !r.sitio_id">
                Ver sitio
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </button>
              <button @click="confirmDeleteReview(r)" class="btn-delete" title="Eliminar reseña">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                  <path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                  <path d="M10 11v6M14 11v6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                Eliminar
              </button>
            </div>
          </div>
        </div>

        <div v-else-if="!loading" class="empty-state">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
            <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" stroke="currentColor" stroke-width="2"/>
          </svg>
          <p>Aún no escribiste reseñas</p>
        </div>

        <div class="pagination" v-if="reviews.totalPages > 1">
          <button 
            :disabled="reviews.page === 1 || loading" 
            @click="changePage('reviews', reviews.page - 1)"
            class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
          <span class="page-info">{{ reviews.page }} / {{ reviews.totalPages }}</span>
          <button 
            :disabled="reviews.page === reviews.totalPages || loading" 
            @click="changePage('reviews', reviews.page + 1)"
            class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M9 18l6-6-6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
      </div>

      <!-- Favorites Tab -->
      <div v-if="activeTab === 'favorites'">
        <div class="items-grid" v-if="favorites.items && favorites.items.length > 0">
          <div v-for="s in favorites.items" :key="s.id" class="item-card">
            <div class="card-header">
              <h3 class="site-title">{{ s.name || s.nombre || 'Sitio sin nombre' }}</h3>
              <div class="location-tag">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z" stroke="currentColor" stroke-width="2"/>
                  <circle cx="12" cy="10" r="3" stroke="currentColor" stroke-width="2"/>
                </svg>
                {{ s.ciudad || s.city || '' }}{{ s.ciudad && s.provincia ? ', ' : '' }}{{ s.provincia || s.province || '' }}
              </div>
            </div>
            <p class="card-excerpt">{{ s.description || s.descripcionBreve || s.descripcion || 'Sin descripción' }}</p>
            <button @click="goToSite(s.id)" class="btn-view" :disabled="!s.id">
              Ver detalle
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
                <path d="M5 12h14M12 5l7 7-7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
        </div>

        <div v-else-if="!loading" class="empty-state">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none">
            <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z" stroke="currentColor" stroke-width="2"/>
          </svg>
          <p>Aún no marcaste ningún sitio como favorito</p>
        </div>

        <div class="pagination" v-if="favorites.totalPages > 1">
          <button 
            :disabled="favorites.page === 1 || loading" 
            @click="changePage('favorites', favorites.page - 1)"
            class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
          <span class="page-info">{{ favorites.page }} / {{ favorites.totalPages }}</span>
          <button 
            :disabled="favorites.page === favorites.totalPages || loading" 
            @click="changePage('favorites', favorites.page + 1)"
            class="page-btn">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none">
              <path d="M9 18l6-6-6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
      </div>
    </main>

    <!-- Loading State -->
    <div v-if="loading" class="loading-overlay">
      <div class="spinner"></div>
      <p>Cargando...</p>
    </div>

    <!-- Modal de confirmación para eliminar reseña -->
    <div v-if="showDeleteModal" class="modal-overlay" @click="cancelDelete">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>¿Eliminar reseña?</h3>
          <button @click="cancelDelete" class="btn-close-modal">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
        <div class="modal-body">
          <p>Esta acción no se puede deshacer. Tu reseña será eliminada permanentemente.</p>
          <div v-if="reviewToDelete" class="review-preview">
            <strong>{{ reviewToDelete.nombre_sitio || reviewToDelete.sitio_nombre }}</strong>
            <div class="preview-rating">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
              </svg>
              {{ reviewToDelete.rating || reviewToDelete.calificacion }}
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button @click="cancelDelete" class="btn-cancel">Cancelar</button>
          <button @click="deleteReview" class="btn-confirm-delete">Eliminar</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { getPerfil, getReviews, getFavorites } from '@/api/perfil';
import { eliminarResena } from '@/api/sitios/sitios';
import placeholderAvatar from '@/assets/logo.svg';

export default {
  name: 'ProfileView',
  computed: {
    // Backend returns { id, name, lastname, email, avatar }
    profileName() {
      const name = this.profile?.name || '';
      const lastname = this.profile?.lastname || '';
      const full = [name, lastname].filter(Boolean).join(' ');
      return full || 'Usuario';
    },
    profileEmail() {
      return this.profile?.email || '';
    },
    profilePicture() {
      // backend field is `avatar` (remote link). Fallback handled via avatarSrc.
      return this.profile?.avatar || '';
    }
  },
  data() {
    return {
      profile: {},
      activeTab: 'reviews',
      order: 'desc',
  loading: false,
  avatarSrc: placeholderAvatar,
  reviews: { items: [], page: 1, totalPages: 1, total: 0 },
  favorites: { items: [], page: 1, totalPages: 1, total: 0 },
  // Estado para modal de eliminación
  showDeleteModal: false,
  reviewToDelete: null
    };
  },
  async mounted() {
    await this.loadProfile();
    await this.loadCurrent();
  },
  methods: {
    async loadProfile() {
      try {
        this.loading = true;
        const data = await getPerfil();
        console.log('Profile data received:', data); // Debug log
        // backend returns { id, name, lastname, email, avatar }
        this.profile = data || {};
        
        // Manejo más flexible del avatar
        const avatarVal = this.profile?.avatar || this.profile?.picture;
        console.log('Avatar value:', avatarVal); // Debug log
        
        if (avatarVal && typeof avatarVal === 'string' && avatarVal.trim() !== '') {
          // Aceptar URLs http/https O paths relativos
          if (/^https?:\/\//.test(avatarVal) || avatarVal.startsWith('/') || avatarVal.startsWith('@/')) {
            this.avatarSrc = avatarVal;
            console.log('Using avatar:', this.avatarSrc); // Debug log
          } else {
            // Si no es URL válida, usar placeholder
            console.log('Invalid avatar URL, using placeholder'); // Debug log
            this.avatarSrc = placeholderAvatar;
          }
        } else {
          // No hay avatar, usar placeholder
          console.log('No avatar provided, using placeholder'); // Debug log
          this.avatarSrc = placeholderAvatar;
        }
      } catch (err) {
        // Log error; route is expected to be protected so unauthenticated responses shouldn't reach the UI
        console.error('Error loading profile:', err);
        this.profile = {};
        this.avatarSrc = placeholderAvatar;
      } finally {
        this.loading = false;
      }
    },
    onAvatarError(event) {
      console.warn('Avatar failed to load, using placeholder');
      console.log('Failed avatar URL:', event.target?.src);
      this.avatarSrc = placeholderAvatar;
      
      // Si incluso el placeholder falla, usar null para mostrar el SVG
      if (event.target?.src === placeholderAvatar) {
        console.error('Placeholder avatar also failed');
        this.avatarSrc = null;
      }
    },
    switchTab(tab) {
      this.activeTab = tab;
      this.reloadCurrent();
    },
    async loadCurrent() {
      if (this.activeTab === 'reviews') {
        await this.loadReviews(this.reviews.page);
      } else {
        await this.loadFavorites(this.favorites.page);
      }
    },
    async reloadCurrent() {
      // reset to page 1 on order change/tab change
      if (this.activeTab === 'reviews') this.reviews.page = 1;
      else this.favorites.page = 1;
      await this.loadCurrent();
    },
    async loadReviews(page = 1) {
      try {
        this.loading = true;
        // API espera 'page'|'pagina', 'limit'|'por_pagina', 'orden'|'sort' y 'direccion'|'order'
        const params = { page, limit: 25, orden: 'fecha_creacion', direccion: this.order };
        const res = await getReviews(params);
        console.log('Reviews API response:', res); // Debug log
        // backend devuelve { data: [...], total: N, total_paginas: M }
        const items = (res && res.data) ? res.data : [];
        const total = (res && typeof res.total !== 'undefined') ? res.total : (items.length || 0);
        const totalPages = (res && typeof res.total_paginas !== 'undefined') ? res.total_paginas : Math.max(1, Math.ceil(total / 25));
        this.reviews = {
          items: items || [],
          page: page,
          totalPages: totalPages,
          total: total
        };
        console.log('Reviews loaded:', this.reviews); // Debug log
      } catch (err) {
        console.error('Error loading reviews:', err);
        this.reviews = { items: [], page: 1, totalPages: 1, total: 0 };
      } finally {
        this.loading = false;
      }
    },
    async loadFavorites(page = 1) {
      try {
        this.loading = true;
        const params = { page, limit: 25, orden: 'fecha_creacion', direccion: this.order };
        const res = await getFavorites(params);
        console.log('Favorites API response:', res); // Debug log
        const items = (res && res.data) ? res.data : [];
        const total = (res && typeof res.total !== 'undefined') ? res.total : (items.length || 0);
        const totalPages = (res && typeof res.total_paginas !== 'undefined') ? res.total_paginas : Math.max(1, Math.ceil(total / 25));
        this.favorites = {
          items: items || [],
          page: page,
          totalPages: totalPages,
          total: total
        };
        console.log('Favorites loaded:', this.favorites); // Debug log
      } catch (err) {
        console.error('Error loading favorites:', err);
        this.favorites = { items: [], page: 1, totalPages: 1, total: 0 };
      } finally {
        this.loading = false;
      }
    },
    changePage(type, page) {
      if (type === 'reviews') this.loadReviews(page);
      else this.loadFavorites(page);
    },
    formatDate(iso) {
      if (!iso) return '';
      const d = new Date(iso);
      return d.toLocaleDateString();
    },
    goToSite(siteId) {
      if (!siteId) {
        console.error('No site ID provided');
        return;
      }
      console.log('Navigating to site:', siteId);
      this.$router.push({ name: 'sitios', params: { id: siteId } });
    },
    // Funciones para eliminar reseña
    confirmDeleteReview(review) {
      this.reviewToDelete = review;
      this.showDeleteModal = true;
    },
    cancelDelete() {
      this.showDeleteModal = false;
      this.reviewToDelete = null;
    },
    async deleteReview() {
      if (!this.reviewToDelete) return;

      try {
        await eliminarResena(this.reviewToDelete.id);
        
        // Cerrar modal
        this.showDeleteModal = false;
        this.reviewToDelete = null;
        
        // Recargar reseñas
        await this.loadReviews(this.reviews.page);
        
        alert('Reseña eliminada exitosamente');
      } catch (err) {
        console.error('Error al eliminar reseña:', err);
        alert('No se pudo eliminar la reseña. ' + (err.response?.data?.error || 'Intenta nuevamente.'));
      }
    },
    getEstadoBadgeClass(estado) {
      // Retorna la clase CSS según el estado de la reseña
      const estadoUpper = (estado || '').toUpperCase();
      if (estadoUpper === 'APROBADA' || estadoUpper === 'APROBADO' || estadoUpper === 'PUBLICADO') return 'estado-aprobado';
      if (estadoUpper === 'PENDIENTE') return 'estado-pendiente';
      if (estadoUpper === 'RECHAZADA' || estadoUpper === 'RECHAZADO') return 'estado-rechazado';
      return 'estado-default';
    },
    getEstadoTexto(estado) {
      // Retorna el texto a mostrar según el estado
      const estadoUpper = (estado || '').toUpperCase();
      if (estadoUpper === 'APROBADA') return 'Aprobada';
      if (estadoUpper === 'APROBADO') return 'Aprobado';
      if (estadoUpper === 'PUBLICADO') return 'Publicado';
      if (estadoUpper === 'PENDIENTE') return 'Pendiente';
      if (estadoUpper === 'RECHAZADA') return 'Rechazada';
      if (estadoUpper === 'RECHAZADO') return 'Rechazado';
      return estado || 'Sin estado';
    }
  }
};
</script>

<style scoped>
/* Root Container */
.profile-root {
  max-width: 1400px;
  margin: 0 auto;
  padding: 32px;
  background: #f9fafb;
  min-height: calc(100vh - 160px);
}

/* Hero Header */
.profile-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 32px;
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  color: white;
}

.avatar-wrapper {
  flex-shrink: 0;
}

.avatar {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  object-fit: cover;
  border: 4px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.avatar-placeholder {
  width: 96px;
  height: 96px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  border: 4px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.profile-info {
  flex: 1;
}

.name {
  margin: 0 0 8px 0;
  font-size: 2rem;
  font-weight: 700;
  color: white;
}

.email {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0;
  font-size: 15px;
  color: rgba(255, 255, 255, 0.9);
}

/* Tabs Navigation */
.tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.tab-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 24px;
  background: white;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  color: #6b7280;
  cursor: pointer;
  transition: all 0.2s;
}

.tab-btn:hover {
  border-color: #667eea;
  color: #667eea;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.tab-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: transparent;
  color: white;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

/* Controls */
.controls {
  background: white;
  padding: 16px 20px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.sort-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
}

.sort-select {
  padding: 8px 16px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: white;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
}

.sort-select:hover {
  border-color: #667eea;
}

.sort-select:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

/* Items Grid */
.items-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

@media (max-width: 1200px) {
  .items-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .items-grid {
    grid-template-columns: 1fr;
  }
}

@media (min-width: 1600px) {
  .items-grid {
    grid-template-columns: repeat(4, 1fr);
  }
  
  .profile-root {
    max-width: 1600px;
    padding: 40px;
  }
}

.item-card {
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 24px;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  min-height: 200px;
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12);
  border-color: #667eea;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}

.site-title {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 700;
  color: #1f2937;
  line-height: 1.4;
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
  flex-shrink: 0;
}

.location-tag {
  display: flex;
  align-items: center;
  gap: 4px;
  color: #667eea;
  font-size: 13px;
  font-weight: 500;
  flex-shrink: 0;
}

.card-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #6b7280;
  font-size: 13px;
  margin-bottom: 12px;
}

.card-excerpt {
  color: #4b5563;
  font-size: 14px;
  line-height: 1.6;
  margin: 0 0 16px 0;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.btn-view {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  margin-top: auto;
}

.btn-view:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-view:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

/* Empty State */
.empty-state {
  background: white;
  border: 2px dashed #e5e7eb;
  border-radius: 16px;
  padding: 60px 20px;
  text-align: center;
  color: #9ca3af;
}

.empty-state svg {
  margin: 0 auto 16px;
  opacity: 0.5;
}

.empty-state p {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  padding: 24px 0;
}

.page-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: white;
  cursor: pointer;
  transition: all 0.2s;
  color: #6b7280;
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
  font-weight: 600;
}

/* Loading Overlay */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
  z-index: 1000;
}

.spinner {
  width: 48px;
  height: 48px;
  border: 4px solid #f3f4f6;
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-overlay p {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #667eea;
}

/* Responsive */
@media (max-width: 768px) {
  .profile-root {
    padding: 16px;
  }

  .profile-header {
    padding: 24px 20px;
    flex-direction: column;
    text-align: center;
  }

  .avatar, .avatar-placeholder {
    width: 80px;
    height: 80px;
  }

  .name {
    font-size: 1.5rem;
  }

  .email {
    justify-content: center;
  }

  .tabs {
    flex-direction: column;
  }

  .tab-btn {
    padding: 12px 16px;
    font-size: 14px;
  }
}

@media (max-width: 480px) {
  .avatar, .avatar-placeholder {
    width: 64px;
    height: 64px;
  }

  .name {
    font-size: 1.25rem;
  }

  .profile-header {
    padding: 20px 16px;
  }

  .items-grid {
    gap: 16px;
  }

  .item-card {
    padding: 16px;
  }
}

/* Acciones de la tarjeta */
.card-actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.btn-delete {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  background: transparent;
  border: 1px solid #ef4444;
  border-radius: 8px;
  color: #ef4444;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-delete:hover {
  background: #fef2f2;
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.2);
}

.btn-delete svg {
  flex-shrink: 0;
}

/* Modal de confirmación */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.modal-content {
  background: white;
  border-radius: 16px;
  max-width: 450px;
  width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    transform: translateY(30px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 24px 16px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-header h3 {
  margin: 0;
  font-size: 1.25rem;
  color: #1f2937;
}

.btn-close-modal {
  background: transparent;
  border: none;
  cursor: pointer;
  color: #9ca3af;
  padding: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  border-radius: 6px;
}

.btn-close-modal:hover {
  background: #f3f4f6;
  color: #4b5563;
}

.modal-body {
  padding: 24px;
}

.modal-body p {
  margin: 0 0 16px 0;
  color: #6b7280;
  line-height: 1.6;
  font-size: 15px;
}

.review-preview {
  background: #f9fafb;
  padding: 16px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.review-preview strong {
  display: block;
  color: #1f2937;
  margin-bottom: 8px;
  font-size: 15px;
}

.preview-rating {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #c67c00;
  font-size: 14px;
  font-weight: 600;
}

.preview-rating svg {
  color: #ffd54f;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px 24px;
}

.btn-cancel {
  padding: 10px 24px;
  background: white;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: #374151;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-cancel:hover {
  background: #f9fafb;
  border-color: #d1d5db;
}

.btn-confirm-delete {
  padding: 10px 24px;
  background: #ef4444;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  color: white;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-confirm-delete:hover {
  background: #dc2626;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.4);
}
</style>
