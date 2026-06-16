"""
Consultor de Clima
------------------
Consume la API de Open-Meteo (gratuita, sin API key) para obtener
el clima actual de cualquier ciudad usando coordenadas.
Guarda el historial de consultas en SQLite.

Conceptos: requests, response.json(), SQLite, try/except/finally
"""

import sqlite3
import requests
from datetime import datetime

# --- Coordenadas de ciudades argentinas de ejemplo ---
CIUDADES = {
    "buenos aires": (-34.61, -58.38),
    "cordoba":      (-31.42, -64.18),
    "rosario":      (-32.94, -60.65),
    "mendoza":      (-32.89, -68.85),
    "salta":        (-24.78, -65.42),
}

def obtener_clima(lat, lon):
    """Llama a la API y devuelve temperatura y descripción."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": True
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    return data["current_weather"]

def crear_tabla(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ciudad      TEXT,
            temperatura REAL,
            velocidad_viento REAL,
            fecha       TEXT
        )
    """)

def guardar_consulta(cursor, ciudad, temperatura, viento):
    cursor.execute("""
        INSERT INTO historial (ciudad, temperatura, velocidad_viento, fecha)
        VALUES (?, ?, ?, ?)
    """, (ciudad, temperatura, viento, datetime.now().strftime("%Y-%m-%d %H:%M")))

def mostrar_historial(cursor):
    cursor.execute("SELECT ciudad, temperatura, velocidad_viento, fecha FROM historial ORDER BY id DESC")
    registros = cursor.fetchall()
    print("\n--- Historial de consultas ---")
    for r in registros:
        print(f"{r[3]} | {r[0].title()} | {r[1]}°C | Viento: {r[2]} km/h")

def main():
    print("=== Consultor de Clima ===")
    print("Ciudades disponibles:", ", ".join(CIUDADES.keys()))
    ciudad = input("\nIngresá una ciudad: ").strip().lower()

    if ciudad not in CIUDADES:
        print("Ciudad no encontrada.")
        return

    conn = None
    try:
        lat, lon = CIUDADES[ciudad]
        clima = obtener_clima(lat, lon)

        temperatura = clima["temperature"]
        viento      = clima["windspeed"]

        print(f"\nClima en {ciudad.title()}:")
        print(f"  Temperatura : {temperatura}°C")
        print(f"  Viento      : {viento} km/h")

        conn = sqlite3.connect("clima.db")
        cursor = conn.cursor()
        crear_tabla(cursor)
        guardar_consulta(cursor, ciudad, temperatura, viento)
        conn.commit()

        mostrar_historial(cursor)

    except requests.exceptions.RequestException as e:
        print(f"Error al conectar con la API: {e}")
    except sqlite3.Error as e:
        print(f"Error en la base de datos: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    main()
