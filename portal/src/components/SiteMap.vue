<template>
  <div class="site-map-wrapper">
    <div ref="mapContainer" class="map-container"></div>
    <p v-if="!lat || !lng" class="map-error">No hay coordenadas disponibles para este sitio</p>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, defineProps } from 'vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

// Fix para iconos de Leaflet
import icon from 'leaflet/dist/images/marker-icon.png'
import iconShadow from 'leaflet/dist/images/marker-shadow.png'

let DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34]
})

L.Marker.prototype.options.icon = DefaultIcon

const props = defineProps({
  lat: {
    type: Number,
    default: null
  },
  lng: {
    type: Number,
    default: null
  },
  siteName: {
    type: String,
    default: 'Sitio Histórico'
  }
})

const mapContainer = ref(null)
let map = null
let marker = null

onMounted(() => {
  if (props.lat && props.lng) {
    initMap()
  }
})

watch(() => [props.lat, props.lng], ([newLat, newLng]) => {
  if (newLat && newLng) {
    if (!map) {
      initMap()
    } else {
      updateMarker()
    }
  }
})

const initMap = () => {
  // Inicializar mapa centrado en las coordenadas del sitio
  map = L.map(mapContainer.value).setView([props.lat, props.lng], 15)

  // Agregar capa de tiles
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
  }).addTo(map)

  // Agregar marcador
  addMarker()
}

const addMarker = () => {
  if (marker) {
    map.removeLayer(marker)
  }

  marker = L.marker([props.lat, props.lng])
    .addTo(map)
    .bindPopup(`<strong>${props.siteName}</strong>`)
    .openPopup()
}

const updateMarker = () => {
  if (map) {
    map.setView([props.lat, props.lng], 15)
    addMarker()
  }
}
</script>

<style scoped>
.site-map-wrapper {
  width: 100%;
  height: 400px;
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.map-container {
  width: 100%;
  height: 100%;
}

.map-error {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(255, 255, 255, 0.9);
  padding: 20px;
  border-radius: 8px;
  text-align: center;
  color: #666;
  font-size: 14px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* Asegurar que el mapa tenga el tamaño correcto */
:deep(.leaflet-container) {
  height: 100%;
  width: 100%;
}
</style>
