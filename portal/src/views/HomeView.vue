<template>
  <div class="home-container">
    <!-- USER HEADER - Solo mostrar si hay token -->
    <header class="user-header" v-if="isAuthenticated">
      <div class="user-info">
        <span class="welcome">Bienvenido, <strong>{{ userEmail }}</strong></span>
      </div>
      <button @click="handleLogout" class="btn-logout">Cerrar sesión</button>
    </header>

    <!-- HERO -->
    <section class="hero">
      <h1 class="hero-title">Descubrí los mejores lugares</h1>
      <input type="text" placeholder="Buscar sitios..." class="search-input" />
    </section>

    <section v-for="section in sections" :key="section.title" class="section">
      <div class="section-header">
        <h2>{{ section.title }}</h2>
        <button class="btn-ver-todos">Ver todos</button>
      </div>

      <div class="card-row">
        <div v-for="card in section.items" :key="card.id" class="card" @click="openSite(card.id)">
          <img :src="card.image" alt="" class="card-image" />
          <div class="card-content">
            <h3>{{ card.name }}</h3>
            <p>{{ card.ciudad }}, {{ card.provincia }}</p>
          </div>
        </div>
      </div>

      <p v-if="section.items.length === 0" class="empty-message">
        No hay contenido para mostrar.
      </p>
    </section>
  </div>
</template>

<script>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import "@/assets/home.css";
import { getSitios } from "@/api/sitios/sitios";

export default {
  name: "HomeView",
  setup() {
    const router = useRouter()
    const { logout, userEmail, getCurrentUser, isAuthenticated } = useAuth()
    
    onMounted(async () => {
      try {
        // Obtener información del usuario si hay token y no está cargada
        const token = localStorage.getItem('access_token')
        if (token && !userEmail.value) {
          await getCurrentUser()
        }
      } catch (error) {
        console.error('Error loading user:', error)
      }
    })

    const handleLogout = () => {
      logout()
    }

    const openSite = (id) => {
      router.push({ name: 'site-detail', params: { id } })
    }

    const goToLogin = () => {
      router.push('/login')
    }

    return {
      userEmail,
      handleLogout,
      goToLogin,
      isAuthenticated,
  openSite,
    }
  },
  data() {
    return {
      sections: [
        { title: "Mejor puntuados", items: [] },
        { title: "Recientemente agregados", items: [] },
        { title: "Favoritos", items: [] }
      ]
    };
  },

  async mounted() {
    const sitios = await getSitios();
    this.sections[0].items = sitios.map(s => ({
      id: s.id,
      name: s.name,
      ciudad: s.ciudad,
      provincia: s.provincia,
      image: s.image || "https://picsum.photos/300/200"
    }));

    // Usar los mismos sitios para la sección de recientes (temporalmente)
    this.sections[1].items = sitios.slice(0, 3).map(s => ({
      id: s.id,
      name: s.name,
      ciudad: s.ciudad,
      provincia: s.provincia,
      image: s.image || "https://picsum.photos/300/200"
    }));
  }
};
</script>

<style scoped>
/* MOBILE FIRST - User Header */
.user-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: white;
  border-bottom: 1px solid #e0e0e0;
  margin-bottom: 16px;
  gap: 12px;
  flex-wrap: wrap;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
  flex: 1;
}

.welcome {
  font-size: 14px;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-email {
  font-size: 12px;
  color: #666;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.btn-logout {
  padding: 8px 16px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
  flex-shrink: 0;
}

.btn-logout:hover {
  background: #dc2626;
  transform: translateY(-1px);
}

/* TABLET - 768px */
@media (min-width: 768px) {
  .user-header {
    padding: 16px 24px;
    margin-bottom: 20px;
    flex-wrap: nowrap;
  }

  .welcome {
    font-size: 16px;
  }

  .user-email {
    font-size: 13px;
  }

  .btn-logout {
    padding: 8px 20px;
    font-size: 14px;
  }
}

/* DESKTOP - 1024px and up */
@media (min-width: 1024px) {
  .user-header {
    padding: 16px 32px;
    margin-bottom: 24px;
  }

  .welcome {
    font-size: 17px;
  }

  .user-email {
    font-size: 14px;
  }
}
</style>