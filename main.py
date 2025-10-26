import time
import requests
import os
import sys
import configparser
import logging
import threading

CONFIG_FILE_PATH = "config.ini"

# =========================
# --- CARGAR CONFIGURACIÓN
# =========================
if not os.path.exists(CONFIG_FILE_PATH):
    print("❌ Error: No se encontró el archivo config.ini.")
    sys.exit(1)

config = configparser.ConfigParser()
config.read(CONFIG_FILE_PATH, encoding="utf-8")

MODE = config.get("SETTINGS", "mode", fallback="terminal").lower()
LOG_FILE_PATH = config.get("SETTINGS", "log_file", fallback="")
EVENT_LOG_PATH = config.get("SETTINGS", "event_log", fallback="monitor_eventos.log")
DISCORD_WEBHOOK = config.get("SETTINGS", "discord_webhook", fallback=None)

SERVER_START_MSG = config.get("SETTINGS", "server_start", fallback="Servidor iniciado!")
SERVER_JOIN_MSG = config.get("SETTINGS", "server_join", fallback="El jugador {PLAYER} ({IP}) ha ingresado.")
SERVER_LEAVE_MSG = config.get("SETTINGS", "server_leave", fallback="El jugador {PLAYER} ha salido.")
SERVER_CHAT_MSG = config.get("SETTINGS", "server_chat", fallback="{PLAYER}: {MESSAGE}")

if not LOG_FILE_PATH or not os.path.exists(LOG_FILE_PATH):
    print(f"❌ Error: No se encontró el archivo de log especificado: {LOG_FILE_PATH}")
    sys.exit(1)

# ====================
# --- CONFIGURAR LOG
# ====================
logging.basicConfig(
    filename=EVENT_LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    encoding="utf-8"
)
console = logging.StreamHandler()
console.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
console.setFormatter(formatter)
logging.getLogger().addHandler(console)

logging.info("🔧 Iniciando monitor con configuración desde config.ini")

# =========================
# --- FUNCIONES DEL MONITOR
# =========================

def check_discord_webhook():
    """Verifica que el webhook de Discord esté operativo."""
    try:
        response = requests.get(DISCORD_WEBHOOK, timeout=10)
        if response.status_code == 200:
            logging.info("[WEBHOOK] Webhook de Discord operativo.")
            return True
        else:
            logging.error(f"[WEBHOOK] Error al conectar con Discord: Código {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        logging.error(f"[WEBHOOK] No se pudo conectar al Webhook: {e}")
        return False


def send_to_discord(message, retries=3, delay=5):
    """Envía un mensaje al Webhook con reintentos automáticos."""
    if not DISCORD_WEBHOOK:
        logging.warning("[DISCORD] Webhook no configurado.")
        return

    payload = {"content": message}

    for attempt in range(1, retries + 1):
        try:
            response = requests.post(DISCORD_WEBHOOK, json=payload, timeout=10)
            if response.status_code == 204:
                logging.info(f"[DISCORD] Mensaje enviado correctamente: {message}")
                return
            else:
                logging.warning(f"[DISCORD] Error {response.status_code} al enviar mensaje. Reintentando...")
        except requests.exceptions.RequestException as e:
            logging.error(f"[DISCORD] Error al enviar mensaje (intento {attempt}/{retries}): {e}")

        time.sleep(delay)

    logging.critical("[DISCORD] No se pudo enviar el mensaje tras varios intentos.")
    reconnect_discord_webhook()


def reconnect_discord_webhook(max_retries=5, interval=10):
    """Intenta reconectarse con el Webhook de Discord."""
    for i in range(max_retries):
        if check_discord_webhook():
            logging.info("[WEBHOOK] Reconexión exitosa.")
            return True
        logging.warning(f"[WEBHOOK] Reintentando conexión... ({i + 1}/{max_retries})")
        time.sleep(interval)
    logging.critical("[WEBHOOK] No se pudo reconectar con Discord.")
    return False


def monitor_log():
    """Monitorea el archivo de log del servidor."""
    logging.info("[MONITOR] Iniciando monitoreo del archivo de log...")
    with open(LOG_FILE_PATH, "r", encoding="utf-8") as file:
        file.seek(0, os.SEEK_END)
        while True:
            line = file.readline()
            if not line:
                time.sleep(1)
                continue

            line = line.strip()
            if not line:
                continue

            logging.info(f"[LOG] Nueva línea: {line}")

            try:
                if "Server started and is ready to accept connections!" in line:
                    send_to_discord(SERVER_START_MSG)

                elif "JOIN:" in line:
                    parts = line.split("JOIN: ")
                    if len(parts) > 1:
                        player_info = parts[1].split(" ")
                        player_name = player_info[0]
                        player_ip = player_info[-1].replace("(IP: ", "").replace(")", "")
                        send_to_discord(SERVER_JOIN_MSG.replace("{PLAYER}", player_name).replace("{IP}", player_ip))

                elif "QUIT:" in line:
                    parts = line.split("QUIT: ")
                    if len(parts) > 1:
                        player_name = parts[1].split(" ")[0]
                        send_to_discord(SERVER_LEAVE_MSG.replace("{PLAYER}", player_name))

                elif "CHAT:" in line:
                    parts = line.split("CHAT: ")
                    if len(parts) > 1:
                        chat_parts = parts[1].split(": ", 1)
                        if len(chat_parts) > 1:
                            player_name, message = chat_parts
                            send_to_discord(SERVER_CHAT_MSG.replace("{PLAYER}", player_name).replace("{MESSAGE}", message))
            except Exception as e:
                logging.error(f"[MONITOR] Error procesando línea: {e}")


def run_service():
    """Ejecuta el servicio en modo daemon (sin bloqueo)."""
    thread = threading.Thread(target=monitor_log, daemon=True)
    thread.start()
    while True:
        time.sleep(60)


# =======================
# --- EJECUCIÓN PRINCIPAL
# =======================
if __name__ == "__main__":
    try:
        logging.info("[INICIO] Verificando conexión al Webhook...")
        if not check_discord_webhook():
            reconnect_discord_webhook()

        if MODE == "service":
            logging.info("[MODO] Ejecutando como servicio.")
            run_service()
        else:
            logging.info("[MODO] Ejecutando en terminal.")
            monitor_log()

    except Exception as e:
        logging.critical(f"[ERROR FATAL] {e}", exc_info=True)
        time.sleep(3)
        sys.exit(1)
