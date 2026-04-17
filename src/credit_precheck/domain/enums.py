from enum import Enum


class Decision(str, Enum):
    APPROVE_RECOMMENDED = "APPROVE_RECOMMENDED"
    MANUAL_REVIEW_RECOMMENDED = "MANUAL_REVIEW_RECOMMENDED"
    REJECTED = "REJECTED"


class SupplierTier(str, Enum):
    CORE = "CORE"
    STRATEGIC = "STRATEGIC"
    STANDARD = "STANDARD"
    WATCHLIST = "WATCHLIST"


class OrderStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    DISPUTED = "DISPUTED"


class LogisticsStatus(str, Enum):
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"
    EXCEPTION = "EXCEPTION"
    MISSING = "MISSING"


class AcceptanceStatus(str, Enum):
    ACCEPTED = "ACCEPTED"
    PENDING = "PENDING"
    REJECTED = "REJECTED"
    MISSING = "MISSING"


class ReceivableStatus(str, Enum):
    OPEN = "OPEN"
    FINANCED = "FINANCED"
    SETTLED = "SETTLED"
    OVERDUE = "OVERDUE"
    DISPUTED = "DISPUTED"

