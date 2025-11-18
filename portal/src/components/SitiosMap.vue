<template>
  <div class="map-wrapper">
    <!-- Control de radio de búsqueda -->
    <div class="map-controls">
      <div class="radius-control">
        <label>Radio de búsqueda: {{ searchRadius }} km</label>
        <input 
          type="range" 
          v-model="searchRadius" 
          min="1" 
          max="50" 
          step="1"
          @change="updateSearchCircle"
        />
      </div>
      <p class="map-hint">Haz clic en el mapa para buscar sitios cercanos</p>
    </div>

    <!-- Mapa -->
    <div ref="mapContainer" class="map-container"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, defineProps, defineEmits } from 'vue'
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
  sitios: {
    type: Array,
    default: () => []
  },
  searchCenter: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['search-nearby', 'site-click'])

const mapContainer = ref(null)
let map = null
let markers = []
let searchMarker = null
let searchCircle = null
const searchRadius = ref(5)

onMounted(() => {
  initMap()
})

const initMap = () => {
  // Inicializar mapa centrado en La Plata
  map = L.map(mapContainer.value).setView([-34.9215, -57.9545], 13)

  // Agregar capa de tiles
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    maxZoom: 19
  }).addTo(map)

  // Escuchar clicks en el mapa
  map.on('click', onMapClick)
}

const onMapClick = (e) => {
  const { lat, lng } = e.latlng

  // Colocar marcador de búsqueda
  if (searchMarker) {
    map.removeLayer(searchMarker)
  }
  if (searchCircle) {
    map.removeLayer(searchCircle)
  }

  // Marcador rojo para el punto de búsqueda
  const redIcon = L.icon({
    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-red.png',
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34]
  })

  searchMarker = L.marker([lat, lng], { icon: redIcon })
    .addTo(map)
    .bindPopup(`Buscando en radio de ${searchRadius.value} km`)
    .openPopup()

  // Dibujar círculo de búsqueda
  searchCircle = L.circle([lat, lng], {
    radius: searchRadius.value * 1000, // metros
    color: '#ef4444',
    fillColor: '#ef4444',
    fillOpacity: 0.1,
    weight: 2
  }).addTo(map)

  // Ajustar vista al círculo
  map.fitBounds(searchCircle.getBounds(), { padding: [50, 50] })

  // Emitir evento de búsqueda
  emit('search-nearby', {
    lat,
    lng,
    radius: searchRadius.value
  })
}

const updateSearchCircle = () => {
  if (searchCircle && searchMarker) {
    const latlng = searchMarker.getLatLng()
    searchCircle.setRadius(searchRadius.value * 1000)
    searchMarker.setPopupContent(`Buscando en radio de ${searchRadius.value} km`)
    
    // Volver a buscar con el nuevo radio
    emit('search-nearby', {
      lat: latlng.lat,
      lng: latlng.lng,
      radius: searchRadius.value
    })
  }
}

// Actualizar marcadores cuando cambian los sitios
watch(() => props.sitios, (newSitios) => {
  updateMarkers(newSitios)
}, { deep: true })

const updateMarkers = (sitios) => {
  // Limpiar marcadores anteriores
  markers.forEach(marker => map.removeLayer(marker))
  markers = []

  // Agregar nuevos marcadores
  sitios.forEach(sitio => {
    if (sitio.lat && sitio.lon) {
      const marker = L.marker([sitio.lat, sitio.lon])
        .addTo(map)
        .bindPopup(`
          <div class="marker-popup">
            <h4>${sitio.name}</h4>
            <p>${sitio.ciudad}, ${sitio.provincia}</p>
            <button onclick="window.goToSitioFromMap(${sitio.id})" class="btn-ver-detalle">
              Ver detalle
            </button>
          </div>
        `)
      
      markers.push(marker)
    }
  })

  // Si hay sitios, ajustar vista
  if (markers.length > 0 && !searchCircle) {
    const group = L.featureGroup(markers)
    map.fitBounds(group.getBounds(), { padding: [50, 50], maxZoom: 15 })
  }
}

// Función global para los popups (workaround para onclick en HTML string)
if (typeof window !== 'undefined') {
  window.goToSitioFromMap = (id) => {
    emit('site-click', id)
  }
}

// Centrar en el punto de búsqueda si existe
watch(() => props.searchCenter, (center) => {
  if (center && center.lat && center.lng) {
    map.setView([center.lat, center.lng], 13)
  }
})
</script>

<style scoped>
.map-wrapper {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.map-controls {
  background: white;
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.radius-control {
  margin-bottom: 8px;
}

.radius-control label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.radius-control input[type="range"] {
  width: 100%;
}

.map-hint {
  margin: 0;
  font-size: 13px;
  color: #666;
  font-style: italic;
}

.map-container {
  flex: 1;
  min-height: 400px;
}

:deep(.marker-popup) {
  text-align: center;
}

:deep(.marker-popup h4) {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

:deep(.marker-popup p) {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #666;
}

:deep(.btn-ver-detalle) {
  padding: 6px 12px;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

:deep(.btn-ver-detalle:hover) {
  background: #1565c0;
}
</style>
