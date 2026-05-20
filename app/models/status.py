from enum import Enum


class StatusEnum(str, Enum):
    WAITING = "Waiting"
    PREPARATION = "Preparation"
    READY = "Ready"
    DELIVERED = "Delivered"


class StatusBase:
    next_status: StatusEnum | None = None

    def validate_next_status(self, next_status: StatusEnum) -> bool:
        return next_status == self.next_status


class WaitingStatus(StatusBase):
    next_status: StatusEnum | None = StatusEnum.PREPARATION


class PreparationStatus(StatusBase):
    next_status: StatusEnum | None = StatusEnum.READY


class ReadyStatus(StatusBase):
    next_status: StatusEnum | None = StatusEnum.DELIVERED


class DeliveredStatus(StatusBase):
    next_status: StatusEnum | None = None


def get_status(status: StatusEnum) -> StatusBase:
    status_map = {
        StatusEnum.WAITING: WaitingStatus(),
        StatusEnum.PREPARATION: PreparationStatus(),
        StatusEnum.READY: ReadyStatus(),
        StatusEnum.DELIVERED: DeliveredStatus(),
    }
    return status_map[status]
