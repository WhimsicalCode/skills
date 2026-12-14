# architecture.json

`architecture.json` is your reading of a system: the boundaries things run in, the parts that run
or keep data, and the links between them. The diagram is drawn from it, so whatever the source,
the rest of the run is the same. `archdiagram.py check` checks it and fails with every problem it
finds, each with what to do.

```json
{
  "title": "Acme Shop",
  "source": {"kind": "repo", "path": "acme-shop", "commit": "4f2a9c1",
             "files": ["infra/main.tf", "infra/data.tf", "services/api/src/server.ts"]},
  "boundaries": [
    {"id": "aws", "label": "AWS, eu-west-1", "kind": "cloud"},
    {"id": "vpc", "label": "VPC acme-prod", "kind": "network", "in": "aws"},
    {"id": "private", "label": "Private subnets", "kind": "subnet", "in": "vpc"}
  ],
  "parts": [
    {"id": "customer", "label": "Customer", "kind": "person"},
    {"id": "alb", "label": "Load balancer", "kind": "gateway", "icon": "aws-elastic-load-balancing",
     "in": "vpc", "ref": {"file": "infra/edge.tf", "lines": [25, 29]}},
    {"id": "api", "label": "Orders API", "kind": "service", "tech": "Node.js on ECS", "icon": "aws-ecs",
     "in": "private", "count": 3, "ref": {"file": "infra/services.tf", "lines": [6, 21]}},
    {"id": "db", "label": "Orders database", "kind": "database", "tech": "Postgres on RDS",
     "icon": "aws-rds", "in": "private", "ref": {"file": "infra/data.tf", "lines": [2, 9]}},
    {"id": "queue", "label": "Orders queue", "kind": "queue", "tech": "SQS", "icon": "aws-sqs", "in": "aws"},
    {"id": "pay", "label": "Globex Pay", "kind": "external", "tech": "payments API"}
  ],
  "links": [
    {"from": "customer", "to": "alb", "label": "orders", "protocol": "HTTPS", "main": true},
    {"from": "alb", "to": "api", "protocol": "HTTP", "main": true},
    {"from": "api", "to": "db", "label": "orders", "protocol": "SQL", "main": true,
     "ref": {"file": "services/api/src/server.ts", "lines": 14}},
    {"from": "api", "to": "queue", "label": "order placed", "async": true},
    {"from": "api", "to": "pay", "label": "charges", "protocol": "HTTPS"}
  ],
  "skipped": [
    {"what": "IAM roles and security groups", "why": "access rules, not parts that run"}
  ]
}
```

## Fields

- **title**: the system's name. The board is `<title> architecture`.
- **source**: where it comes from. All of it is optional, but give what you know:
  - `kind`: `repo`, `folder`, `doc`, `mermaid` or `description`. For `repo` and `folder`, `check`
    asks for a `ref` on each part.
  - `path`: the repository or folder you read, as the user knows it.
  - `commit`: the short hash from `git rev-parse --short HEAD`, in a git repository.
  - `url`: a link to the repository or doc, if the user gave one.
  - `files`: the paths of the files you read, from the folder you were started in. The text above
    the chart names the first few.
- **boundaries**: where parts run. Each has:
  - `id`: a short name, letters, digits, `_` and `-` (`prod_vpc`).
  - `label`: what it is, as a reader would say it: "AWS account: production", "VPC acme-prod",
    "Private subnets", "EKS cluster", "Namespace payments". At most 60 characters.
  - `kind`: one of the kinds below. It sets the boundary's colour.
  - `in`: the boundary it's inside, if any: a subnet is `in` its VPC, a VPC `in` its account.
  - `collapsed`: `true` to draw it as one box with how many parts it holds, for an overview.
    `build --focus <id>` draws it in full.
