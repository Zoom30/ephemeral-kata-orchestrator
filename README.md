# Ephemeral Kata Orchestrator

A self-destructing AWS sandbox designed for backend engineers to practice infrastructure-as-code (IaC) and system design without the fear of surprise cloud bills. Deploy your complex backend stacks, practice your skills, and let the orchestrator tear it all down automatically when your time is up.

## Key Features

* **Zero Surprise Bills:** Automatically deletes the entire CloudFormation stack after a designated time window.

* **100% Python Native:** Infrastructure and Lambda logic written entirely in Python using AWS CDK and Boto3.

* **Event-Driven Teardown:** Uses EventBridge to detect deployment completion and trigger the countdown.

* **Modular "Kata" Sandbox:** Five ready-to-practice katas (see the [Kata Catalog](#kata-catalog)), one stack each, all sharing the same self-destruct wrapper. Swap in any AWS architecture you want to learn.

## Architecture Breakdown

The project is split into two logical halves: the infrastructure you are practicing on, and the safety net that destroys it.

### 1. The "Kata" Payloads (Your Practice Sandboxes)

Every kata is its own CDK stack in `infra/stacks/`, extending the `KataStack` base class, which attaches the Ephemeral Wrapper automatically. Pick one from the [Kata Catalog](#kata-catalog).

### 2. The Ephemeral Wrapper (The Self-Destruct Mechanism)

* **Amazon EventBridge:** Listens for the `CREATE_COMPLETE` CloudFormation event for this specific stack.

* **AWS Step Functions:** A state machine acting as a timer (e.g., holding a `Wait` state for 4 hours).

* **Terminator Lambda:** A Python/Boto3 function with scoped IAM permissions that calls `cloudformation:DeleteStack` to cleanly wipe the environment.

## Prerequisites

Ensure you have the following installed and configured before starting:

* [AWS CLI](https://aws.amazon.com/cli/) configured with your credentials.

* [AWS CDK](https://docs.aws.amazon.com/cdk/v2/guide/getting_started.html) (Node.js required for the CDK CLI).

* [Python 3.9+](https://www.python.org/downloads/).

* [Docker](https://www.docker.com/) (Optional, but recommended if building Lambda layers).

## Getting Started

### 1. Clone and Setup

* Clone the repository: `git clone https://github.com/yourusername/ephemeral-kata-orchestrator.git`

* Navigate to the directory: `cd ephemeral-kata-orchestrator`

* Create a virtual environment: `python -m venv .venv`

* Activate the environment:

  * MacOS/Linux: `source .venv/bin/activate`

  * Windows: `.venv\Scripts\activate.bat`

* Install dependencies: `pip install -r requirements.txt`

### 2. Configure the Timer

* Open `app.py` or your main stack file.

* Locate the `Step Functions Wait State` configuration.

* Adjust the `duration` to your preferred practice window (default is 4 hours).

### 3. Deploy

* Bootstrap your AWS environment (if you haven't used CDK in this region before): `cdk bootstrap`

* List the katas: `cdk ls`

* Deploy one kata: `cdk deploy <StackName>` (e.g. `cdk deploy FargateAlbKataStack`). The app contains several stacks, so a bare `cdk deploy` refuses to run, which keeps you from spinning up all five at once by accident.

* Review the IAM changes and confirm with `y`.

## The Lifecycle (How it works)

1. **Deploy:** You run `cdk deploy <StackName>`.

2. **Listen:** EventBridge detects the stack deployment success.

3. **Tick-Tock:** Step Functions starts the countdown.

4. **Practice:** You test, break, and iterate on the API/VPC sandbox.

5. **Terminate:** The timer hits zero, triggering the Terminator Lambda.

6. **Clean Slate:** The stack is deleted; your AWS bill remains safe.

## Kata Catalog

Every kata is a stack in `infra/stacks/` that extends `KataStack`, so the Ephemeral Wrapper is attached before you write a single resource. Build inside the `# --- Kata payload ---` marker and deploy one at a time with `cdk deploy <StackName>`.

| # | Kata | Stack | What it trains |
|---|------|-------|----------------|
| 1 | [Private Serverless API](#kata-1-private-serverless-api) | `EphemeralKataOrchestratorStack` | Private networking, PrivateLink, private API Gateway |
| 2 | [Fargate Behind an ALB](#kata-2-fargate-behind-an-alb) | `FargateAlbKataStack` | Containers, load balancing, autoscaling |
| 3 | [Event-Driven Order Pipeline](#kata-3-event-driven-order-pipeline) | `EventPipelineKataStack` | Messaging, retries, idempotency |
| 4 | [Multi-Tenant Authenticated API](#kata-4-multi-tenant-authenticated-api) | `TenantApiKataStack` | Identity, tenant isolation, DynamoDB modelling |
| 5 | [Clickstream Analytics](#kata-5-clickstream-analytics) | `ClickstreamKataStack` | Streaming ingest, data lake, Athena |

**Ground rules for every kata** (these keep the bill at zero):

* **Everything must be deletable.** CDK defaults to `RemovalPolicy.RETAIN` for DynamoDB tables, S3 buckets and Cognito user pools, so they would outlive the teardown. Set `removal_policy=RemovalPolicy.DESTROY`, plus `auto_delete_objects=True` on buckets (CloudFormation cannot delete a non-empty bucket).

* **Prefer pay-per-request pricing and the smallest sizes.** Avoid anything that bills by the hour while idle (RDS, OpenSearch, MSK) unless that is the point of the exercise.

* **Your window starts at the first successful deploy.** Every `UPDATE_COMPLETE` starts an *additional* countdown rather than resetting the first one, so redeploying does not buy you more time.

### Kata 1: Private Serverless API

*Trains: private networking, VPC endpoints (PrivateLink), private API Gateway, locking down egress.*

**The scenario:** A compliance team says the API must only be reachable from inside your network, and nothing in that network may reach the internet. Every piece below follows from that requirement. Without it, a Lambda that only talks to DynamoDB would not need a VPC at all.

**Build**

* **Amazon VPC:** Two AZs, isolated subnets only: no internet gateway, no NAT.

* **Amazon API Gateway (private REST API):** Endpoint type `PRIVATE`, reached through an `execute-api` interface endpoint, with a resource policy that denies any call not arriving through that endpoint (`aws:SourceVpce`). HTTP APIs cannot be private, so this must be a REST API.

* **AWS Lambda (backend):** Runs in the isolated subnets, using **Pydantic** for rigorous JSON schema validation.

* **Amazon DynamoDB + gateway endpoint:** The backend reaches the table through a gateway endpoint whose endpoint policy allows only that one table.

* **AWS Lambda (client):** A tiny function in the same VPC that calls the API, so you have something *inside* the network to test from. Its security group must be allowed to reach the interface endpoint on 443.

**Prove it works:** Run `aws lambda invoke` on the client function and watch an item round-trip through the API to DynamoDB. Then `curl` the same API URL from your laptop and see it rejected. Make the client call an internet address (e.g. `https://example.com`) and watch it time out. Finally, break things on purpose (remove the security-group rule, edit the resource policy, narrow the endpoint policy) and learn what each failure looks like: timeout vs. 403 vs. `AccessDenied`.

**Stretch:** Swap the DynamoDB gateway endpoint for an interface endpoint and compare cost and policy options; add a table resource policy that denies access from outside your endpoint; turn on VPC flow logs and find your rejected traffic; reach the API from your laptop through an EC2 instance and Session Manager (this needs extra interface endpoints).

**Cost & teardown:** The `execute-api` interface endpoint is the only hourly charge (roughly 1¢/hour per AZ); the gateway endpoint is free and there is no NAT. The table needs `DESTROY`. Lambda-owned network interfaces can slow the deletion of subnets and security groups, so allow a few extra minutes for teardown.

### Kata 2: Fargate Behind an ALB

*Trains: containers, load balancing, autoscaling, NAT vs. VPC endpoints.*

**Build**

* **Amazon VPC:** Two AZs; public subnets for the load balancer, private subnets for the tasks.

* **Application Load Balancer:** HTTP listener and a target group with a tuned health check.

* **Amazon ECS on Fargate:** A service of at least two tasks running a public image (e.g. `public.ecr.aws/docker/library/nginx`), or your own via `ContainerImage.from_asset` (needs Docker).

* **Egress for the private tasks:** Pick one and justify it: a NAT gateway (simple, roughly 5¢/hour), or VPC endpoints (`ecr.api`, `ecr.dkr`, S3 gateway, `logs`) with the image in your private ECR.

* **Scaling and safe deploys:** Target-tracking autoscaling (CPU or requests per target) and the deployment circuit breaker with rollback.

**Prove it works:** Hit the ALB and see responses from more than one task. Stop a task by hand and watch ECS replace it with no downtime. Deploy a deliberately broken image and watch the circuit breaker roll it back. Generate load (e.g. with `hey`) and watch the service scale out.

**Stretch:** ECS Exec into a running task; ALB access logs to S3; path-based routing to a second service; CodeDeploy blue/green.

**Cost & teardown:** ALB + NAT + two small tasks is roughly 10¢/hour. Lower the target group's deregistration delay so teardown is not slow, and give any log group or access-log bucket `DESTROY` (and `auto_delete_objects`).

### Kata 3: Event-Driven Order Pipeline

*Trains: decoupling, at-least-once delivery, retries, idempotency.*

**Build**

* **Amazon API Gateway (HTTP API):** `POST /orders` wired straight to EventBridge `PutEvents` through a service integration, with no Lambda on the hot path.

* **Amazon EventBridge:** A custom event bus with content-based rules, e.g. `OrderPlaced` events with `total > 100` go to a "review" queue and the rest to a "fulfilment" queue.

* **Amazon SQS:** One queue per consumer, each with a dead-letter queue and a deliberate `maxReceiveCount`. Derive the visibility timeout from the consumer's timeout (AWS recommends at least 6x).

* **AWS Lambda:** Consumers on an SQS event source, validating payloads with **Pydantic** and returning partial batch responses (`ReportBatchItemFailures`).

* **Amazon DynamoDB:** An orders table written with a conditional put on `order_id`, so a redelivered event cannot create a duplicate.

**Prove it works:** Trace an order from API to bus to queue to table. Post a malformed order and watch it exhaust its retries into the DLQ *without* blocking the good messages in the same batch. Redrive the DLQ, and deliver the same order twice to confirm only one row exists.

**Stretch:** Event archive and replay; SNS fan-out; a CloudWatch alarm on DLQ depth; EventBridge Pipes; a FIFO queue with message groups.

**Cost & teardown:** Everything is pay-per-request, so pennies. The orders table needs `DESTROY`.

### Kata 4: Multi-Tenant Authenticated API

*Trains: authentication vs. authorization, tenant isolation, DynamoDB single-table design.*

**Build**

* **Amazon Cognito:** A user pool and app client, with a `tenant_id` custom attribute on every user (it shows up as the `custom:tenant_id` claim). The ID token carries custom attributes (only ones the app client is allowed to read); the access token does not by default.

* **Amazon API Gateway (HTTP API):** A JWT authorizer pointed at the user pool, with no authorizer Lambda.

* **AWS Lambda:** CRUD handlers with **Pydantic** models. The tenant comes from the verified JWT claims, never from the request body or path.

* **Amazon DynamoDB:** One table, single-table design: `PK = TENANT#<id>`, `SK = <ENTITY>#<id>`, plus a GSI for a second access pattern (e.g. "open tickets, newest first").

**Prove it works:** Create two users in two tenants and get an ID token for each. No token gets a 401. Tenant A creates items; tenant B lists nothing and cannot fetch A's items by id. A request body that names another tenant is ignored.

**Stretch:** Enforce isolation in IAM as well as in code (`dynamodb:LeadingKeys` with a per-request scoped session); a pre-token-generation trigger that injects the tenant claim; per-route throttling; TTL and point-in-time recovery on the table.

**Cost & teardown:** Cognito and on-demand DynamoDB are effectively free at this scale. Both the user pool and the table default to `RETAIN`; set `DESTROY` or they survive the teardown.

### Kata 5: Clickstream Analytics

*Trains: streaming ingest, shard math, data-lake layout, cost-aware querying.*

**Build**

* **Amazon Kinesis Data Streams:** A single provisioned shard (roughly 1.5¢/hour) fed by a small producer script. Choose a partition key and be able to explain what a skewed one does.

* **Amazon Data Firehose:** Delivers the stream to S3, converting JSON to Parquet with a Glue table schema and writing `year=/month=/day=/hour=` prefixes.

* **AWS Glue Data Catalog + Amazon Athena:** A database and table defined in CDK with **partition projection** (no crawler, no `MSCK REPAIR TABLE`), and an Athena workgroup with its own results bucket and a bytes-scanned-per-query cutoff.

* **AWS Lambda:** A second consumer of the same stream (event source mapping with `bisect_batch_on_error`) that keeps per-minute page-view counts in DynamoDB.

**Prove it works:** Push a few thousand events, wait out the Firehose buffer, and query them in Athena. Compare bytes scanned with and without a partition filter. Push past one shard's write limit (1 MB/s or 1,000 records/s) and handle the resulting throttling in the producer.

**Stretch:** Enhanced fan-out for the Lambda consumer (the two consumers otherwise share the shard's read throughput); a Firehose transform Lambda; a Firehose error-output prefix with an alarm.

**Cost & teardown:** Athena's $5/TB scanned is negligible under the cutoff. The lake bucket *and* the Athena results bucket both need `DESTROY` + `auto_delete_objects`, otherwise stack deletion fails on the non-empty bucket.

## Extending the Sandbox

Want to practice something that is not in the catalog?

* Add a stack in `infra/stacks/` that extends `KataStack` (copy any scaffold, e.g. `fargate_alb.py`).

* Register it in `infra/app.py` and add it to `ALL_STACKS` in `infra/tests/unit/test_kata_stacks.py`.

* Build whatever you like inside it: ECS Clusters, SQS Queues, SageMaker endpoints.

* The Ephemeral Wrapper will still track the stack ID and delete whatever you build.
