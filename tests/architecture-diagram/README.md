# Working on Architecture Diagram

For people changing the skill. What it does, and how to install and use it, is in its guide,
[docs/architecture-diagram.md](../../docs/architecture-diagram.md).

```text
skills/architecture-diagram/
  SKILL.md                    the workflow the agent follows
  references/
    architecture-format.md    architecture.json, the contract the agent writes a system in,
                              and the icons known to work
    sources.md                how to read each kind of source into it
  scripts/
    archdiagram.py            scan (and the files it says not to open), check (and the secrets
                              it refuses), build (and its views: --context, --focus)
docs/examples/architecture-diagram/
  acme-shop/                  the demo: a fictional shop's repository, with Terraform for AWS,
                              a docker-compose file for laptops and two services
tests/architecture-diagram/   tests for the script, offline
  fixtures/acme-shop.json     the demo, as an agent should read it
```

From the repository root:

```sh
uv run --group dev pytest tests/architecture-diagram
```

To see the demo as a board, build it from the demo's folder, then send `acme-shop.chart.json` as
the `data` of a Whimsical MCP `add_board_content` call, with `type: "flowchart"`, on a new board:

```sh
cd docs/examples/architecture-diagram/acme-shop
python3 ../../../../skills/architecture-diagram/scripts/archdiagram.py scan .
python3 ../../../../skills/architecture-diagram/scripts/archdiagram.py check ../../../../tests/architecture-diagram/fixtures/acme-shop.json
python3 ../../../../skills/architecture-diagram/scripts/archdiagram.py build ../../../../tests/architecture-diagram/fixtures/acme-shop.json --out /tmp/acme-shop.chart.json
```

To try the whole skill the way a user would, in a fresh folder with only the skill's MCP servers
connected, copy a repository in and ask for its architecture. `dev/try.py` copies a folder whole,
leaving out `node_modules`, virtual environments and `.terraform`:

```sh
uv run dev/try.py architecture-diagram --agent claude docs/examples/architecture-diagram/acme-shop \
  --prompt "Draw the architecture of the repo in acme-shop/"
```

It was tried on the demo, and on public repositories with each kind of setup: Docker's
[example-voting-app](https://github.com/dockersamples/example-voting-app) (docker-compose and
Kubernetes), AWS's
[amazon-ecs-fullstack-app-terraform](https://github.com/aws-samples/amazon-ecs-fullstack-app-terraform)
(Terraform on AWS) and Google's [microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo)
(eleven services on Kubernetes, with Helm and Kustomize). Clone one into an empty folder of its own
and pass that folder to `dev/try.py`.

**Icons.** Whimsical refuses a whole flowchart if one icon name is unknown, so `KNOWN_ICONS` in
`archdiagram.py` lists the names confirmed with the Whimsical MCP's icon lookup, and `check` asks
the agent to look up any other. `references/architecture-format.md` lists the same names by
provider. To add one, confirm it first: `how_to` with
`{"domain": {"type": "icon", "queries": ["<name>"]}}` should return it, or have it as an alias.

The script must keep running on Python 3.9. [CONTRIBUTING.md](../../CONTRIBUTING.md) covers the
rest.
