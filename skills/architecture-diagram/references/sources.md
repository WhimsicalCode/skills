# Reading each kind of source

`scan` lists what a folder has. Read the infrastructure first: it says what runs and where. Then
read what the code connects to: it says which links exist. Read only what the diagram needs, and
note each part's file and lines for its `ref`.

## Terraform and OpenTofu (`*.tf`)

- **Parts** are resources that run or keep data: `aws_ecs_service`, `aws_lambda_function`,
  `aws_instance`, `aws_db_instance`, `aws_rds_cluster`, `aws_dynamodb_table`,
  `aws_elasticache_*`, `aws_s3_bucket`, `aws_sqs_queue`, `aws_sns_topic`, `aws_lb`,
  `aws_cloudfront_distribution`, `aws_api_gateway_*`/`aws_apigatewayv2_api`, and their Google
  (`google_cloud_run_service`, `google_sql_database_instance`, `google_pubsub_topic`) and Azure
  (`azurerm_linux_web_app`, `azurerm_mssql_database`, `azurerm_servicebus_queue`) twins.
- **Fold into their part** what only configures it: task definitions, target groups, listeners,
  IAM roles and policies, security groups, parameter groups, alarms, log groups, DNS records,
  bucket policies. List the kinds you folded in `skipped` in a line or two, not each resource.
- **Boundaries**: the `provider` block's region and the account or project (`assume_role`,
  `project`, `subscription_id`) are a `cloud` boundary; `aws_vpc` or a `vpc` module a `network`;
  its public and private subnets a `subnet` each, when parts sit in them (`subnets`,
  `subnet_ids`, `vpc_config`, `db_subnet_group_name`). An EKS or ECS cluster is a `cluster`.
- **Links** come from references between resources: a CloudFront origin pointing at a load
  balancer or a bucket, a listener forwarding to a target group of a service, an event source
  mapping from a queue to a function, an S3 notification, an API Gateway integration. Links from
  your code to a database or a queue show in the environment the resource passes to the code
  (`environment`, `container_definitions`), then in the code itself.
- **Modules**: a local module (`source = "./modules/api"`) is read like the rest. A registry
  module (`terraform-aws-modules/vpc/aws`) is known by its name and inputs: don't fetch it.
- **Several environments** (`envs/staging`, `envs/production`, workspaces): draw production, and
  say the others have the same shape if they do.
- **Never open** `*.tfstate`: it holds every secret Terraform manages. In `*.tfvars`, read the
  names, never the values.

## CloudFormation, SAM and CDK

- CloudFormation and SAM templates (`Resources:` with `Type: AWS::...`) read like Terraform: the
  `Type` says what it is, `!Ref` and `!GetAtt` say what it connects to. SAM's
  `AWS::Serverless::Function` `Events` are links into the function (an API, a queue, a schedule).
- CDK (`cdk.json`): read the app's stacks in code (`lib/*-stack.ts`, `*_stack.py`): each `new
  Function`, `new Bucket`, `new Queue` is a resource, and `grant*`, `addEventSource` and
  environment variables are links. If `cdk.out/` exists, `scan` skips it: read the code.

## Docker Compose

- Each service under `services:` is a part: your code (`build:`) is a `service`, an image of a
  database, cache or queue (`postgres`, `redis`, `rabbitmq`, `elasticmq`) is the kind it is, with
  the image in `tech` (`Postgres 16`).
- **Links**: `depends_on` and the hosts in `environment` (`DATABASE_URL`, `REDIS_URL`,
  `http://api:4000`) say who calls whom. A hostname is the service of that name.
- **Boundaries**: the compose project is a `host`; named `networks` are a `network` each, when
  they split services apart.
- Compose files often hold passwords inline (`POSTGRES_PASSWORD: example`): never copy them.
- If the repository also has production infrastructure, compose is usually the laptop setup:
  draw production, and list compose in `skipped`, unless the user asks for it.

## Kubernetes, Helm and Kustomize

- A `Deployment`, `StatefulSet` or `DaemonSet` is a part, with its `Service`, `HPA`, `ConfigMap`
  and `PodDisruptionBudget` folded in. A `StatefulSet` running a database image is a `database`.
  `replicas` is its `count`. A `CronJob` or `Job` is a `job`.
- An `Ingress`, a Gateway API `HTTPRoute` or an ingress controller is a `gateway`; its rules
  say which service each path or host goes to.
- **Boundaries**: the cluster is a `cluster`; each `namespace` with parts in it is a `namespace`.
- **Links**: the env of each container (`env`, `envFrom` a ConfigMap) names the services and
  databases it calls (`http://payments.payments.svc:8080` is the payments Service in the payments
  namespace). A `NetworkPolicy` says who may call whom: use it to confirm links, not as one.
- **Helm**: read `Chart.yaml`, `values.yaml` and the templates. Values decide what's on
  (`postgresql.enabled: true` adds a database from a dependency chart). Don't render the chart.
- **Never read** a `Secret`'s `data`: take its name only. `scan` lists them.

## Serverless and platform configs

- `serverless.yml`: each function is a part (a family of alike ones is one part with `count`),
  its `events` are links in (`http`, `sqs`, `schedule`, `s3`), and `resources` holds the rest
  as CloudFormation.
- `fly.toml`, `render.yaml`, `vercel.json`, `netlify.toml`, `Procfile`, `app.json`,
  `railway.toml`, `wrangler.toml`, `firebase.json`, `app.yaml`: each process, service or
  function they declare is a part, on that platform. One `cloud` boundary named after the platform
  is usually all the boundaries such a system needs. `wrangler.toml`'s bindings (`kv_namespaces`,
  `r2_buckets`, `d1_databases`, `queues`) are parts with Cloudflare icons and links from the
  Worker.

## The code and its dependencies

- `scan` lists what each manifest's dependencies talk to (PostgreSQL from `pg`, Stripe from
  `stripe`). Each is a lead, not a fact: confirm it where the code creates the client and calls it,
  and note those lines for the link's `ref`.
- Calls to outside services by URL (`fetch`, `requests`, an HTTP client with a base URL) are
  links to `external` parts: name the service, not the URL.
- Env names (`DATABASE_URL`, `PAYMENTS_API_URL`, `ORDERS_QUEUE_URL`) tell what a service connects
  to. `scan` gives them from env files without their values; examples (`.env.example`) can be
  opened, real env files never.
- A monorepo: each app or service folder with its own manifest or Dockerfile is usually a part.

## CI and deploys

CI says what gets deployed where (`terraform apply` in `infra/`, `kubectl apply -f k8s/`,
`fly deploy`), which helps find the production setup. The CI system itself isn't part of the
running system, even when the infrastructure defines it (CodePipeline, CodeBuild, CodeDeploy,
Cloud Build triggers): leave it out, in `skipped`, and offer it. When the user asks for the
delivery pipeline, draw it on its own: the repository, each build and deploy step, the registry,
and where each deploy lands.

## A written description, or a doc

Take each thing that runs or keeps data as a part, each "X calls Y", "X sends Y to Z", "X reads
from Y" as a link, and each "in our AWS account", "inside the cluster", "on-premises" as a
boundary. Give each part a `ref` with the doc's path when there is one, without lines. Don't add
what the description doesn't say: ask about a gap only if the diagram depends on it.
