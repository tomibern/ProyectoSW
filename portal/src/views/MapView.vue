<template>
  <div class="map-container">
    <l-map ref="map" :zoom="zoom" :center="center" @update:zoom="zoom = $event" @update:center="center = $event">
      <l-tile-layer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      ></l-tile-layer>
      
      <l-marker
        v-for="sitio in sitios"
        :key="sitio.id"
        :lat-lng="[sitio.lat, sitio.lng]"
      >
        <l-popup>
          <h3>{{ sitio.name }}</h3>
          <p>{{ sitio.descripcionBreve }}</p>
        </l-popup>
      </l-marker>
    </l-map>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { LMap, LTileLayer, LMarker, LPopup } from '@vue-leaflet/vue-leaflet'
import 'leaflet/dist/leaflet.css'

// Importar Leaflet y configurar los iconos
import L from 'leaflet'
import icon from 'leaflet/dist/images/marker-icon.png'
import iconShadow from 'leaflet/dist/images/marker-shadow.png'

// Configurar los iconos por defecto
let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41]
})

L.Marker.prototype.options.icon = DefaultIcon

const zoom = ref(13)
const center = ref([-34.9215, -57.9545]) // La Plata, Argentina
const sitios = ref([])

onMounted(async () => {
  // TODO: Cargar sitios desde la API
  // const { data } = await getSitios()
  // sitios.value = data
})
</script>

<style scoped>
.map-container {
  height: calc(100vh - 60px);
  width: 100%;
}

:deep(.leaflet-container) {
  height: 100%;
  width: 100%;
}
</style>