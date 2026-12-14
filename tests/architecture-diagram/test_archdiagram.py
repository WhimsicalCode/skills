import copy
import json

import archdiagram
import pytest
from conftest import DEMO, FIXTURES, demo, run_script, tiny


def check(arch, folder=DEMO):
    return archdiagram.check_architecture(arch, folder)


def problems_of(arch):
    return check(arch)[0]


def warnings_of(arch):
    return check(arch)[1]


def chart(arch, **options):
    problems, _, model = check(arch)
    assert problems == []
    view = {k: options.pop(k) for k in ("context", "focus") if k in options}
    drawn = archdiagram.view(model, **view)
    return archdiagram.build_chart(model, drawn, **options), model, drawn


def nodes_by_id(data):
    return {n["id"]: n for n in data["nodes"]}


# ---------------------------------------------------------------- the demo


def test_the_demo_checks_clean():
    problems, warnings, _ = check(demo())
    assert problems == [] and warnings == []


@pytest.mark.parametrize("ref, expected", [
    ({"file": "infra/edge.tf", "lines": 2}, 'resource "aws_cloudfront_distribution"'),
    ({"file": "infra/edge.tf", "lines": 25}, 'resource "aws_lb" "api"'),
    ({"file": "infra/services.tf", "lines": 6}, 'resource "aws_ecs_service" "api"'),
    ({"file": "infra/services.tf", "lines": 23}, 'resource "aws_ecs_service" "worker"'),
    ({"file": "infra/data.tf", "lines": 2}, 'resource "aws_db_instance" "orders"'),
    ({"file": "infra/data.tf", "lines": 11}, 'resource "aws_elasticache_cluster" "sessions"'),
    ({"file": "infra/data.tf", "lines": 18}, 'resource "aws_sqs_queue" "orders"'),
    ({"file": "infra/data.tf", "lines": 22}, 'resource "aws_s3_bucket" "invoices"'),
    ({"file": "services/api/src/server.ts", "lines": 13}, "sessions.get"),
    ({"file": "services/api/src/server.ts", "lines": 14}, "db.query"),
    ({"file": "services/api/src/server.ts", "lines": 15}, "GLOBEX_PAY_URL"),
    ({"file": "services/api/src/server.ts", "lines": 20}, "queue.send"),
    ({"file": "services/worker/worker.py", "lines": 16}, "cur.execute"),
    ({"file": "services/worker/worker.py", "lines": 18}, "s3.put_object"),
    ({"file": "services/worker/worker.py", "lines": 19}, "INITECH_MAIL_URL"),
    ({"file": "services/worker/worker.py", "lines": 24}, "receive_message"),
])
def test_the_demo_refs_point_at_what_they_say(ref, expected):
    assert expected in (DEMO / ref["file"]).read_text().splitlines()[ref["lines"] - 1]


def test_every_ref_with_lines_in_the_demo_is_one_of_those_checked():
    """A ref added to the fixture gets a line in the test above, so it can't drift from the files."""
    checked = {(r["file"], r["lines"]) for r in [
        {"file": "infra/edge.tf", "lines": 2}, {"file": "infra/edge.tf", "lines": 25},
        {"file": "infra/services.tf", "lines": 6}, {"file": "infra/services.tf", "lines": 23},
        {"file": "infra/data.tf", "lines": 2}, {"file": "infra/data.tf", "lines": 11},
        {"file": "infra/data.tf", "lines": 18}, {"file": "infra/data.tf", "lines": 22},
        {"file": "services/api/src/server.ts", "lines": 13}, {"file": "services/api/src/server.ts", "lines": 14},
        {"file": "services/api/src/server.ts", "lines": 15}, {"file": "services/api/src/server.ts", "lines": 20},
        {"file": "services/worker/worker.py", "lines": 16}, {"file": "services/worker/worker.py", "lines": 18},
        {"file": "services/worker/worker.py", "lines": 19}, {"file": "services/worker/worker.py", "lines": 24}]}
    arch = demo()
    starts = {(item["ref"]["file"], item["ref"]["lines"] if isinstance(item["ref"]["lines"], int)
               else item["ref"]["lines"][0])
              for item in arch["parts"] + arch["links"] if "ref" in item and "lines" in item["ref"]}
    unchecked = starts - checked - {("infra/edge.tf", 15), ("infra/edge.tf", 21), ("infra/edge.tf", 31)}
    assert unchecked == set()