- **parts**: everything that runs or keeps data, each once:
  - `id`: a short name, letters, digits, `_` and `-` (`orders_api`). Links use it.
  - `label`: its name, as the team says it. At most 40 characters, and 2 lines (`\n`).
  - `kind`: one of the kinds below. It sets the part's shape and colour when it has no icon.
  - `tech`: what it is or runs on, in a few words: "Node.js on ECS", "Postgres 16 on RDS",
    "Redis", "payments API". At most 40 characters. It shows under the label.
  - `icon`: a Whimsical icon name, for a service its provider runs, and for your code when a
    managed service runs it, like Lambda, Fargate or Cloud Run (see "Icons" below). Leave it out
    for your code in a container you run yourself, a self-hosted database, and outside services.
  - `in`: the innermost boundary it runs in. Leave it out for people and outside services.
  - `count`: how many alike it stands for, 2 or more: replicas, or a family of functions or
    workers. It shows as `×3` after the label.
  - `ref`: `{"file", "lines"}`, where it's defined: `lines` is a line or `[first, last]`. A
    folder is fine as a `file` for a part defined by a whole folder (a Helm chart).
- **links**: the arrows, `from` one part `to` another, in the direction requests are made:
  - `label`: what flows, in a few words: "orders", "order placed", "invoice PDFs", "sessions".
    At most 40 characters.
  - `protocol`: how, when it matters: `HTTPS`, `SQL`, `gRPC`, `AMQP`, `WebSocket`, `S3 API`.
  - `async`: `true` when nobody waits for it: a message, an event, a job on a queue. Drawn dashed.
  - `both`: `true` for a link where both sides start talking, like replication or a WebSocket.
  - `main`: `true` on each link of the system's main request path, from the person who starts it
    to where it ends. At most one main link into and one out of each part.
  - `ref`: where the link is made in the code or config, like a part's.
- **skipped**: what you left out on purpose, `{what, why}`, with an optional `ref`: IAM, security
  groups, DNS, monitoring, CI, the local docker-compose setup. The report lists them.

## Kinds of part

| Kind | For | Drawn without an icon as |
| --- | --- | --- |
| `person` | who uses or runs the system: customers, staff, admins | a person's icon |
| `client` | an app that runs on the user's device: web front end, mobile or desktop app, CLI | purple box |
| `gateway` | what requests come in through: CDN, load balancer, API gateway, ingress, reverse proxy | purple hexagon |
| `service` | your code that runs: an API, a web server, a worker, a function | blue box |
| `job` | your code that runs on a schedule or once: a cron job, a batch, a migration | dashed blue box |
| `queue` | queues, topics, streams and event buses | orange pill |
| `database` | databases and search indexes | green cylinder |
| `cache` | caches and session stores | yellow cylinder |
| `storage` | files: buckets, volumes, file shares | grey cylinder |
| `external` | a service outside the system: a SaaS API, a payment provider, an identity provider | dashed grey box |

A part with an `icon` is drawn as that icon, its label under it, whatever its kind; the kind still
counts for `--context`, where everything but `person` and `external` folds into the system's box.

## Kinds of boundary

| Kind | For | Colour |
| --- | --- | --- |
| `cloud` | a cloud account, project or subscription | orange |
| `region` | a region or data centre | grey |
| `network` | a VPC, a VNet, a Docker network | green |
| `subnet` | a subnet, or a tier of them (public, private) | blue |
| `cluster` | a Kubernetes, ECS or Nomad cluster | purple |
| `namespace` | a Kubernetes namespace | blue |
| `host` | a machine, or a docker-compose project on one | grey |
| `system` | a software system's own boundary, as in C4, around parts of several kinds | grey |
| `zone` | a trust or network zone: DMZ, on-premises, partner network | yellow |

Use boundaries only where the files say things run. A system on one platform with no networks
defined (a few services on Fly.io or Heroku) needs at most one: the platform.

## Icons

Whimsical has its own icons for AWS, Google Cloud, Azure, Cloudflare and Kubernetes. Give a part
one only when the provider runs it for you: a database on RDS, a queue on SQS, your API on
Fargate or Cloud Run, your functions on Lambda or Workers. These work as they are; `check` asks you to look up any
other with the Whimsical MCP's icon lookup, because Whimsical refuses the whole chart if one name
is unknown.

