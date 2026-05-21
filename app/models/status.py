"""Order status models and state machine.

Defines order status enum and state machine for validating
order status transitions.
"""

from enum import Enum


class StatusEnum(str, Enum):
    """Order status enumeration.
    
    Attributes:
        WAITING: Order placed, waiting to be prepared.
        PREPARATION: Order is being prepared.
        READY: Order is ready for pickup/delivery.
        DELIVERED: Order has been delivered to customer.
    """
    WAITING = "Waiting"
    PREPARATION = "Preparation"
    READY = "Ready"
    DELIVERED = "Delivered"


class StatusBase:
    """Base class for order status state machine.
    
    Attributes:
        next_status: The only valid next status from this state.
    """
    next_status: StatusEnum | None = None

    def validate_next_status(self, next_status: StatusEnum) -> bool:
        """Validate if a status transition is allowed.
        
        Args:
            next_status: The status to transition to.
            
        Returns:
            bool: True if transition is valid, False otherwise.
        """
        return next_status == self.next_status


class WaitingStatus(StatusBase):
    """Waiting status - order can transition to Preparation."""
    next_status: StatusEnum | None = StatusEnum.PREPARATION


class PreparationStatus(StatusBase):
    """Preparation status - order can transition to Ready."""
    next_status: StatusEnum | None = StatusEnum.READY


class ReadyStatus(StatusBase):
    """Ready status - order can transition to Delivered."""
    next_status: StatusEnum | None = StatusEnum.DELIVERED


class DeliveredStatus(StatusBase):
    """Delivered status - final state, no further transitions."""
    next_status: StatusEnum | None = None


def get_status(status: StatusEnum) -> StatusBase:
    """Get the status state object for a given status enum.
    
    Args:
        status: The status enum value.
        
    Returns:
        StatusBase: The corresponding status state object.
    """
    status_map = {
        StatusEnum.WAITING: WaitingStatus(),
        StatusEnum.PREPARATION: PreparationStatus(),
        StatusEnum.READY: ReadyStatus(),
        StatusEnum.DELIVERED: DeliveredStatus(),
    }
    return status_map[status]