def test_the_demo_chart():
    data, _, _ = chart(demo())
    nodes = nodes_by_id(data)
    assert len(nodes) == 13 and len(data["edges"]) == 13
    assert [g["id"] for g in data["groups"]] == ["aws", "vpc", "private"]
    groups = {g["id"]: set(g["nodes"]) for g in data["groups"]}
    assert groups["private"] == {"api", "worker", "db", "sessions"}
    assert groups["vpc"] == groups["private"] | {"alb"}
    assert groups["aws"] == groups["vpc"] | {"cdn", "site", "queue", "invoices"}
    assert nodes["api"] == {"id": "api", "label": "Orders API ×3\nNode.js on ECS", "icon": "aws-ecs"}
    assert nodes["customer"]["icon"] == "single-01"
    assert nodes["storefront"] == {"id": "storefront", "label": "Storefront\nNext.js, in the browser",
                                   "shape": "rect", "color": "purple"}
    assert nodes["pay"]["deco"] == "dashes"
    # People and clients first, outside services last.
    assert [n["id"] for n in data["nodes"]][:2] == ["customer", "storefront"]
    assert [n["id"] for n in data["nodes"]][-2:] == ["pay", "mail"]


def test_the_main_path_comes_first_in_order():
    data, _, _ = chart(demo())
    main = [(e["from"], e["to"]) for e in data["edges"] if e.get("main")]
    assert main == [("customer", "storefront"), ("storefront", "cdn"), ("cdn", "alb"), ("alb", "api"), ("api", "db")]
    assert [e.get("main", False) for e in data["edges"]][:5] == [True] * 5


def test_links_are_labelled_with_what_flows_and_how():
    data, _, _ = chart(demo())
    edges = {(e["from"], e["to"]): e for e in data["edges"]}
    assert edges[("api", "db")]["label"] == "orders (SQL)"
    assert edges[("alb", "api")]["label"] == "HTTP"
    assert edges[("worker", "mail")]["label"] == "confirmation emails (HTTPS)"
    assert edges[("api", "queue")]["style"] == "dotted-arrow"
    assert "style" not in edges[("api", "db")]


def test_a_long_label_puts_the_protocol_on_its_own_line():
    arch = tiny()
    arch["links"][1].update(label="orders, refunds and their lines", protocol="PostgreSQL wire")
    data, _, _ = chart(arch)
    assert data["edges"][1]["label"] == "orders, refunds and their lines\nPostgreSQL wire"


@pytest.mark.parametrize("files, root, expected", [
    (["app/k8s/a.yaml", "app/k8s/b.yaml", "app/vote/app.py"], "app", "`k8s/` (2 files), `vote/app.py`"),
    (["./main.tf", "./db.tf"], None, "`main.tf`, `db.tf`"),
    ([f"m{i}/x.tf" for i in range(6)], ".", "`m0/x.tf`, `m1/x.tf`, `m2/x.tf`, `m3/x.tf` and 2 more"),
])
def test_the_files_read_are_named_short(files, root, expected):
    assert archdiagram.read_from(files, root) == expected


def test_the_text_above_says_where_it_comes_from_and_what_the_arrows_mean():
    _, model, drawn = chart(demo())
    text = archdiagram.note(model, drawn)
    assert text.startswith("**Acme Shop**, from `acme-shop`, read from `infra/` (4 files), `docker-compose.yml`, "
                           "`services/api/src/server.ts`, `services/worker/worker.py`\n")
    assert "dashed: messages and events" in text
    assert "cylinders" not in text            # every store in the demo has its AWS icon


# ---------------------------------------------------------------- views


def test_context_folds_the_system_into_one_box():
    data, model, drawn = chart(demo(), context=True)
    nodes = nodes_by_id(data)
    assert set(nodes) == {"customer", "system", "pay", "mail"}
    assert nodes["system"]["label"] == "Acme Shop\n10 parts"
    assert nodes["system"]["deco"] == "fill"
    assert {(e["from"], e["to"]) for e in data["edges"]} == {("customer", "system"), ("system", "pay"),
                                                            ("system", "mail")}
    assert "groups" not in data
    assert archdiagram.board_title(model, context=True) == "Acme Shop system context"


