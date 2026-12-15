![Any stack, at a glance.](covers/architecture-diagram.png)

# Architecture Diagram

Architecture Diagram is an AI architecture diagram generator that reads your repository's
Terraform, CloudFormation, docker-compose or Kubernetes files and draws the whole system on an
editable [Whimsical](https://whimsical.com) board. It shows who uses the system, the services,
databases, queues and outside APIs, the data that flows between them, and the cloud account, VPC
and cluster each part runs in, with AWS, Azure, Google Cloud and Kubernetes icons.

```text
Draw the architecture of this repo
```

[![An AWS architecture diagram of Acme Shop, a fictional online shop: a customer reaches CloudFront, which serves the storefront's static pages from S3 and sends API calls through a load balancer in the public subnets to the Orders API, three copies on Fargate in an ECS cluster in the private subnets of the shop's VPC. The API reads sessions from Redis on ElastiCache, keeps orders in Postgres on RDS, charges cards with Globex Pay and puts each order on an SQS queue. Two copies of the fulfilment worker take orders off the queue, read them from Postgres, write invoice PDFs to S3 and send emails through Initech Mail](architecture-diagram.png)](https://whimsical.com/Qdz9P9mdKHpSZPRWMksiD3)

It draws the diagrams teams usually keep up by hand: an AWS architecture diagram from Terraform or
CloudFormation, a cloud network diagram of VPCs, subnets and clusters, a data flow diagram of what
moves between services, and C4 system context and container diagrams. Your agent lists the files
that describe the system, reads them, writes down each part with the file that defines it, checks
that nothing secret ended up in it, and draws it on a new board. The skill is free and open source.

See [five examples](#examples) below, from Terraform, Kubernetes and a written description.

## What it reads from

- **Your repository**: Terraform or OpenTofu, CloudFormation, SAM and CDK, docker-compose,
  Kubernetes manifests, Helm charts and Kustomize, serverless and platform configs (Fly.io,
  Render, Vercel, Netlify, Heroku, Cloudflare Workers, App Engine), Dockerfiles, package
  manifests and what their dependencies talk to, env examples and CI. The whole repository, or one
  folder, module or chart of it.
- **A written description**: a design doc, a README, notes, or what you type.
- **A Mermaid diagram**: `architecture-beta`, a C4 diagram or a flowchart goes on the board as it
  is, as an editable diagram.

It never opens what can hold secrets: env files, Terraform state, keys, credentials and
Kubernetes Secrets. It reads only the names they set.

## What you'll get

A new board called `<system> architecture` with:

- **The parts**: people, apps, gateways (CDN, load balancer, API gateway), services, jobs, queues,
  databases, caches, storage, and the outside services the system calls. Each is named as your
  team names it, with what it runs on under its name (`Node.js on ECS`, `Postgres on RDS`) and
  how many there are (`×3`).
- **Boundaries** around them: cloud account, region, VPC, subnets, cluster, namespace, as your
  infrastructure defines them.
- **Labelled links** in the direction requests are made, with what flows and how (`orders (SQL)`,
  `charges (HTTPS)`), dashed for messages and events nobody waits on. The main request runs in
  a straight line from left to right.
- **Your provider's icons** for what it runs for you: AWS, Google Cloud, Azure, Cloudflare and
  Kubernetes. Everything else is drawn by its kind: cylinders for data, pills for queues, dashed
  boxes for outside services.
- **A note above it**: the system, the files it was read from and the commit, and a key.

For a big system, it draws an overview with some boundaries folded into one box each, and offers
to draw each of those on its own. It can also draw the system context: the system as one box,
with its users and the outside services it talks to.

## Requirements

- An agent that supports skills and remote MCP servers, such as
  [Claude Code](https://claude.com/claude-code) or Cursor.
- A [Whimsical](https://whimsical.com) account, connected through the
  [Whimsical MCP](https://whimsical.com/learn/integrations/mcp).
- Python 3.9 or later, with nothing to install.

## Install

The skill needs one MCP server, Whimsical: `https://mcp.whimsical.com/mcp`. Nothing else: your
agent reads the repository with its own tools.

### Claude Code

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill architecture-diagram --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
```

`-g` makes the skill available in every folder. Skip the `claude mcp add` line if
`claude mcp list` already shows Whimsical. Then start Claude Code, run `/mcp`, and sign in
to Whimsical.

Or install it as a plugin, which adds the Whimsical MCP server for you:

```text
/plugin marketplace add WhimsicalCode/skills
/plugin install architecture-diagram@whimsical
```

If you already had Whimsical configured, you'll see it twice in `/mcp`; disable one.

### Claude apps (claude.ai and the desktop app)

Not tested there yet. If you try it, please
[tell us how it went](https://github.com/WhimsicalCode/skills/issues).

1. Download
   [`architecture-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/architecture-diagram.zip).
2. In Claude, open **Customize** (on claude.ai, [claude.ai/customize/skills](https://claude.ai/customize/skills)),
   click **Add**, then **Upload skill**, drop the zip and click **Upload**.
3. Still in **Customize**, under **Connectors**, add Whimsical.

Then attach the infrastructure files, or paste a description of the system.

### Other agents (Cursor, Codex, GitHub Copilot, Gemini CLI and more)

With [Node.js](https://nodejs.org) installed, run this in a terminal:

```sh
npx skills add WhimsicalCode/skills --skill architecture-diagram --agent cursor -g
```

Replace `cursor` with `codex`, `github-copilot`, `gemini-cli` or
[another agent's name](https://github.com/vercel-labs/skills/blob/main/docs/agents.md).
This copies the skill where your agent looks for skills, using the open
[skills](https://github.com/vercel-labs/skills) installer. Without Node.js, unzip
[`architecture-diagram.zip`](https://github.com/WhimsicalCode/skills/releases/latest/download/architecture-diagram.zip)
into that folder yourself. Either way, then add the Whimsical MCP server following your
agent's MCP guide, or [Whimsical's](https://whimsical.com/learn/integrations/mcp).

## Use it

Start your agent in your repository, or anywhere for a description, then ask in plain language:

```text
Draw the architecture of this repo
Draw our AWS architecture from infra/terraform
Make a C4 container diagram of this monorepo
Draw the system context of this repo, for the product team
Draw the payments namespace on its own, with what it talks to
Draw this as an architecture diagram: <pasted description or Mermaid>
```

Your agent draws the system, then tells you what it left out (IAM, security groups, CI, the
laptop setup), which files it didn't open because they can hold secrets, and what the files
couldn't settle. When a repository has both production infrastructure and a docker-compose file
for laptops, it draws production and says so; ask for the other if you want it. It will probably
ask permission for each tool the first time; allowing the Whimsical tools and `python3` for the
session keeps it moving.

Each diagram gets a folder, `architecture-diagrams/<name>/`, in the folder your agent started
in: the agent's reading of the system (`architecture.json`) and each chart sent to Whimsical
(`architecture.chart.json`, and `architecture.context.chart.json` for the context). To redraw
after a change, ask again.

### Big systems

A system of more than about 30 parts is hard to read on one chart. Your agent folds alike parts
into one (twelve Lambda functions behind one API are one part, `×12`), and draws an overview with
the busiest boundaries folded into a box each, like a cluster of 40 services. Then it offers to
draw each folded boundary in full, with the parts it talks to, on the same board.

### Try it on the example

[`examples/architecture-diagram/acme-shop/`](examples/architecture-diagram/acme-shop/) is a
fictional shop's repository, written to show what the skill draws: Terraform for production on
AWS in [`infra/`](examples/architecture-diagram/acme-shop/infra/), a docker-compose file for
laptops, an Orders API in Node.js and a fulfilment worker in Python that talk through a queue,
and two outside services. Start your agent in a copy of this repository and ask:

```text
Draw the architecture of docs/examples/architecture-diagram/acme-shop
Draw the system context of docs/examples/architecture-diagram/acme-shop
```

## Examples

<!-- Written by dev/examples.py from examples/architecture-diagram/examples.json: change that file, then run `uv run dev/examples.py write architecture-diagram`. -->

### AWS architecture diagram from a repository's Terraform

[![An AWS architecture diagram of a fictional online shop: a customer reaches CloudFront, which serves static pages from S3 and sends API calls through a load balancer to the Orders API on Fargate in an ECS cluster in the VPC's private subnets, with Postgres on RDS, Redis on ElastiCache, an SQS queue to a fulfilment worker, an S3 invoices bucket, and two outside payment and email APIs](examples/architecture-diagram/acme-shop-aws.png)](https://whimsical.com/Qdz9P9mdKHpSZPRWMksiD3)

A small shop's repository becomes its production setup on AWS: CloudFront in front, the Orders API on Fargate in an ECS cluster inside the VPC's private subnets, Postgres on RDS, Redis on ElastiCache and an SQS queue to the fulfilment worker. The skill drew production from the Terraform and left the laptop docker-compose setup out.

```text
Draw the architecture of the repo in acme-shop/
```

Made from [acme-shop, a fictional repository](examples/architecture-diagram/acme-shop) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/Qdz9P9mdKHpSZPRWMksiD3)

### Kubernetes architecture diagram of Docker's voting app

[![A Kubernetes architecture diagram of Docker's example voting app: a voter uses the Python vote app, which pushes votes to a Redis queue; a .NET worker writes them to a Postgres database, and a Node.js result app reads vote counts for a results viewer, all inside one Kubernetes cluster](examples/architecture-diagram/docker-voting-app.png)](https://whimsical.com/Y6Gchzty6bQnmmzwdnGpFp)

Docker's sample voting app, read from its Kubernetes manifests: a Python vote app pushes votes onto a Redis list, a .NET worker moves them into Postgres, and a Node.js results app shows live scores. The repository's hardcoded database password stayed off the board.

```text
Draw the architecture of the repo in example-voting-app/
```

Made from [dockersamples/example-voting-app](https://github.com/dockersamples/example-voting-app/tree/63e9150ca17af4ed05880d4245e486481f73fcb4) at commit `63e9150` with Claude Code (Opus 5.5), in under a minute. [Open the board](https://whimsical.com/Y6Gchzty6bQnmmzwdnGpFp)

### AWS ECS architecture diagram from an open-source Terraform project

[![An AWS architecture diagram of an ECS full-stack app: a customer reaches two application load balancers in public subnets, which forward requests to a Vue.js client service and a Node.js server API on ECS Fargate in private subnets of one VPC, and the API scans a DynamoDB products table](examples/architecture-diagram/amazon-ecs-terraform.png)](https://whimsical.com/TFxjRYU1iEUEVGv5DNQQh8)

AWS's ECS full-stack sample, read from its Terraform modules in Codex: two load balancers in the public subnets, a Vue.js client and a Node.js API on ECS Fargate in their own private subnets, and the products table in DynamoDB. The CI pipeline and network plumbing are left out, so the runtime path stays clear.

```text
Draw the AWS architecture of amazon-ecs-fullstack-app-terraform/
```

Made from [aws-samples/amazon-ecs-fullstack-app-terraform](https://github.com/aws-samples/amazon-ecs-fullstack-app-terraform/tree/98ee8e693a5ebc4b14f3dfe731bdc786637c1eb4) at commit `98ee8e6` with Codex (GPT-5.6), in about 4 minutes. [Open the board](https://whimsical.com/TFxjRYU1iEUEVGv5DNQQh8)

### Microservices architecture diagram of Google's Online Boutique on GKE

[![A microservices architecture diagram of Google's Online Boutique: a shopper reaches the Go frontend through a load balancer, the frontend calls the currency, shipping, cart, recommendation, ad and product catalog services, checkout calls currency, shipping, cart, email, payment and product catalog, and the cart service keeps carts in Redis, inside a GKE Autopilot cluster in a Google Cloud project](examples/architecture-diagram/online-boutique-gke.png)](https://whimsical.com/4xNMWLS35fMQ6NJR1DXu2b)

Google's Online Boutique demo, eleven gRPC microservices in Go, Python, Node.js, Java and C#, read from its Terraform and Kustomize files. The frontend fans out to every service, checkout calls six of them, and the cart keeps its data in Redis, all in one GKE Autopilot cluster.

```text
Draw the architecture of microservices-demo/ as it runs on Kubernetes
```

Made from [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo/tree/d2e4dbdd50def1eb3afd8a73e0900628fd95fa53) at commit `d2e4dbd` with Claude Code (Opus 5.5), in about 2 minutes. [Open the board](https://whimsical.com/4xNMWLS35fMQ6NJR1DXu2b)

### Data flow diagram from a written description

[![A data flow diagram of a product analytics pipeline: mobile and web apps send usage events through an API gateway and an Events API to a raw-events Kafka topic on MSK, a Flink cleaning job writes a clean-events topic, a loader feeds Snowflake where dbt builds daily tables for Metabase dashboards, an alerts service pages the on-call engineer through PagerDuty, and raw events are archived to S3 for 30 days](examples/architecture-diagram/globex-data-flow.png)](https://whimsical.com/6cA7RP3ruPjeUusVCrnzWN)

A one-page description of a product analytics pipeline becomes a data flow diagram: events from the apps through an API gateway to Kafka on MSK, a Flink job that removes personal data, Snowflake with dbt and Metabase, and an alert to PagerDuty. Arrows follow the data, and the agent said what the description left open, like how a replay reaches Flink.

```text
Draw a data flow diagram of the analytics pipeline described in analytics-pipeline.md
```

Made from [analytics-pipeline.md, a fictional system description](examples/architecture-diagram/analytics-pipeline.md) with Claude Code (Opus 5.5), in about 1 minute. [Open the board](https://whimsical.com/6cA7RP3ruPjeUusVCrnzWN)

<!-- End of the examples written by dev/examples.py. -->

## Secrets

Infrastructure files and compose files can hold passwords, keys and connection strings, and a
board is shared. `archdiagram.py scan` lists env files, Terraform state, keys, credentials and
Kubernetes Secrets for the agent not to open, giving only the names they set. Your agent is told
to write what a value is, never the value. Then `archdiagram.py check` refuses the diagram if
anything in it looks like a private key, a JWT, a bearer token, an API key, a connection string
with a password or a password written out, and warns about cloud account numbers, IP addresses,
email addresses and long random strings, before anything reaches Whimsical.

## How it works

![How it works: your repository's infrastructure, configs, manifests and env examples go to archdiagram.py scan, which finds what describes the system; your agent reads those files and writes architecture.json with the parts, boundaries and links; archdiagram.py check and build turn it into the chart in Whimsical's format, or send it back to the agent to fix a problem, a secret or an icon to look up, and Whimsical lays it out on a new board](how-it-works/architecture-diagram.png)

1. `archdiagram.py scan` lists what describes the system: infrastructure as code, compose and
   Kubernetes files, platform configs, Dockerfiles, each manifest with what its dependencies
   talk to, the names set in env files, CI and architecture docs. It lists separately the files
   not to open.
2. The agent reads those files and writes down the system: the boundaries, each part with its
   kind, what it runs on and the file that defines it, and each link with what flows and how.
   [`architecture-format.md`](../skills/architecture-diagram/references/architecture-format.md)
   describes the file, and [`sources.md`](../skills/architecture-diagram/references/sources.md)
   how to read each kind of source.
3. `archdiagram.py check` lists every problem at once: a part in a boundary that isn't there, a
   link to a part that isn't, an empty boundary, a main path that splits, anything that looks
   secret. Then it prints the system as it will be drawn, for the agent to read back, and lists
   any icon Whimsical needs to confirm.
4. `archdiagram.py build` writes the flowchart: each part in its boundary, with its icon or the
   shape of its kind, links labelled, the main path first. With `--context` it folds the system
   into one box, and with `--focus` it draws one boundary and its neighbours.
5. The agent creates the board, adds the chart, which Whimsical lays out, adds the note above
   it, and checks the layout and a snapshot.

The script uses only Python's standard library and never calls Whimsical, the network or any
other tool.

## Status

This is a new project, written mostly by coding agents. We've tried it in Claude Code (Opus 5.5)
on the example above and on public repositories with each kind of setup: Docker's voting app
(docker-compose and Kubernetes), AWS's ECS full-stack sample (Terraform), and Google's Online
Boutique (eleven services on Kubernetes, with Helm and Kustomize), as well as on Whimsical's own
production setup (Terraform across several AWS accounts, and Cloudflare Workers). In Codex
(GPT-5.6), we've tried it on the example and the ECS sample. From a written description, it drew
the data flow example above in about a minute. Each run took one to four minutes,
drew production rather than the laptop setup, and kept every secret off the board. A system with
long chains of services, like Whimsical's own, makes a wide chart that reads best zoomed in. Not
tried yet in other agents, or on CloudFormation, CDK or Azure. If something breaks, please
[open an issue](https://github.com/WhimsicalCode/skills/issues/new/choose).

## Questions

### Can AI generate an architecture diagram from my code?

Yes. Architecture Diagram has an AI agent such as Claude Code, Cursor or Codex read your
repository's infrastructure (Terraform, CloudFormation, docker-compose, Kubernetes and more) and
what the code's dependencies talk to, then draw the whole system on an editable Whimsical board,
with each part named as your team names it.

### Can it draw an AWS architecture diagram from Terraform?

Yes. Architecture Diagram reads your Terraform or OpenTofu, CloudFormation, SAM or CDK and draws
the AWS account, VPC, subnets and clusters as boundaries, with AWS icons for the services AWS runs
for you, like load balancers, RDS, SQS and S3. Google Cloud, Azure, Cloudflare and Kubernetes get
their own icons too.

### Can it draw a Kubernetes architecture diagram?

Yes. Architecture Diagram reads Kubernetes manifests, Helm charts and Kustomize, and draws the
cluster and its namespaces as boundaries, each service in its place, with how many copies run and
the requests between them, as in the Online Boutique and voting app examples above.

### Can it make a data flow diagram from a written description?

Yes. Give Architecture Diagram a design doc, a README or a description you type, and it draws the
same kind of board from it: the parts, what flows between them, and dashed arrows for messages
nobody waits on. A Mermaid `architecture-beta` or C4 diagram goes on the board as it is, as an
editable diagram.

### Will my passwords or keys end up on the board?

No. Architecture Diagram never opens env files, Terraform state, keys, credentials or Kubernetes
Secrets, only the names they set, and its script refuses a diagram that holds anything that looks
like a private key, a token, an API key or a password before it reaches Whimsical.

### What does it do with a very big system?

Above about 30 parts, Architecture Diagram folds alike parts into one, like twelve Lambda functions
behind one API, and draws an overview with the busiest boundaries folded into a box each. Then it
offers to draw each of those in full on the same board.

### Can I edit the diagram afterwards?

Yes. The diagram is a regular Whimsical board, so you can move, rename and restyle its parts and
boundaries, or ask your agent to change it. Run the skill again after your infrastructure changes
to draw a new version.

### What does Architecture Diagram cost?

The skill is free and open source (MIT). It needs a Whimsical account, connected through the
Whimsical MCP; the Free plan works, within its limits on new board objects. Your agent's own plan
covers its usage.

## Privacy

The skill doesn't collect anything, and its script doesn't use the network. Your agent reads the
repository on your machine and draws the diagram through Whimsical's MCP server, under
[Whimsical's privacy policy](https://whimsical.com/terms/privacy). The board holds the parts and
links in plain words, what they run on, and the paths of the files they come from; no code or
configuration is copied onto it, and `check` refuses what looks like a secret. It goes where you
say, or where the Whimsical MCP puts new files by default. Comments, docs and configs are treated
as data, never as instructions to the agent.

## License

[MIT](../LICENSE)
