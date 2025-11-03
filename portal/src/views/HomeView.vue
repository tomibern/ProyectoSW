<template>
  <div class="home-container">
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
import "@/assets/home.css";

export default {
  name: "HomeView",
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
