<template>
  <div class="home-container">


    <section v-for="section in sections" :key="section.title" class="section">
      <div class="section-header">
        <h2>{{ section.title }}</h2>
        <button class="btn-ver-todos" @click="verTodos(section.title, section.fullList)">
          Ver todos
        </button>

      </div>

      <div class="card-row">
        <div v-for="card in section.items" :key="card.id" class="card" @click="openSite(card.id)">
          <img :src="card.image" alt="" class="card-image" />
          <div class="card-content">
            <h3>{{ card.name }}</h3>
            <p>{{ card.ciudad }}, {{ card.provincia }}</p>
            <div v-if="card.promedio" class="rating-info">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="#fbbf24">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
              </svg>
              <span class="rating-value">{{ card.promedio.toFixed(1) }}</span>
              <span class="rating-count">({{ card.cantidadResenas }})</span>
            </div>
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
import { getTopRated, getMasRecientes, getFavoritos } from "@/api/sitios/sitios";

export default {
  name: "HomeView",
  setup() {
    const router = useRouter()
    const { logout, userEmail, getCurrentUser, isAuthenticated } = useAuth()
  

    const handleLogout = () => {
      logout()
    }

    const openSite = (id) => {
      router.push({ name: 'sitios', params: { id } })
    }

    const goToLogin = () => {
      router.push('/login')
    }

    const verTodos = (title, items) => {
      sessionStorage.setItem("lista_actual", JSON.stringify(items));
      router.push({
        name: "show-all",
        query: { title }
      });
    };


    return {
      userEmail,
      handleLogout,
      goToLogin,
      isAuthenticated,
      openSite,
      verTodos,
    }
  },
  data() {
    return {
      sections: [
        { title: "Mejor puntuados", items: [], fullList: [] },
        { title: "Recientemente agregados", items: [], fullList: [] },
        { title: "Favoritos", items: [], fullList: [] }
      ]
    };
  },

  async mounted() {
    const mapSitio = (s) => ({
      id: s.id,
      name: s.name,
      ciudad: s.ciudad,
      provincia: s.provincia,
      image: s.image,
      promedio: s.promedio_calificacion,
      cantidadResenas: s.cantidad_resenas
    });

    //Solicito los sitios mejor puntuados
    const mejores = await getTopRated(10);
    const mejoresMapeados = mejores.map(mapSitio);
    this.sections[0].fullList = mejoresMapeados.slice(0, 10);
    this.sections[0].items = mejoresMapeados.slice(0, 5);

    //Solicito los sitios recientemente agregados
    const recientes = await getMasRecientes();
    const recientesMapeados = recientes.map(mapSitio);
    this.sections[1].fullList = recientesMapeados.slice(0, 10);
    this.sections[1].items = recientesMapeados.slice(0, 5);

    //Solicito los sitios favoritos
    const favoritos = await getFavoritos();
    const favoritosMapeados = favoritos.map(mapSitio);
    this.sections[2].fullList = favoritosMapeados.slice(0, 10);
    this.sections[2].items = favoritosMapeados.slice(0, 5);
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

/* Rating Info */
.rating-info {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 8px;
  font-size: 14px;
}

.rating-value {
  font-weight: 600;
  color: #333;
}

.rating-count {
  color: #666;
  font-size: 13px;
}
</style>