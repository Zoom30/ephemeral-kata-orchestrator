from aws_cdk import Stack
from constructs import Construct

from infra.constructs_lib.cleanup_construct import CleanupConstruct
from infra.types.infra_types import CleanupProps


class KataStack(Stack):
    """Base class for every kata stack.

    Wires the Ephemeral Wrapper (`CleanupConstruct`) into the stack so that a
    kata can never be deployed without its self-destruct timer. Subclasses
    only add their own practice payload after calling `super().__init__`.
    """

    def __init__(
        self, scope: Construct, construct_id: str, wait_duration: int = 2, **kwargs
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.cleanup = CleanupConstruct(
            self,
            "CleanupConstruct",
            props=CleanupProps(
                stack_id=self.stack_id, wait_duration_mins=wait_duration
            ),
        )
