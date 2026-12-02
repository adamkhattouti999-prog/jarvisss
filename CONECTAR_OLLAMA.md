# Conectar JARVIS AI Studio con Ollama (Windows + iPhone)

La app JARVIS está en https://adamkhattouti999-prog.github.io/jarvisss/

GitHub Pages solo publica la interfaz. Para responder con IA necesita que **Ollama se ejecute en un ordenador encendido**. La solución privada usa el servidor `ollama_bridge.py` y **Tailscale Serve** (HTTPS dentro de tu red privada). No hay claves ni modelos guardados en GitHub.

## En el ordenador Windows

1. Instala **Ollama** desde https://ollama.com/download y **Python** desde https://www.python.org/downloads/ .
2. Abre PowerShell y ejecuta `ollama pull qwen2.5-coder:1.5b`. Para PCs con poca RAM puedes usar `ollama pull qwen2.5:0.5b`.
3. Descarga el archivo `ollama_bridge.py` de este repositorio y ejecuta `python ollama_bridge.py` (o `py ollama_bridge.py`). Aparecerá una clave privada. No la publiques ni la subas a GitHub.
4. Instala Tailscale desde https://tailscale.com/download en **el PC y en el iPhone**, e inicia sesión en ambos con la misma cuenta.
5. Con el puente funcionando, ejecuta en otra terminal Windows: `tailscale serve --bg 8765` (verifica la sintaxis con `tailscale serve --help` porque Tailscale puede cambiar la interfaz). Tailscale mostrará una URL HTTPS privada del estilo `https://nombre-del-pc.tu-tailnet.ts.net`.
6. En el iPhone, activa Tailscale. Abre JARVIS → **Conexión**:
   - **URL**: `https://nombre-del-pc.tu-tailnet.ts.net/v1/chat/completions` (usa tu URL REAL de Tailscale).
   - **Modelo**: `qwen2.5-coder:1.5b` (debe coincidir con el modelo descargado).
   - **Clave**: la que muestra el script.
   - Activa **Leer respuestas en voz alta**.
   - Pulsa Guardar y Comprobar conexión.

### Diagnóstico

- Si sale 401, la clave es incorrecta.
- Si sale 503, Ollama no está abierto, falta el modelo o no responde.
- Si hay error de red, verifica que PC y iPhone están en el mismo Tailscale, que `tailscale serve` sigue activo, HTTPS y la URL exacta.
- Si el navegador bloquea CORS, verifica que la app se abrió exactamente desde `https://adamkhattouti999-prog.github.io/jarvisss/`.
- La URL de Tailscale **no se puede adivinar**: la muestra el programa en tu equipo.
- El ordenador tiene que permanecer encendido y conectado. La app instalada en iPhone no puede iniciar Ollama por sí misma.
- No utilices Tailscale Funnel ni abras el puerto 8765/11434 en el router. **Serve**, no Funnel, restringe el acceso a tu red privada.
- Si dejas de usar el sistema: `tailscale serve --bg off` (comprueba la ayuda instalada).

## Privacidad y límites

Las preguntas viajan entre tu iPhone y tu PC por la red privada de Tailscale. El modelo corre localmente en Ollama. La memoria del chat se guarda en el navegador; al borrarla desaparecerá. La clave se guarda solo durante la sesión del navegador. Evita usar servidores ajenos.

Reconocimiento de voz: iOS/Safari no permite escucha permanente con la app cerrada. Dicta con el micrófono del teclado; la síntesis de voz del navegador puede leer respuestas.

## Notas técnicas

`ollama_bridge.py` usa solo la biblioteca estándar de Python, ofrece `POST /v1/chat/completions` para la interfaz actual, valida tokens y CORS (el CORS no sustituye la clave privada), y redirige únicamente a `http://127.0.0.1:11434/api/chat`. Nunca pongas tokens en el código público.
