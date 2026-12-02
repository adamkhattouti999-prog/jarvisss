# JARVIS AI Studio

Aplicación web progresiva (PWA) para iPhone, con interfaz de chat y un pequeño estudio para generar y previsualizar aplicaciones HTML.

## Publicación

1. El repositorio debe ser público para utilizar GitHub Pages gratis.
2. En **Settings → Pages**, selecciona **Deploy from a branch**, **main** y **/(root)**, y guarda.
3. Visita https://adamkhattouti999-prog.github.io/jarvisss/ usando Safari, pulsa Compartir y **Añadir a pantalla de inicio**.

## IA

GitHub Pages solo sirve la interfaz estática. La app **no incluye un modelo** ni conecta automáticamente Ollama/OpenJarvis/Runner. Para conversar o generar HTML con IA, debes configurar un endpoint HTTPS propio y seguro compatible con `POST /v1/chat/completions`, autenticación y CORS restringido a tu dominio. Nunca publiques secretos en el repositorio ni expongas directamente Ollama a Internet.

## Limitaciones

El dictado depende del navegador (en iPhone utiliza el micrófono del teclado). iOS no permite escucha permanente con la app cerrada. El historial y el código se almacenan localmente en el navegador y pueden perderse al borrar los datos del sitio. La app no crea IPA ni publica aplicaciones nativas por sí sola.
