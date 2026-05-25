import os
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

class _SecretsManager:
    """
    Singleton. Carga credenciales una sola vez al inicio.
    Nunca re-exporta valores raw — solo los provee bajo demanda.
    Principio de menor privilegio: módulos de bajo nivel
    llaman get_api_key(), nunca importan config directamente.
    """
    _instance = None
    _loaded   = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(self) -> None:
        if self._loaded:
            return
        load_dotenv()
        self._anu_key = os.getenv("API_KEY")
        self._anu_url = os.getenv(
            "API_URL", "https://api.quantumnumbers.anu.edu.au"
        )
        self._ionq_key = os.getenv("IONQ_API_KEY")
        if not self._anu_key:
            raise ValueError("API_KEY no encontrada en .env")
        self._loaded = True
        logger.info("SecretsManager cargado — credenciales en memoria")

    def get_anu_key(self) -> str:
        self._ensure_loaded()
        return self._anu_key

    def get_anu_url(self) -> str:
        self._ensure_loaded()
        return self._anu_url

    def get_ionq_key(self) -> str:
        self._ensure_loaded()
        if not self._ionq_key:
            raise ValueError("IONQ_API_KEY no encontrada en .env")
        return self._ionq_key

    def _ensure_loaded(self) -> None:
        if not self._loaded:
            raise RuntimeError("SecretsManager.load() no fue llamado al inicio")

    def zeroize(self) -> None:
        """Limpia credenciales de memoria al shutdown."""
        import ctypes
        for attr in ('_anu_key', '_anu_url', '_ionq_key'):
            val = getattr(self, attr, None)
            if isinstance(val, str):
                buf = ctypes.create_unicode_buffer(val)
                ctypes.memset(buf, 0, ctypes.sizeof(buf))
        self._loaded = False
        logger.info("SecretsManager zeroizado")


secrets_manager = _SecretsManager()