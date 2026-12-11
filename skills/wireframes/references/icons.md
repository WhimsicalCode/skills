# Icon Reference

## Icon Name Format

Icons are referenced by their kebab-case name: `aws-lambda`, `database`, `globe`, `user`.

Use icons in:

- **Flowchart nodes**: `{"id": "svc", "label": "Lambda", "icon": "aws-lambda"}`
- **`edit_board` add op**: `{"op": "add", "type": "icon", "icon_name": "aws-lambda"}`
- **Wireframe w-icon**: `{"element": "w-icon", "icon-name": "search"}`

## Look up icons

`how_to({domain:{type:"icon",query:"database"}})` returns ranked icon names and aliases. Search by name or by meaning (`gear`, `trash`, `dismiss`); many results carry `looks_like`, a short description of the glyph, to tell similar icons apart. Omit `query` for common icons.

To look up several icons in one call, pass `queries` instead of `query`: `how_to({domain:{type:"icon",queries:["database","aws-s3","cloud"]}})`, 1–10 non-blank strings. Past 10 (up to 100), the first 10 are looked up and the reply's `warnings` says which items to ask for again. The reply is `{domain:"icon",groups:[{domain:"icon",query,results,total},...]}`: one group per query, in the order given, duplicates and queries with no results included. Each group is what a single `query` lookup returns.

## AWS Aliases

Short aliases auto-resolve to canonical names:

| Alias             | Canonical Name                       |
| ----------------- | ------------------------------------ |
| `aws-s3`          | `amazon-simple-storage-service`      |
| `aws-ec2`         | `amazon-ec2`                         |
| `aws-rds`         | `amazon-rds`                         |
| `aws-dynamodb`    | `amazon-dynamodb`                    |
| `aws-sqs`         | `amazon-simple-queue-service`        |
| `aws-sns`         | `amazon-simple-notification-service` |
| `aws-ecs`         | `amazon-elastic-container-service`   |
| `aws-eks`         | `amazon-elastic-kubernetes-service`  |
| `aws-cloudfront`  | `amazon-cloudfront`                  |
| `aws-cloudwatch`  | `amazon-cloudwatch`                  |
| `aws-route-53`    | `amazon-route-53`                    |
| `aws-api-gateway` | `amazon-api-gateway`                 |
| `aws-elasticache` | `amazon-elasticache`                 |
| `aws-cognito`     | `amazon-cognito`                     |
| `aws-aurora`      | `amazon-aurora`                      |
| `aws-athena`      | `amazon-athena`                      |
| `aws-kinesis`     | `amazon-kinesis`                     |
| `aws-eventbridge` | `amazon-eventbridge`                 |
| `aws-documentdb`  | `amazon-documentdb`                  |
| `aws-efs`         | `amazon-efs`                         |
| `aws-ecr`         | `amazon-elastic-container-registry`  |
| `aws-connect`     | `amazon-connect`                     |

## Common Generic Icons

`user`, `group`, `database`, `server`, `globe`, `lock`, `email`, `phone`, `search`, `settings`

## Fuzzy Search

Icon names are fuzzy-matched. If you use a close but not exact name, it auto-corrects to the nearest match: spaces or underscores for hyphens always do, and a catalog name's words in another order or number (`dumbbell` for `dumbbells`, `run-shoes` for `shoe-run`) do when no other icon matches the name better. For everyday words (`run`, `browser`), cloud vendors' architecture icons (`azure-`, `aws-`, `amazon-`, `gcp-`, `cloudflare-`, `kubernetes-`) rank below plain icons; name the vendor to get one. The response will note any corrections made. Mind-map icon names on creation and in `edit_mindmap` aren't corrected: use an exact name or alias.

## Tips

- 5000+ icons available including AWS, Azure, GCP, Kubernetes, Cloudflare, and generic categories
- Kubernetes icons are named `kubernetes-*` after the resource or component: `kubernetes-pod`, `kubernetes-deployment`, `kubernetes-config-map`, `kubernetes-api-server`
- Cloudflare icons are named `cloudflare-*` after the product: `cloudflare-workers`, `cloudflare-r2`, `cloudflare-waf`, `cloudflare-tunnel`, `cloudflare-one`
- AWS icons use `amazon-*` canonical names: use `aws-*` aliases for convenience
- Icons in flowchart nodes override the shape: the node renders as an icon with a label below
- For wireframe `w-icon` elements, always set `icon-name` (not `text`)
- An alias is stored as the icon it names. A name that matches no icon is refused.
