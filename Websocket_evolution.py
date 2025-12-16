import os
import json
import time
import requests
import websocket  # paquete: websocket-client


EVOLUTION_URL = os.getenv("EVOLUTION_URL")        # p.ej. https://n8n-evolution-api.tudominio.host
EVOLUTION_API_KEY = os.getenv("EVOLUTION_API_KEY")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")           # webhook de producción de n8n
EVENTS = os.getenv("EVENTS", "MESSAGES_UPSERT")  # eventos separados por coma


def build_ws_url():
    """
    Construye la URL de WebSocket de Evolution.
    Formato típico v2: <base>/ws?apikey=API_KEY&events=EVENTS
    """
    base = EVOLUTION_URL.rstrip("/")
    return f"{base}/ws?apikey={EVOLUTION_API_KEY}&events={EVENTS}"


def send_to_webhook(event: dict):
    try:
        res = requests.post(WEBHOOK_URL, json=event, timeout=10)
        res.raise_for_status()
        print(f"[INFO] Enviado a webhook ({res.status_code})")
    except Exception as e:
        print(f"[ERROR] Enviando al webhook: {e}")


def on_message(ws, message):
    try:
        data = json.loads(message)
    except Exception:
        print("[WARN] Mensaje no es JSON válido:", message)
        return

    print("[INFO] Evento recibido de Evolution, reenviando a n8n...")
    send_to_webhook(data)


def on_error(ws, error):
    print(f"[ERROR] WebSocket: {error}")


def on_close(ws, close_status_code, close_msg):
    print(f"[INFO] WebSocket cerrado: {close_status_code} {close_msg}")


def on_open(ws):
    print("[INFO] WebSocket conectado a Evolution")


def run_ws():
    ws_url = build_ws_url()
    print("[INFO] Conectando a:", ws_url)

    while True:
        try:
            ws = websocket.WebSocketApp(
                ws_url,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
            )
            # ping_interval para mantener viva la conexión
            ws.run_forever(ping_interval=30, ping_timeout=10)
        except Exception as e:
            print(f"[ERROR] Conexión WS caída, reintentando en 5s: {e}")
            time.sleep(5)


if __name__ == "__main__":
    if not EVOLUTION_URL or not EVOLUTION_API_KEY or not WEBHOOK_URL:
        raise RuntimeError("Faltan EVOLUTION_URL, EVOLUTION_API_KEY o WEBHOOK_URL")
    run_ws()
