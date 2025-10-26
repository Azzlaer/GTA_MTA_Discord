# Discord Log Monitor for MTA Server

Este proyecto monitorea los **logs de un servidor MTA (Multi Theft Auto)** y envía eventos en tiempo real a un canal de **Discord** mediante un **webhook** configurable.

El sistema permite detectar y reportar automáticamente:
- Inicio del servidor.
- Conexión de jugadores.
- Desconexión de jugadores.
- Mensajes del chat.

Además, incluye:
- **Reconexión automática del Webhook de Discord** en caso de error.
- **Registro de eventos y errores** en un archivo configurable.
- **Ejecución flexible** como terminal o servicio, configurable desde `config.ini`.
- Compatible con **compilación a `.exe`** mediante `pyinstaller`.

---

## ⚙️ Configuración

Ejemplo de archivo `config.ini`:

```ini
[SETTINGS]
mode = terminal
log_file = Z:\Servidores\mta\mods\deathmatch\logs\server.log
event_log = Z:\Servidores\mta\mods\deathmatch\logs\monitor_eventos.log
discord_webhook = https://discord.com/api/webhooks/XXXXXX
server_start = Servidor iniciado y listo!
server_join = El jugador {PLAYER} ({IP}) ha ingresado.
server_leave = El jugador {PLAYER} ha salido.
server_chat = {PLAYER}: {MESSAGE}
```

---

## 🚀 Ejecución

### En modo terminal
```bash
python monitor_discord.py
```

### En modo servicio
Configura en `config.ini`:
```
mode = service
```
y compílalo a `.exe` con:
```bash
pyinstaller --onefile --noconsole monitor_discord.py
```

---

## 📦 Instalación de dependencias

```bash
pip install -r requirements.txt
```

Ejemplo de `requirements.txt`:
```
requests
pyinstaller
pywin32
```

---

## 🧑‍💻 Autores

**Creado por:** [ChatGPT de OpenAI](https://openai.com/chatgpt)  
**En colaboración con:** **Azzlaer** de [LatinBattle.com](https://latinbattle.com)

---

## 📝 Licencia

Este proyecto es de uso libre para servidores MTA con fines no comerciales.  
Distribuir con crédito a **Azzlaer (LatinBattle.com)** y **ChatGPT (OpenAI)**.

---

© 2025 - Azzlaer & ChatGPT | LatinBattle.com
