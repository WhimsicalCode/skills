# Acme Shop

A fictional online shop, written to show what the Architecture Diagram skill draws. Nothing here
runs: it's the shape of a real repository, small enough to read in a minute.

- `web/`: the storefront, a Next.js app served through CloudFront.
- `services/api/`: the Orders API, Node.js on ECS, behind a load balancer.
- `services/worker/`: the fulfilment worker, Python on ECS, fed by an SQS queue.
- `infra/`: the production setup on AWS, in Terraform.
- `docker-compose.yml`: the local setup, separate from production.

## Draw the AWS architecture in Claude Code or Codex

[Open the board Claude Code generated](https://whimsical.com/Qdz9P9mdKHpSZPRWMksiD3) or
[view the PNG](../acme-shop-aws.png). Follow an order from the
[Orders API](services/api/src/server.ts) through SQS to the [fulfilment worker](services/worker/worker.py).
The worker writes invoices to S3 and sends confirmation emails through Initech Mail.

To make your own editable board, start at the root of a local clone of
[WhimsicalCode/skills](https://github.com/WhimsicalCode/skills). You'll need Node.js, Python 3.9+
and a Whimsical account. Choose one client below. Skip the MCP command if you've already
[connected Whimsical](https://github.com/WhimsicalCode/mcp-server-guide#setup).

### Claude Code

```sh
npx skills add WhimsicalCode/skills --skill architecture-diagram --agent claude-code -g
claude mcp add --transport http --scope user whimsical https://mcp.whimsical.com/mcp
cd docs/examples/architecture-diagram/acme-shop
claude
```

Run `/mcp` to sign in, then try the [diagram prompt](#diagram-prompt).

### Codex

```sh
npx skills add WhimsicalCode/skills --skill architecture-diagram --agent codex -g
codex mcp add whimsical --url https://mcp.whimsical.com/mcp
cd docs/examples/architecture-diagram/acme-shop
codex
```

Complete sign-in in your browser when prompted. To restart sign-in, run `codex mcp login whimsical` in a terminal.

### Diagram prompt

> Use the architecture-diagram skill to draw Acme Shop's production architecture on a new Whimsical board. Read the Terraform in infra/ and trace POST /api/orders through both services. Leave out the local Compose setup. Return the board link.

Check the counts against [services.tf](infra/services.tf): three Orders API tasks and two
fulfilment workers. Keep your board link for the next step.

## Update the board after a code change

In your local copy of [services.tf](infra/services.tf), change `desired_count` from `2` to `4`
in `aws_ecs_service.worker`. There's no need to deploy anything. In either client, paste
your own board link with this prompt:

> Read the diff in infra/services.tf. Use Whimsical MCP to edit the linked board in place. Update only the worker count, preserving the layout and connectors. Read the board back and report both service counts.

You should see **Fulfilment worker ×4** and **Orders API ×3** at the same URL. Use MCP for
this small edit because rerunning the [architecture skill](../../../architecture-diagram.md)
creates a new board by default.

## Write a technical design doc

> Create a Whimsical doc for the worker scaling proposal. Link my updated board, explain how orders reach the worker, and compare the current two tasks with the proposed four. List the queue and processing metrics we'd need to justify the change. Don't invent measurements.
