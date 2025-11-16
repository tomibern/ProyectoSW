<template>
  <div class="profile-root">
    <header class="profile-header">
  <img :src="avatarSrc" :alt="profileName" class="avatar" @error="onAvatarError" />
      <div class="profile-info">
        <h1 class="name">{{ profileName }}</h1>
        <p v-if="profileEmail" class="email">{{ profileEmail }}</p>
      </div>
    </header>

    <nav class="tabs">
      <button :class="{active: activeTab==='reviews'}" @click="switchTab('reviews')">Mis reseñas</button>
      <button :class="{active: activeTab==='favorites'}" @click="switchTab('favorites')">Mis sitios favoritos</button>
    </nav>

    <section class="controls">
      <label>
        Ordenar:
        <select v-model="order" @change="reloadCurrent()">
          <option value="desc">Fecha: más nueva</option>
          <option value="asc">Fecha: más antigua</option>
        </select>
      </label>
    </section>

    <main class="list-area">
      <div v-if="activeTab === 'reviews'">
        <ul class="list">
          <li v-for="r in reviews.items" :key="r.id" class="list-item">
            <div class="item-head">
              <h3 class="site-name">{{ r.site.name }}</h3>
              <div class="rating">{{ r.rating }} / 5</div>
            </div>
            <div class="meta">{{ formatDate(r.created_at) }}</div>
            <p class="excerpt">{{ r.excerpt }}</p>
            <button @click="goToSite(r.site.id)" class="btn-detail">Ver sitio</button>
          </li>
        </ul>

  <p v-if="reviews.items.length === 0 && !loading" class="empty">Aún no escribiste reseñas.</p>

        <div class="pager" v-if="reviews.totalPages > 1">
          <button :disabled="reviews.page === 1 || loading" @click="changePage('reviews', reviews.page - 1)">Anterior</button>
          <span>Pagina {{ reviews.page }} / {{ reviews.totalPages }}</span>
          <button :disabled="reviews.page === reviews.totalPages || loading" @click="changePage('reviews', reviews.page + 1)">Siguiente</button>
        </div>
      </div>

      <div v-if="activeTab === 'favorites'">
        <ul class="list">
          <li v-for="s in favorites.items" :key="s.id" class="list-item">
            <div class="item-head">
              <h3 class="site-name">{{ s.name }}</h3>
              <div class="meta small">{{ s.ciudad }}, {{ s.provincia }}</div>
            </div>
            <p class="excerpt">{{ s.description }}</p>
            <button @click="goToSite(s.id)" class="btn-detail">Ver detalle</button>
          </li>
        </ul>

  <p v-if="favorites.items.length === 0 && !loading" class="empty">Aún no marcaste ningún sitio como favorito.</p>

        <div class="pager" v-if="favorites.totalPages > 1">
          <button :disabled="favorites.page === 1 || loading" @click="changePage('favorites', favorites.page - 1)">Anterior</button>
          <span>Pagina {{ favorites.page }} / {{ favorites.totalPages }}</span>
          <button :disabled="favorites.page === favorites.totalPages || loading" @click="changePage('favorites', favorites.page + 1)">Siguiente</button>
        </div>
      </div>
    </main>

    <div v-if="loading" class="loading">Cargando...</div>
  </div>
</template>

<script>
import { getPerfil, getReviews, getFavorites } from '@/api/perfil';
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
  favorites: { items: [], page: 1, totalPages: 1, total: 0 }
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
        // backend returns { id, name, lastname, email, avatar }
        this.profile = data || {};
        // validate avatar is a http(s) URL before using it; otherwise use placeholder
        const avatarVal = this.profile && this.profile.avatar;
        if (typeof avatarVal === 'string' && /^https?:\/\//.test(avatarVal)) {
          this.avatarSrc = avatarVal;
        } else {
          this.avatarSrc = placeholderAvatar;
        }
      } catch (err) {
        // Log error; route is expected to be protected so unauthenticated responses shouldn't reach the UI
        console.error('Error loading profile:', err);
        this.profile = {};
      } finally {
        this.loading = false;
      }
    },
    onAvatarError() {
      this.avatarSrc = placeholderAvatar;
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
      } finally {
        this.loading = false;
      }
    },
    async loadFavorites(page = 1) {
      try {
        this.loading = true;
        const params = { page, limit: 25, orden: 'fecha_creacion', direccion: this.order };
        const res = await getFavorites(params);
        const items = (res && res.data) ? res.data : [];
        const total = (res && typeof res.total !== 'undefined') ? res.total : (items.length || 0);
        const totalPages = (res && typeof res.total_paginas !== 'undefined') ? res.total_paginas : Math.max(1, Math.ceil(total / 25));
        this.favorites = {
          items: items || [],
          page: page,
          totalPages: totalPages,
          total: total
        };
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
      this.$router.push({ name: 'sitios', params: { id: siteId } });
    }
  }
};
</script>

<style scoped>
.profile-root {
  padding: 18px;
  width: 100%;
  box-sizing: border-box;
  background: #f9fafb;
  min-height: calc(100vh - 160px);
}
.profile-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 12px;
}
.avatar {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  object-fit: cover;
}
.profile-info .name { font-size: 1.1rem; margin: 0; }
.profile-info .email { margin: 2px 0 0; color: #666; font-size: 0.9rem }

.tabs { display: flex; gap: 8px; margin: 12px 0; }
.tabs button { flex: 1; padding: 8px; border: 1px solid #ddd; background: #fff; }
.tabs button.active { background: #0b5fff; color: #fff; border-color: #0b5fff }

.controls { margin-bottom: 12px; }

.list { list-style: none; padding: 0; margin: 0; display: grid; gap: 12px; }
.list-item { padding: 12px; border: 1px solid #eee; border-radius: 8px; background: #fff }
.item-head { display: flex; justify-content: space-between; align-items: center; }
.site-name { margin: 0; font-size: 1rem }
.rating { background: #ffd54f; padding: 4px 8px; border-radius: 6px; font-weight: 600 }
.meta { color: #777; font-size: 0.85rem; margin-top:6px }
.excerpt { margin-top: 8px; color: #333 }
.empty { text-align: center; color: #777; padding: 18px }

.btn-detail {
  margin-top: 10px;
  padding: 6px 14px;
  background: #0b5fff;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: background 0.2s;
}
.btn-detail:hover {
  background: #0947cc;
}

.pager { display:flex; gap:8px; justify-content:center; margin-top:12px }
.pager button { padding: 6px 10px }
.loading { text-align:center; margin: 12px 0 }

@media (min-width: 700px) {
  .profile-root { padding: 24px }
  .tabs button { padding: 10px 16px }
}
</style>
