<template>
  <div class="home-container">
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
        <div v-for="card in section.items" :key="card.id" class="card">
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
import "@/assets/home.css";
import { getSitios, getMasRecientes} from "@/api/sitios/sitios";

export default {
  name: "HomeView",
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

    const sitiosMasRecientes = await getMasRecientes();
    this.sections[1].items = sitiosMasRecientes.map(s => ({
      id: s.id,
      name: s.name,
      ciudad: s.ciudad,
      provincia: s.provincia,
      image: s.image || "https://picsum.photos/300/200"
    }));
  }
};
</script>
