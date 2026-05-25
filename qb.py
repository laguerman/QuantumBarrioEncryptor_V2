# qb.py - QuantumBarrio Hub v12.0
# Dr. Engineering + Quantum Physics Mode | Seguridad, Rapidez y Escalabilidad

import asyncio
import logging
import os
import sys
import hashlib
from pathlib import Path
from typing import Optional, Tuple

from dotenv import load_dotenv
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend

# Configuración temprana de logs (seguridad primero)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

load_dotenv()

# Importar módulo de fuentes (tu estructura actual)
sys.path.append(str(Path(__file__).parent))
from src.entropy.sources import EntropySources

# ====================== CONFIGURACIÓN ======================
CONFIG_FILE = "config.json"
API_KEY_ANU = os.getenv("API_KEY_ANU")
API_KEY_IONQ = os.getenv("API_KEY_IONQ")

if not API_KEY_ANU:
    logger.critical("API_KEY_ANU no encontrada en .env")
    sys.exit(1)

# Inicializar fuentes de entropía (clave IonQ opcional)
entropy_sources = EntropySources(
    anu_api_key=API_KEY_ANU,
    ionq_api_key=API_KEY_IONQ
)

# ====================== MOTOR CRIPTOGRÁFICO ======================
async def secure_encrypt(
    message: str,
    layers: int = 100,
    source: str = "hybrid",
    note: str = "Rage eterno del vacío cuántico"
) -> Tuple[str, bytes, bytes, bytes, list, bytes]:
    """
    Motor criptográfico principal.
    Seguridad: XOR múltiple + AES-GCM + mezcla de fuentes cuánticas.
    """
    if not message:
        message = "¡Feliz 2026 eterno!"

    data = message.encode('utf-8')
    logger.info(f"Iniciando encriptación con {layers} capas | Fuente: {source.upper()}")

    start = asyncio.get_event_loop().time()

    # Obtener entropía híbrida
    required_bytes = len(data)
    entropy = await entropy_sources.get_entropy(n_bytes=required_bytes, source=source)

    # Capas XOR con entropía fresca
    subclaves = []
    for i in range(layers):
        layer_entropy = await entropy_sources.get_entropy(n_bytes=required_bytes, source=source)
        layer_entropy = layer_entropy[:required_bytes]
        subclaves.append(layer_entropy)
        
        data = bytes(a ^ b for a, b in zip(data, layer_entropy))
        
        if (i + 1) % 50 == 0:
            logger.info(f"🛸 Capa {i+1}/{layers} colapsada...")

    # Capa final AES-256-GCM
    salt = os.urandom(16)
    aes_key = os.urandom(32)
    nonce = os.urandom(12)  # Recomendado para GCM

    cipher = Cipher(algorithms.AES(aes_key), modes.GCM(nonce), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(data) + encryptor.finalize()
    tag = encryptor.tag

    elapsed = asyncio.get_event_loop().time() - start
    logger.info(f"✅ Encriptación completada en {elapsed:.2f}s | {layers} capas")

    return ciphertext.hex(), aes_key, nonce, tag, subclaves, salt


# ====================== MAIN ======================
async def main():
    print("\n" + "="*75)
    print("       QUANTUM BARRIO HUB v12.0")
    print("       Entropía Cuántica Híbrida (ANU + IonQ)")
    print("       Modo: Seguridad + Rapidez + Escalabilidad")
    print("="*75)

    while True:
        print("\n1. Encriptar mensaje")
        print("2. Encriptar desde archivo")
        print("3. Encriptar desde clipboard")
        print("4. Desencriptar trofeo")
        print("5. Ver estado del sistema")
        print("6. Salir")

        opcion = input("\nSelecciona una opción (1-6): ").strip()

        if opcion == "1":
            message = input("Mensaje a encriptar: ").strip() or "¡Feliz 2026 eterno!"
            layers = int(input("Capas (default 100): ") or 100)
            source = input("Fuente (anu/ionq/hybrid): ").strip().lower() or "hybrid"
            
            try:
                ct_hex, key, nonce, tag, subclaves, salt = await secure_encrypt(
                    message, layers=layers, source=source
                )
                print(f"\n🚀 MENSAJE ENCRIPTADO:\n{ct_hex[:100]}... ({len(ct_hex)} chars)")
                print(f"🔑 AES_KEY (hex): {key.hex()}")
            except Exception as e:
                logger.error(f"Error durante encriptación: {e}")

        elif opcion == "6":
            print("¡Hasta pronto en el vacío cuántico!")
            break

        else:
            print("Opción no implementada aún. En desarrollo.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n¡Hasta pronto en el vacío cuántico!")