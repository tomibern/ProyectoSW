import { ref, watch } from 'vue';

// Estado global reactivo para los tokens
const accessToken = ref(localStorage.getItem('access_token'));
const refreshToken = ref(localStorage.getItem('refresh_token'));

// Sincronizar cambios con localStorage
watch(accessToken, (newToken) => {
  if (newToken) {
    localStorage.setItem('access_token', newToken);
  } else {
    localStorage.removeItem('access_token');
  }
});

watch(refreshToken, (newToken) => {
  if (newToken) {
    localStorage.setItem('refresh_token', newToken);
  } else {
    localStorage.removeItem('refresh_token');
  }
});

export function useToken() {
  const setTokens = (access, refresh) => {
    accessToken.value = access;
    refreshToken.value = refresh;
  };

  const clearTokens = () => {
    accessToken.value = null;
    refreshToken.value = null;
  };

  const getAccessToken = () => accessToken.value;
  const getRefreshToken = () => refreshToken.value;

  return {
    accessToken,
    refreshToken,
    setTokens,
    clearTokens,
    getAccessToken,
    getRefreshToken
  };
}
