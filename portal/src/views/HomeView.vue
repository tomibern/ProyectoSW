<template>
  <div class="home-container">
    <!-- USER HEADER -->
    <header class="user-header">
      <div class="user-info">
        <span class="welcome">Bienvenido, <strong>{{ 'Usuario' }}</strong></span>
        <span class="user-email">{{ userEmail }}</span>
      </div>
      <button @click="handleLogout" class="btn-logout">Cerrar sesión</button>
    </header>

    <!-- HERO -->
    <section class="hero">
      <h1 class="hero-title">Descubrí los mejores lugares</h1>
      <input
        type="text"
        placeholder="Buscar sitios..."
        class="search-input"
      />
    </section>

    <!-- SECCIONES -->
    <section v-for="section in sections" :key="section.title" class="section">
      <div class="section-header">
        <h2>{{ section.title }}</h2>
        <button class="btn-ver-todos">Ver todos</button>
      </div>

      <!-- CARDS EN FILA -->
      <div class="card-row">
        <div v-for="card in section.items" :key="card.id" class="card">
          <img :src="card.image" alt="" class="card-image" />
          <div class="card-content">
            <h3>{{ card.name }}</h3>
            <p>{{ card.location }}</p>
            <p v-if="card.rating">⭐ {{ card.rating }}</p>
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
import { ref, onMounted } from 'vue'
import { useAuth } from '@/composables/useAuth'
import "@/assets/home.css";

export default {
  name: "HomeView",
  setup() {
    const { logout, userEmail, getCurrentUser } = useAuth()
    
    onMounted(async () => {
      try {
        // Obtener información del usuario si no está cargada
        if (!userEmail.value) {
          await getCurrentUser()
        }
      } catch (error) {
        console.error('Error loading user:', error)
      }
    })

    const handleLogout = () => {
      logout()
    }

    return {
      userEmail,
      handleLogout,
    }
  },
  data() {
    return {
      sections: [
        {
          title: "Mejor puntuados",
          items: [
            {
              id: 1,
              name: "xxxxxxx",
              location: "xxxxxx",
              rating: 1,
              image: "https://picsum.photos/300/200?1",
            },
            {
              id: 2,
              name: "aaaaa",
              location: "aaaa",
              rating: 1,
              image: "https://picsum.photos/300/200?2",
            },

          ],
        },
        {
          title: "Recientemente agregados",
          items: [
            {
              id: 4,
              name: "aaaaaaa",
              location: "aaaaaaaaa",
              rating: 11111,
              image: "https://picsum.photos/300/200?4",
            },
          ],
        },
        {
          title: "Favoritos",
          items: [],
        },
      ],
    };
  },
};
</script>

<style scoped>
.user-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: white;
  border-bottom: 1px solid #e0e0e0;
  margin-bottom: 24px;
}

.user-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.welcome {
  font-size: 16px;
  color: #333;
}

.user-email {
  font-size: 13px;
  color: #666;
}

.btn-logout {
  padding: 8px 20px;
  background: #ef4444;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-logout:hover {
  background: #dc2626;
  transform: translateY(-1px);
}
</style>