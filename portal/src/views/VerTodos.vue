<template>
  <div class="show-all-container">

    <h1>{{ title }}</h1>

    <div class="card-row">
      <div v-for="card in items" :key="card.id" class="card" @click="openSite(card.id)">
        <img :src="card.image" class="card-image" />
        <div class="card-content">
          <h3>{{ card.name }}</h3>
          <p>{{ card.ciudad }}, {{ card.provincia }}</p>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";

export default {
  name: "ShowAllView",

  setup() {
    const route = useRoute();
    const router = useRouter();

    const title = route.query.title || "Listado";
    const items = ref([]);

    onMounted(() => {
      // Leer la lista guardada en sessionStorage
      const data = sessionStorage.getItem("lista_actual");

      if (!data) {
        // Si no hay datos, vuelvo al Home
        router.push("/");
      } else {
        items.value = JSON.parse(data);
      }
    });

    const volver = () => router.push("/");
    
    const openSite = (id) => {
      router.push({ name: 'sitios', params: { id } })
    }

    return { title, items, volver, openSite };
  }
};
</script>

<style>
.show-all-container {
  padding: 20px;
}

.btn-back {
  padding: 10px 16px;
  background: #444;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  margin-bottom: 20px;
}

.card-row {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
}

.card {
  width: 220px;
  border-radius: 12px;
  overflow: hidden;
  background: #fff;
  box-shadow: 0 3px 8px rgba(0,0,0,0.2);
  cursor: pointer;
  transition: all 0.3s ease;
}

.card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 16px rgba(0,0,0,0.25);
}

.card-image {
  width: 100%;
  height: 140px;
  object-fit: cover;
}
</style>
