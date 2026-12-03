from constructs import Construct

from infra.stacks.base import KataStack


class EventPipelineKataStack(KataStack):
    """Kata 3: event-driven order pipeline. Spec: README, "Kata Catalog"."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- Kata payload: build the practice architecture below ---