def test_a_collapsed_boundary_is_one_box_and_its_links_merge():
    arch = demo()
    next(b for b in arch["boundaries"] if b["id"] == "private")["collapsed"] = True
    data, _, _ = chart(arch)
    nodes = nodes_by_id(data)
    assert nodes["private"]["label"] == "Private subnets\n4 parts"
    assert not {"api", "worker", "db", "sessions"} & set(nodes)
    edges = {(e["from"], e["to"]): e for e in data["edges"]}
    assert ("private", "private") not in edges                    # links inside it are gone
    assert edges[("private", "queue")]["label"] == "order placed"
    assert edges[("queue", "private")]["style"] == "dotted-arrow"
    assert edges[("alb", "private")]["main"] is True
    assert [g["id"] for g in data["groups"]] == ["aws", "vpc"]


def test_focus_draws_one_boundary_and_what_it_talks_to():
    arch = demo()
    next(b for b in arch["boundaries"] if b["id"] == "private")["collapsed"] = True
    data, model, _ = chart(arch, focus="private")
    nodes = nodes_by_id(data)
    assert set(nodes) == {"api", "worker", "db", "sessions", "alb", "queue", "invoices", "pay", "mail"}
    assert [g["id"] for g in data["groups"]] == ["private"]
    assert set(data["groups"][0]["nodes"]) == {"api", "worker", "db", "sessions"}
    assert archdiagram.board_title(model, focus="private") == "Acme Shop architecture: Private subnets"


def test_focus_on_a_boundary_that_isnt_there_fails(capsys):
    _, _, model = check(demo())
    with pytest.raises(SystemExit) as e:
        archdiagram.view(model, focus="nope")
    assert "no boundary with that id" in str(e.value)


def test_a_boundary_holding_just_what_its_parent_holds_joins_it():
    """Whimsical refuses a group inside another with the same members: a GKE cluster with one namespace."""
    arch = tiny()
    arch["boundaries"] += [{"id": "gke", "label": "GKE cluster", "kind": "cluster", "in": "cloud"},
                           {"id": "ns", "label": "Namespace notes", "kind": "namespace", "in": "gke"}]
    for p in arch["parts"][1:]:
        p["in"] = "ns"
    data, _, _ = chart(arch)
    assert data["groups"] == [{"id": "cloud", "label": "Google Cloud / GKE cluster / Namespace notes",
                               "nodes": ["app", "db"], "color": "orange", "style": "outline"}]
    arch["parts"][2]["in"] = "cloud"                      # now the cluster holds less than the cloud
    data, _, _ = chart(arch)
    assert [g["label"] for g in data["groups"]] == ["Google Cloud", "GKE cluster / Namespace notes"]


def test_merged_main_links_that_split_the_path_stop_being_main():
    arch = tiny()
    arch["parts"].append({"id": "cache", "label": "Cache", "kind": "cache", "in": "cloud"})
    arch["links"].append({"from": "user", "to": "cache", "label": "reads"})
    arch["boundaries"].append({"id": "inner", "label": "Inner", "kind": "zone", "in": "cloud", "collapsed": True})
    for p in arch["parts"]:
        if p["id"] in ("app", "cache"):
            p["in"] = "inner"
    data, _, _ = chart(arch)
    assert len(data["edges"]) == 2                           # user > inner is merged, inner > db stays
    assert all("main" in e for e in data["edges"])


# ---------------------------------------------------------------- checks


