from datetime import datetime
from typing import Optional
from .models import WorkOrder, WorkOrderState

class InvalidTransitionError(Exception):
    pass

VALID_TRANSITIONS = {
    WorkOrderState.CREATED: [WorkOrderState.ASSIGNED],
    WorkOrderState.ASSIGNED: [WorkOrderState.ACCEPTED, WorkOrderState.CREATED],
    WorkOrderState.ACCEPTED: [WorkOrderState.IN_PROGRESS, WorkOrderState.ASSIGNED],
    WorkOrderState.IN_PROGRESS: [WorkOrderState.COMPLETED, WorkOrderState.ACCEPTED],
    WorkOrderState.COMPLETED: [WorkOrderState.EVALUATED, WorkOrderState.IN_PROGRESS],
    WorkOrderState.EVALUATED: [],
}

def can_transition(from_state: WorkOrderState, to_state: WorkOrderState) -> bool:
    return to_state in VALID_TRANSITIONS.get(from_state, [])

def transition(wo: WorkOrder, to_state: WorkOrderState) -> WorkOrder:
    if not can_transition(wo.state, to_state):
        raise InvalidTransitionError(f"Cannot transition from {wo.state.value} to {to_state.value}")
    wo.state = to_state
    wo.updated_at = datetime.now()
    if to_state == WorkOrderState.COMPLETED:
        wo.completed_at = datetime.now()
    return wo

def get_available_actions(state: WorkOrderState) -> list:
    return [s.value for s in VALID_TRANSITIONS.get(state, [])]