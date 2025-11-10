import time
from tls_client import Session
from bs4 import BeautifulSoup
import logging
import re

# Logging-Konfiguration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

previous_content = ''
monitor_url = 'https://audidefuehrungen2.regiondo.com/english-highlight-tour-final-assembly'
discord_webhook_url = 'https://discordapp.com/api/webhooks/1096491409193828372/dFKyIHUGerox48OM8bmeXhtnHiop8VpaIDDXRtO_u5hC8iEZC_TYymSajxlSogLaFZfJ'
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
}

session = Session(
    client_identifier="chrome_107",
    random_tls_extension_order=True
)

def send_discord_notification(message):
    payload = {
        "content": message
    }
    response = session.post(discord_webhook_url, json=payload)
    if response.status_code != 204:
        logger.error("Fehler beim Senden der Benachrichtigung an Discord.")

def is_timestamp(text):
    # Überprüfe, ob der Text ein Timestamp ist
    # Hier könnten verschiedene Regeln verwendet werden, je nachdem, wie Timestamps auf der Seite formatiert sind
    # Beispiel: Überprüfen, ob der Text aus Zahlen besteht und eine bestimmte Länge hat
    return re.match(r'\b\d{10}\b', text) is not None

while True:
    try:
        # HTML-Inhalt der Seite abrufen
        response = session.get(monitor_url, headers=headers)
        if response.status_code == 200:
            current_html = response.text
            
            # Extrahiere den reinen Text aus dem HTML-Inhalt
            previous_text = BeautifulSoup(previous_content, 'html.parser').get_text()
            current_text = BeautifulSoup(current_html, 'html.parser').get_text()
            
            logger.debug("Vorheriger Text:")
            logger.debug(previous_text)
            logger.debug("Aktueller Text:")
            logger.debug(current_text)
            
            # Vergleiche den reinen Text der Klasse product-shop wl-border-main
            if previous_text != current_text:
                differences = []
                for i in range(min(len(previous_text), len(current_text))):
                    if previous_text[i] != current_text[i]:
                        # Ignoriere den Unterschied, wenn es sich um einen Timestamp handelt
                        if is_timestamp(current_text[i]):
                            continue
                        start_index = max(0, i - 20)
                        end_index = min(len(current_text), i + 21)
                        context_before = previous_text[start_index:i]
                        context_after = previous_text[i:end_index]
                        differences.append((i, previous_text[i], current_text[i], context_before, context_after))
                change_message = f"Änderung auf der Seite: {monitor_url}\nÄnderungen:"
                for diff in differences:
                    change_message += f"\nPosition: {diff[0]}, Vorher: {diff[3]}, Änderung: {diff[1]} -> {diff[2]}, Nachher: {diff[4]}"
                send_discord_notification(change_message)
                logger.info("Änderung auf der Seite festgestellt.")
            else:
                logger.info("Keine Änderung auf der Seite festgestellt.")

            # Aktualisiere vorherigen HTML-Inhalt
            previous_content = current_html

        else:
            logger.error("Fehler beim Abrufen der Seite.")

        # Eine Sekunde warten, bevor die nächste Überprüfung durchgeführt wird
        time.sleep(1)
    
    except Exception as e:
        logger.exception(f"Fehler aufgetreten: {str(e)}")