@pytest.mark.parametrize("change, expected", [
    (lambda a: a.update(colour="blue"), "unknown field 'colour'"),
    (lambda a: a.pop("title"), "`title` is text"),
    (lambda a: a["parts"][1].update(kind="microservice"), "`kind` is one of person, client"),
    (lambda a: a["parts"][1].update(id="app 2"), "`id` is a short name"),
    (lambda a: a["parts"][2].update(id="app"), "the id is used twice"),
    (lambda a: a["parts"][1].update(label=""), "needs a `label`"),
    (lambda a: a["parts"][1].update(label="x" * 41), "keep it to 40"),
    (lambda a: a["parts"][1].update(icon="AWS Lambda"), "`icon` is a Whimsical icon name"),
    (lambda a: a["parts"][1].update(count=1), "`count` is how many alike"),
    (lambda a: a["parts"][1].update(**{"in": "vpc"}), "`in` is 'vpc', which isn't a boundary"),
    (lambda a: a["boundaries"][0].update(kind="account"), "`kind` is one of cloud, region"),
    (lambda a: a["boundaries"].append({"id": "empty", "label": "Empty", "kind": "zone"}), "no part is in it"),
    (lambda a: a["boundaries"][0].update(**{"in": "cloud"}), "goes round in a circle"),
    (lambda a: a["links"].append({"from": "app", "to": "cloud", "label": "x"}), "is the boundary 'cloud'"),
    (lambda a: a["links"].append({"from": "app", "to": "nope", "label": "x"}), "'nope', which isn't a part"),
    (lambda a: a["links"].append({"from": "app", "to": "app", "label": "x"}), "linked to itself"),
    (lambda a: a["links"].append(dict(a["links"][1])), "the same link is there twice"),
    (lambda a: a["links"].append({"from": "app", "to": "user", "label": "x", "main": True}),
     "main links out"),
    (lambda a: a["links"][0].update(protocol="x" * 25), "keep it to 24"),
    (lambda a: a["links"][0].update(async_="yes"), "unknown field 'async_'"),
    (lambda a: a["links"][0].update(**{"async": "yes"}), "`async` is true or false"),
    (lambda a: a["source"].update(kind="wiki") if "source" in a else a.update(source={"kind": "wiki"}),
     "`kind` is one of repo, folder"),
])
def test_problems(change, expected):
    arch = tiny()
    change(arch)
    found = problems_of(arch)
    assert any(expected in p for p in found), found


def test_too_many_parts_is_a_problem_and_many_a_warning():
    arch = tiny()
    arch["parts"] += [{"id": f"fn{i}", "label": f"Function {i}", "kind": "service", "in": "cloud"} for i in range(30)]
    arch["links"] += [{"from": "app", "to": f"fn{i}", "label": "calls"} for i in range(30)]
    assert any("33 parts is a lot" in w for w in warnings_of(arch))
    arch["parts"] += [{"id": f"more{i}", "label": f"More {i}", "kind": "service", "in": "cloud"} for i in range(50)]
    assert any("83 parts is more than" in p for p in problems_of(arch))


@pytest.mark.parametrize("text, kind", [
    ("postgres://acme:hunter2pass@db:5432/orders", "a connection string with a password"),
    ("key AKIAABCDEFGHIJKLMNOP", "an API key"),
    ("Bearer abcdefghijklmnopqrstuvwxyz", "a bearer or basic token"),
    ("password=correcthorse", "a password or token written out"),
])
def test_secrets_are_refused_without_being_repeated(text, kind):
    arch = tiny()
    arch["parts"][1]["tech"] = text[:40]
    found = problems_of(arch)
    assert any(kind in p for p in found), found
    assert not any(text[:40] in p for p in found)


def test_placeholders_and_template_variables_are_not_secrets():
    arch = tiny()
    arch["links"][1]["label"] = "postgres://app:<password>@db"
    assert problems_of(arch) == []


@pytest.mark.parametrize("text, expected", [
    ("10.0.0.0/16", "IP address"),
    ("account 123456789012", "cloud account number"),
    ("ops@initech.example", "email address"),
])
def test_what_might_be_private_is_a_warning(text, expected):
    arch = tiny()
    arch["boundaries"][0]["label"] = text
    assert any(expected in w for w in warnings_of(arch))


def test_loose_parts_and_code_like_labels_are_warnings():
    arch = tiny()
    arch["parts"].append({"id": "lonely", "label": "Lonely", "kind": "service", "in": "cloud"})
    arch["links"][1]["label"] = "${DATABASE_URL}"
    warnings = warnings_of(arch)
    assert any("nothing links to lonely" in w for w in warnings)
    assert any("reads like code" in w for w in warnings)


def test_a_word_too_long_for_a_box_is_a_warning():
    arch = tiny()
    arch["parts"][1]["label"] = "recommendationservice"
    assert any("'recommendationservice' is too long" in w for w in warnings_of(arch))
    arch["parts"][1]["label"] = "Recommendation service"
    assert warnings_of(arch) == []


def test_people_inside_a_boundary_are_a_warning():
    arch = tiny()
    arch["parts"][0]["in"] = "cloud"
    assert any("a person is outside the system" in w for w in warnings_of(arch))


def test_a_repo_source_wants_refs_and_files():
    arch = tiny(source={"kind": "repo"})
    warnings = warnings_of(arch)
    assert any("list the files you read" in w for w in warnings)
    assert any("2 parts with no `ref`: app, db" in w for w in warnings)


