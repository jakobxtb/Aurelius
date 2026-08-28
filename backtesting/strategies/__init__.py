"""Built-in backtesting strategies."""

from aurelius.backtesting.strategies.buy_and_hold import BuyAndHoldStrategy
from aurelius.backtesting.strategies.sma_crossover import SMACrossoverStrategy
from aurelius.backtesting.strategies.rsi_reversion import RSIMeanReversionStrategy
from aurelius.backtesting.strategies.volatility_sizing import VolatilitySizingStrategy

STRATEGY_REGISTRY: dict[str, type] = {
    "buy-and-hold": BuyAndHoldStrategy,
    "sma-cross": SMACrossoverStrategy,
    "rsi-reversion": RSIMeanReversionStrategy,
    "volatility-sizing": VolatilitySizingStrategy,
}


def get_strategy(name: str, params: dict | None = None) -> object:
    """Get a strategy instance by name.

    Args:
        name: Strategy name (must be in STRATEGY_REGISTRY).
        params: Optional strategy parameters.

    Returns:
        Strategy instance.

    Raises:
        ValueError: If strategy name is not found.
    """
    if name not in STRATEGY_REGISTRY:
        available = ", ".join(STRATEGY_REGISTRY.keys())
        raise ValueError(f"Unknown strategy '{name}'. Available: {available}")
    return STRATEGY_REGISTRY[name](params)


__all__ = [
    "BuyAndHoldStrategy",
    "SMACrossoverStrategy",
    "RSIMeanReversionStrategy",
    "VolatilitySizingStrategy",
    "STRATEGY_REGISTRY",
    "get_strategy",
]
