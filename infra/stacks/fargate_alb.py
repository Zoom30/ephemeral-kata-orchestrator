from constructs import Construct

from infra.stacks.base import KataStack


class FargateAlbKataStack(KataStack):
    """Kata 2: Fargate service behind an ALB. Spec: README, "Kata Catalog"."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- Kata payload: build the practice architecture below ---
