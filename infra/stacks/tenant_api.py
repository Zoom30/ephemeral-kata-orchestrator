from constructs import Construct

from infra.stacks.base import KataStack


class TenantApiKataStack(KataStack):
    """Kata 4: multi-tenant authenticated API. Spec: README, "Kata Catalog"."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- Kata payload: build the practice architecture below ---