def test_a_ref_past_the_end_of_its_file_is_a_problem():
    arch = demo()
    arch["parts"][2]["ref"]["lines"] = [2, 999]
    assert any("but infra/edge.tf has" in p for p in problems_of(arch))


def test_unknown_icons_are_listed_to_confirm_and_known_ones_are_not():
    arch = tiny()
    arch["parts"][1]["icon"] = "gcp-cloud-run"
    arch["parts"][2]["icon"] = "gcp-cloud-sql-enterprise"
    _, _, model = check(arch)
    assert archdiagram.icons_to_confirm(model) == ["gcp-cloud-sql-enterprise"]


def test_without_main_links_a_big_chart_warns():
    arch = tiny()
    for link in arch["links"]:
        link.pop("main")
    assert not any("no link is `main`" in w for w in warnings_of(arch))
    arch["parts"] += [{"id": f"s{i}", "label": f"Service {i}", "kind": "service", "in": "cloud"} for i in range(6)]
    arch["links"] += [{"from": "app", "to": f"s{i}", "label": "calls"} for i in range(6)]
    assert any("no link is `main`" in w for w in warnings_of(arch))


# ---------------------------------------------------------------- scan


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "initech"
    files = {
        "infra/main.tf": 'provider "aws" {}\n',
        "infra/modules/db/main.tf": 'resource "aws_db_instance" "x" {}\n',
        "infra/prod.tfvars": 'db_password = "hunter2hunter2"\n',
        "infra/terraform.tfstate": '{"secret": "hunter2hunter2"}\n',
        "docker-compose.yml": "services:\n  api:\n    build: .\n",
        "k8s/api.yaml": "apiVersion: apps/v1\nkind: Deployment\n---\napiVersion: v1\nkind: Service\n",
        "k8s/secret.yaml": "apiVersion: v1\nkind: Secret\ndata:\n  password: aHVudGVyMg==\n",
        "k8s/worker.yaml": "apiVersion: apps/v1\nkind: Deployment\n---\napiVersion: v1\nkind: Service\n---\n"
                           "apiVersion: v1\nkind: Secret\ndata:\n  token: aHVudGVyMg==\n",
        "charts/api/Chart.yaml": "name: api\n",
        "template.yaml": "AWSTemplateFormatVersion: '2010-09-09'\nResources: {}\n",
        "fly.toml": "app = 'initech'\n",
        "app.yaml": "name: not-app-engine\n",
        "services/api/package.json": json.dumps({"dependencies": {"pg": "^8", "stripe": "^14", "left-pad": "1"},
                                                 "devDependencies": {"redis": "^4"}}),
        "services/api/Dockerfile": "FROM node:20\n",
        "services/jobs/requirements.txt": "celery[redis]==5.3\nboto3>=1.34\n# comment\n",
        "services/jobs/pyproject.toml": '[project]\ndependencies = ["psycopg[binary]>=3", "kafka-python"]\n',
        "services/go/go.mod": "module x\n\nrequire (\n\tgithub.com/jackc/pgx/v5 v5.5.0\n)\n",
        ".env": "DATABASE_URL=postgres://u:hunter2hunter2@db/x\nexport STRIPE_KEY=sk_live_abcdefghijkl\n",
        ".env.example": "DATABASE_URL=\nSTRIPE_KEY=\n",
        ".github/workflows/deploy.yml": "on: push\n",
        "docs/architecture.md": "# Architecture\n",
        "node_modules/aws-sdk/package.json": "{}",
        "infra/.terraform/modules/x/main.tf": "",
        "id_rsa": "-----BEGIN OPENSSH PRIVATE KEY-----\n",
    }
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    return root


def test_scan_finds_what_describes_the_system(repo):
    out = "\n".join(archdiagram.scan(repo))
    assert "Terraform or OpenTofu, 2 files: infra/ (1), infra/modules/db/ (1)" in out
    assert "Docker Compose: docker-compose.yml" in out
    assert "Kubernetes manifests, 2 files, in k8s/ (2): Deployment 2, Service 2" in out
    assert "Helm charts: charts/api/" in out
    assert "CloudFormation or SAM: template.yaml" in out
    assert "Fly.io: fly.toml" in out
    assert "App Engine" not in out                      # an app.yaml that isn't App Engine's
    assert "Dockerfiles (1): services/api/Dockerfile" in out
    assert "CI and deploys: .github/workflows/deploy.yml" in out
    assert "Docs about the architecture: docs/architecture.md" in out
    assert "node_modules" not in out.split("\n", 1)[1]  # skipped, and named only on the first line


