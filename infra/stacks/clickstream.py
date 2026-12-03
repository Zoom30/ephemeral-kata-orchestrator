from constructs import Construct

from infra.stacks.base import KataStack


class ClickstreamKataStack(KataStack):
    """Kata 5: clickstream analytics. Spec: README, "Kata Catalog"."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- Kata payload: build the practice architecture below ---
