import secrets
import logging
import timeit

logger = logging.getLogger(__name__)

async def apply_xor_layers(
    message: str,
    layers: int = 50,
    reversible: bool = False,
    entropy_provider=None
) -> tuple:
    """
    Aplica N capas de XOR con entropía del pool.
    entropy_provider: instancia de EntropyPool o None (fallback CSPRNG).
    """
    data     = message.encode('utf-8')
    n        = len(data)
    subclaves = [] if reversible else None

    logger.info(f"Aplicando {layers} capas XOR · {n} bytes · reversible={reversible}")
    start = timeit.default_timer()

    for layer in range(layers):
        if entropy_provider is not None:
            entropy = await entropy_provider.consume(n)
        else:
            entropy = secrets.token_bytes(n)

        entropy = entropy[:n]

        if reversible:
            subclaves.append(entropy)

        data = bytes(a ^ b for a, b in zip(data, entropy))

        if (layer + 1) % 10 == 0:
            logger.info(f"Capa {layer + 1}/{layers} colapsada...")

    elapsed = timeit.default_timer() - start
    logger.info(f"XOR completado en {elapsed:.2f}s")

    return data, subclaves