def test_scan_reads_what_dependencies_talk_to(repo):
    out = "\n".join(archdiagram.scan(repo))
    assert "services/api/package.json: Node.js: PostgreSQL (pg); Stripe (stripe)" in out
    assert "Redis" not in out.split("services/api/package.json")[1].split("\n")[0]   # a dev dependency
    assert "services/jobs/requirements.txt: Python: Celery (a task queue) (celery); the AWS SDK (boto3)" in out
    assert "services/jobs/pyproject.toml: Python: PostgreSQL (psycopg); Kafka (kafka-python)" in out
    assert "services/go/go.mod: Go: PostgreSQL (github.com/jackc/pgx/v5)" in out


def test_scan_never_prints_a_secret_and_says_what_not_to_open(repo):
    out = "\n".join(archdiagram.scan(repo))
    assert "hunter2" not in out and "sk_live" not in out and "aHVudGVy" not in out
    assert ".env (don't open): DATABASE_URL, STRIPE_KEY" in out
    assert ".env.example (an example, fine to open): DATABASE_URL, STRIPE_KEY" in out
    never = out.split("Don't open these")[1]
    for rel in (".env:", "infra/terraform.tfstate", "k8s/secret.yaml", "id_rsa"):
        assert rel in never
    care = out.split("Read with care")[1]
    assert "infra/prod.tfvars" in care
    assert "k8s/worker.yaml: holds a Kubernetes Secret among the rest" in care


def test_scan_of_a_file_fails():
    with pytest.raises(SystemExit):
        archdiagram.scan(FIXTURES / "acme-shop.json")


def test_the_demo_scan():
    out = "\n".join(archdiagram.scan(DEMO))
    assert "Terraform or OpenTofu, 5 files: infra/ (5)" in out
    assert "services/api/package.json: Node.js: Amazon SQS (@aws-sdk/client-sqs); Redis (ioredis); PostgreSQL (pg)" \
        in out
    assert ".env.example (an example, fine to open): POSTGRES_PASSWORD, GLOBEX_PAY_KEY, INITECH_MAIL_KEY" in out


# ---------------------------------------------------------------- command line


def test_check_prints_the_parts_by_boundary(tmp_path):
    out = run_script("check", FIXTURES / "acme-shop.json", cwd=DEMO).stdout
    assert "Acme Shop: 13 parts in 3 boundaries, 13 links (2 async)" in out
    assert "      [Private subnets] (subnet)\n        Orders API (Node.js on ECS, x3): service, icon aws-ecs" in out
    assert "  Orders API ~> Orders queue: order placed" in out
    assert out.strip().endswith("OK")


def test_build_writes_the_chart_next_to_the_file(tmp_path):
    arch = tmp_path / "architecture.json"
    arch.write_text(json.dumps(tiny()))
    out = run_script("build", arch, "--context", cwd=tmp_path).stdout
    assert "Board title: Initech Notes system context" in out
    data = json.loads((tmp_path / "architecture.context.chart.json").read_text())
    assert {n["id"] for n in data["nodes"]} == {"user", "system"}
    out = run_script("build", arch, "--refs", "--direction", "top-down", cwd=tmp_path).stdout
    assert "Wrote " in out and "3 nodes, 2 links, 1 boundary" in out
    assert json.loads((tmp_path / "architecture.chart.json").read_text())["direction"] == "top-down"


def test_refs_go_under_the_label():
    arch = copy.deepcopy(demo())
    data, _, _ = chart(arch, refs=True)
    assert nodes_by_id(data)["db"]["label"] == "Orders database\nPostgres on RDS\ndata.tf:2"


def test_a_file_with_problems_fails_with_all_of_them(tmp_path):
    arch = tmp_path / "architecture.json"
    arch.write_text(json.dumps(tiny(boundaries=[], parts=[{"id": "a", "label": "A", "kind": "blob"}], links=[])))
    result = run_script("check", arch, check=False)
    assert result.returncode != 0
    assert "has 1 problem" in result.stderr and "`kind` is one of" in result.stderr


def test_a_file_that_isnt_json_says_where(tmp_path):
    arch = tmp_path / "architecture.json"
    arch.write_text("{")
    result = run_script("check", arch, check=False)
    assert "not valid JSON" in result.stderr
