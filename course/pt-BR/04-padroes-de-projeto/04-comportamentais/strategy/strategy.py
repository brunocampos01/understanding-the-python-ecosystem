"""
Strategy pattern: a family of interchangeable algorithms.

- strategy.py (this file): the Strategy interface and concrete strategies.
- context.py: the Context, which knows only the Strategy interface.

Reference:
https://levelup.gitconnected.com/design-patterns-in-python-strategy-pattern-2189c540756d
"""
from abc import ABC, abstractmethod


class Strategy(ABC):
    """
    The Strategy interface declares operations common to all supported
    versions of some algorithm.

    The Context uses this interface to call the algorithm defined by
    Concrete Strategies.
    """

    @abstractmethod
    def do_algorithm(self, data: list) -> list:
        pass


class AscendingStrategy(Strategy):
    """Concrete Strategy: sort from the smallest to the largest value."""

    def do_algorithm(self, data: list) -> list:
        return sorted(data)


class DescendingStrategy(Strategy):
    """Concrete Strategy: sort from the largest to the smallest value."""

    def do_algorithm(self, data: list) -> list:
        return sorted(data, reverse=True)