- **AWS**: `aws-lambda`, `aws-ecs`, `aws-fargate`, `aws-eks`, `aws-ec2`, `aws-app-runner`,
  `aws-elastic-beanstalk`, `aws-batch`, `aws-step-functions`, `aws-api-gateway`, `aws-appsync`,
  `aws-cloudfront`, `aws-elastic-load-balancing`, `aws-route-53`, `aws-waf`, `aws-rds`,
  `aws-aurora`, `aws-dynamodb`, `aws-documentdb`, `aws-elasticache`, `amazon-memorydb`,
  `amazon-opensearch-service`, `amazon-redshift`, `amazon-neptune`, `amazon-timestream`, `aws-s3`,
  `aws-efs`, `amazon-elastic-block-store`, `aws-sqs`, `aws-sns`, `aws-eventbridge`, `aws-kinesis`,
  `amazon-managed-streaming-for-apache-kafka`, `amazon-mq`, `amazon-simple-email-service`,
  `aws-cognito`, `aws-secrets-manager`, `aws-key-management-service`, `aws-cloudwatch`,
  `aws-ecr`, `aws-glue`, `aws-athena`, `amazon-sagemaker`, `amazon-bedrock`, `aws-amplify`.
- **Google Cloud**: `gcp-cloud-run`, `gcp-cloud-functions`, `gcp-app-engine`,
  `gcp-compute-engine`, `gcp-google-kubernetes-engine`, `gcp-cloud-load-balancing`,
  `gcp-cloud-cdn`, `gcp-cloud-api-gateway`, `gcp-cloud-armor`, `gcp-cloud-dns`, `gcp-cloud-sql`,
  `gcp-cloud-spanner`, `gcp-firestore`, `gcp-bigtable`, `gcp-bigquery`, `gcp-memorystore`,
  `gcp-cloud-storage`, `gcp-pubsub`, `gcp-cloud-tasks`, `gcp-cloud-scheduler`, `gcp-dataflow`,
  `gcp-secret-manager`, `gcp-artifact-registry`.
- **Azure**: `azure-app-services`, `azure-function-apps`, `azure-container-instances`,
  `azure-kubernetes-services`, `azure-virtual-machine`, `azure-static-apps`,
  `azure-front-door-and-cdn-profiles`, `azure-application-gateways`, `azure-load-balancers`,
  `azure-api-management-services`, `azure-sql-database`, `azure-database-postgresql-server`,
  `azure-database-mysql-server`, `azure-cosmos-db`, `azure-cache-redis`, `azure-storage-accounts`,
  `azure-blob-block`, `azure-storage-queue`, `azure-service-bus`, `azure-event-hubs`,
  `azure-event-grid-topics`, `azure-key-vaults`, `azure-openai`, `azure-monitor`,
  `azure-container-registries`.
- **Cloudflare**: `cloudflare-workers`, `cloudflare-pages`, `cloudflare-r2`, `cloudflare-d1`,
  `cloudflare-kv`, `cloudflare-durable-objects`, `cloudflare-queues`, `cloudflare-hyperdrive`,
  `cloudflare-workers-ai`, `cloudflare-cache`, `cloudflare-waf`, `cloudflare-dns`,
  `cloudflare-load-balancing`, `cloudflare-tunnel`, `cloudflare-access`, `cloudflare-images`,
  `cloudflare-stream`.
- **Kubernetes**, for what the cluster itself provides: `kubernetes-ingress`,
  `kubernetes-cron-job`, `kubernetes-job`, `kubernetes-stateful-set`,
  `kubernetes-persistent-volume`. Your own Deployments are `service` parts without an icon, so the
  diagram is about what they do, not how Kubernetes runs them.

## The checks

`archdiagram.py check architecture.json` fails on:

- a field it doesn't know, an id used twice, or a kind not in the tables;
- a label, tech, link label or protocol that's empty or too long;
- a part `in` a boundary that isn't there, a boundary in itself, or a boundary with no part in it;
- a link to a part that isn't there, to a boundary (link the part inside it), or to itself, and
  the same link twice;
- a part with more than one main link in or out;
- anything that looks like a secret: a private key, a JWT, a bearer token, an API key, a
  connection string with a password, a password or token written out;
- more than 80 parts.

It warns about:

- parts nothing links to;
- people and outside services put inside a boundary;
- for a repository, parts without a `ref`, and files in `source.files` it can't find;
- labels that read like code or a template (`${...}`, `==`), and words in a part's label too long
  to fit across its box (`recommendationservice`), which break mid-word;
- what might be private on a shared board: email addresses, what looks like a cloud account
  number, IP addresses and ranges, long random strings;
- more than 30 parts, more than 60 links, or no `main` path with more than 6 links.

It also lists the icons outside the list above, to look up before you build.
