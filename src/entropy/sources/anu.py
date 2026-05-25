import secrets
import logging
import aiohttp
from src.secrets_manager import secrets_manager

logger = logging.getLogger(__name__)


async def fetch_anu(session: aiohttp.ClientSession, elements: int = 512) -> bytes:
    """Entropía del vacío cuántico — ANU QRNG."""

    if not (1 <= elements <= 1024):
        raise ValueError("elements debe estar entre 1 y 1024")

    params  = {'length': elements, 'type': 'hex16'}
    headers = {'x-api-key': secrets_manager.get_anu_key()}

    try:
        async with session.get(
            secrets_manager.get_anu_url(),
            params=params,
            headers=headers,
            timeout=aiohttp.ClientTimeout(total=15)
        ) as resp:
            if resp.status in (403, 404, 500):
                logger.warning(f"ANU HTTP {resp.status} → fallback CSPRNG")
                return secrets.token_bytes(elements * 2)
            resp.raise_for_status()
            data = await resp.json()
            if not data.get('success'):
                return secrets.token_bytes(elements * 2)
            return bytes.fromhex(''.join(data['data']))

    except Exception as e:
        logger.debug(f"ANU error: {e}")
        return secrets.token_bytes(elements * 2)