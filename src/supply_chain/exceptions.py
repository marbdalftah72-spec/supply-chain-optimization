"""Typed exceptions for the supply chain platform."""
class SupplyChainError(Exception):
    """Base error."""
class ValidationError(SupplyChainError, ValueError):
    """Invalid input data."""
class NotFoundError(SupplyChainError, KeyError):
    """Referenced entity does not exist."""
class CapacityError(SupplyChainError):
    """Capacity would be exceeded."""
class InfeasibleError(SupplyChainError):
    """No feasible plan exists under given constraints."""
class PersistenceError(SupplyChainError):
    """Storage read/write failure."""
