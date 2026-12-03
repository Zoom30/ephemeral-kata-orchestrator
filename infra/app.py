#!/usr/bin/env python3
import os

import aws_cdk as cdk
from stacks.clickstream import ClickstreamKataStack
from stacks.event_pipeline import EventPipelineKataStack
from stacks.fargate_alb import FargateAlbKataStack
from stacks.private_serverless_api import PrivateServerlessAPIKataStack
from stacks.tenant_api import TenantApiKataStack

app = cdk.App()

# If you don't specify 'env', stacks are environment-agnostic.
# Account/Region-dependent features and context lookups will not work,
# but a single synthesized template can be deployed anywhere.
# Uncomment the account line to specialize for the AWS Account implied by
# the current CLI configuration.
# For more information, see https://docs.aws.amazon.com/cdk/latest/guide/environments.html
env = cdk.Environment(
    # account=os.getenv("CDK_DEFAULT_ACCOUNT"),
    region=os.getenv("AWS_DEFAULT_REGION", "eu-west-1"),
)

# Kata 1: private serverless API (see README, "Kata Catalog")
PrivateServerlessAPIKataStack(app, "PrivateServerlessAPIKataStack", env=env)

# Katas 2-5. Each extends KataStack, so each gets its own CleanupConstruct.
# `cdk deploy` needs a stack name now, e.g. `cdk deploy FargateAlbKataStack`.
FargateAlbKataStack(app, "FargateAlbKataStack", env=env)
EventPipelineKataStack(app, "EventPipelineKataStack", env=env)
TenantApiKataStack(app, "TenantApiKataStack", env=env)
ClickstreamKataStack(app, "ClickstreamKataStack", env=env)

app.synth()
