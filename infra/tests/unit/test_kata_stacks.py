import aws_cdk as cdk
import pytest
from aws_cdk import assertions
from aws_cdk import aws_lambda as _lambda

from infra.stacks.clickstream import ClickstreamKataStack
from infra.stacks.event_pipeline import EventPipelineKataStack
from infra.stacks.fargate_alb import FargateAlbKataStack
from infra.stacks.private_serverless_api import EphemeralKataOrchestratorStack
from infra.stacks.tenant_api import TenantApiKataStack

# Every stack in the app must carry its own self-destruct. Add new katas here.
ALL_STACKS = [
    EphemeralKataOrchestratorStack,
    FargateAlbKataStack,
    EventPipelineKataStack,
    TenantApiKataStack,
    ClickstreamKataStack,
]


@pytest.fixture(autouse=True)
def offline_lambda_code(monkeypatch):
    """Skip the uv/pip/Docker asset bundling: these tests only check wiring."""
    monkeypatch.setattr(
        "infra.constructs_lib.cleanup_construct.build_lambda_code",
        lambda: _lambda.Code.from_inline("def handler(event, context): pass"),
    )


@pytest.mark.parametrize("stack_cls", ALL_STACKS)
def test_stack_destroys_itself(stack_cls):
    template = assertions.Template.from_stack(stack_cls(cdk.App(), "Kata"))

    # The countdown: one timer state machine, started by this stack's own
    # CREATE_COMPLETE / UPDATE_COMPLETE event.
    template.resource_count_is("AWS::StepFunctions::StateMachine", 1)
    template.has_resource_properties(
        "AWS::Events::Rule",
        {
            "EventPattern": {
                "source": ["aws.cloudformation"],
                "detail": {"stack-id": [{"Ref": "AWS::StackId"}]},
            }
        },
    )

    # The terminator: allowed to delete this stack and nothing else.
    template.has_resource_properties(
        "AWS::IAM::Policy",
        {
            "PolicyDocument": {
                "Statement": assertions.Match.array_with(
                    [
                        {
                            "Action": "cloudformation:DeleteStack",
                            "Effect": "Allow",
                            "Resource": {"Ref": "AWS::StackId"},
                        }
                    ]
                )
            }
        },
    )
