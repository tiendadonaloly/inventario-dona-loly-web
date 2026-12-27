(() => {
  const state = document.getElementById('networkState');
  const install = document.getElementById('installApp');
  let promptEvent = null;
  const updateNetwork = () => { if (state) state.textContent = navigator.onLine ? '● Conexión disponible · datos locales' : '● Sin conexión · modo local'; };
  updateNetwork();
  window.addEventListener('online', updateNetwork);
  window.addEventListener('offline', updateNetwork);
  window.addEventListener('beforeinstallprompt', (event) => {
    event.preventDefault(); promptEvent = event;
    if (install) install.classList.remove('hidden');
  });
  if (install) install.addEventListener('click', async () => {
    if (!promptEvent) { alert('Si no aparece la instalación automática, abre el menú del navegador y selecciona “Instalar aplicación” o “Añadir a pantalla de inicio”.'); return; }
    promptEvent.prompt(); await promptEvent.userChoice; promptEvent = null; install.classList.add('hidden');
  });
  window.addEventListener('appinstalled', () => { if (install) install.classList.add('hidden'); });
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    window.addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {
      if (state) state.textContent = navigator.onLine ? 'Conexión disponible · instalación offline pendiente' : 'Sin conexión · almacenamiento local';
    }));
  }
})();
