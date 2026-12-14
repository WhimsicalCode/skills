# Acme Shop

A fictional online shop, written to show what the Architecture Diagram skill draws. Nothing here
runs: it's the shape of a real repository, small enough to read in a minute.

- `web/`: the storefront, a Next.js app served through CloudFront.
- `services/api/`: the Orders API, Node.js on ECS, behind a load balancer.
- `services/worker/`: the fulfilment worker, Python on ECS, fed by an SQS queue.
- `infra/`: the production setup on AWS, in Terraform.
- `docker-compose.yml`: the same services, for running on a laptop.
