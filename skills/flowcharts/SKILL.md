---
name: flowcharts
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Create flowcharts, process diagrams, decision trees and architecture or system diagrams in Whimsical. Use when the user asks for a flowchart, a workflow, a pipeline, a cloud or service architecture, or any boxes-and-arrows diagram."
---

# Creating Flowcharts

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Structured Format

Use `data.nodes` + `data.edges` with `add_board_content`. `board_id` is required: create the board first with `create_resource(resource_type:'board')`.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "direction": "left-right",
    "nodes": [
      {"id": "api", "label": "API Gateway", "icon": "aws-api-gateway", "color": "orange"},
      {"id": "fn", "label": "Lambda", "icon": "aws-lambda", "color": "orange"},
      {"id": "db", "label": "DynamoDB", "icon": "aws-dynamodb", "color": "blue"}
    ],
    "edges": [
      {"from": "api", "to": "fn", "label": "invoke", "style": "arrow"},
      {"from": "fn", "to": "db", "label": "read/write", "style": "dotted-arrow", "color": "blue"}
    ]
  }
})
```

Limits: 1,000 nodes, 2,000 edges and 200 groups, at most 1,000 nodes per group, and 102,400 characters per string. Duplicate node or group IDs, and edges or groups that name a missing node, are refused before anything is written.

## Node Schema

| Field   | Values                                                                                                                                                                                            | Default   |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| `id`    | Unique string (used in edges)                                                                                                                                                                     | required  |
| `label` | Display text (`\n` for line breaks)                                                                                                                                                               | required  |
| `shape` | `rect`, `diamond`, `ellipse`, `pill`, `hexagon`, `cylinder`, `parallelogram`, `flipped-parallelogram`, `trapezoid`, `flipped-trapezoid`, `triangle`, `cloud`, `star`, `left-brace`, `right-brace` | `rect`    |
| `color` | `blue`, `red`, `green`, `orange`, `purple`, `yellow`, `silver`, or `none`: a white border and no fill, whatever `deco` says, so only the label shows on a white board                             | -         |
| `deco`  | `fill` (solid bg), `outline` (border only), `dashes` (dashed border)                                                                                                                              | `outline` |
| `icon`  | Icon name: overrides shape, renders icon with label below                                                                                                                                         | -         |

Leave `color` out for the default node: white with a gray border. Without a color, `dashes` draws a gray dashed border, and `fill` a white box, which a white board hides but for its label, as it hides `none`. The reply names those nodes.

Shape aliases: `circle`, `oval`, `round` → `ellipse`; `rectangle`, `rounded` → `rect`; `capsule`, `rounded-rect` → `pill`. Any other shape name is refused.

## Edge Schema

| Field           | Values                                                                               | Default  |
| --------------- | ------------------------------------------------------------------------------------ | -------- |
| `from` / `to`   | Node IDs                                                                             | required |
| `label`         | Edge label text                                                                      | -        |
| `style`         | `arrow`, `dotted-arrow`, `open`, `thick-arrow`                                       | `arrow`  |
| `color`         | Same as node colors, but not `none`                                                  | -        |
| `bg_deco`       | `white`: an opaque plate behind the label (not on `thick-arrow`), rarely needed      | none     |
| `from_endpoint` | `arrow`, `circle`, `diamond`, `fork`, `zero-one`, `one-one`, `zero-many`, `one-many` | none     |
| `to_endpoint`   | Same as from_endpoint                                                                | `arrow`  |
| `main`          | `true`: the edge is on the main path, which the layout keeps straight                | `false`  |

Leave `bg_deco` off by default: the edge's line breaks where its label sits, so the label stays readable without a plate. Set `white` only when a label also sits over a shape's edge, an image or a coloured group, where the opaque plate keeps it legible.

## Groups (Visual Containers)

Wrap related nodes in labeled containers (VPCs, subnets, tiers):

```json
"groups": [
  {"id": "vpc", "label": "VPC", "nodes": ["api", "fn", "db"], "color": "silver", "style": "outline"},
  {"id": "public", "label": "Public Subnet", "nodes": ["api"], "color": "green", "style": "fill"}
]
```

Group `style`: `outline` (default, border only) or `fill` (solid background).

## Direction

`top-down`, `left-right` (default), `right-left`, `bottom-top`

Prefer `left-right` when nodes have icons (top-down connectors overlap icon labels).

A chart reads from its top left: one path runs straight down the left (along the top in `left-right`) and the branches off it stand to its right (below it). Write the main path first: it takes the left where that doesn't cross links.

To choose which path runs straight, mark its edges `"main": true`, such as a function's happy path through its checks: each node lines up with the node a main edge joins it to before any other, and the other edges bend off to the side. Mark one edge into and one out of each node on the path; mark none to let the layout choose. It stays straight where branches split off it and where they rejoin it. A swimlane chart small enough to lay out as lanes keeps its lanes in line instead, and doesn't take a main path. `layout_flowchart` and `edit_flowchart` take the same as `main_path`, a list of connector IDs; `layout_flowchart` refuses an ID that isn't a connector between two of the shapes it lays out.

## Size

A chart longer than 3000 on a side can't be read whole on one page or slide: its labels shrink too far. `add_board_content`, `edit_flowchart` and `layout_flowchart` say so after they lay one out (`Size: 8700 × 420, wider than 3000, …`). That's fine on a board people pan around. When the chart must fit a page or slide, nothing wraps it for you, but you can ask:

- **Wrap it**: `"wrap": true` in `data` (beside `nodes` and `edges`, or beside `mermaid`), or `wrap: true` on `edit_flowchart` or `layout_flowchart`, folds a flow running across into rows stacked top to bottom, and one running down into columns side by side, so the chart comes out about 1.6 times as wide as tall. The links from one row to the next run back along the gap between them. Only the top level wraps, not what's inside a group; a chart that's long because one group is long doesn't wrap, and a swimlane chart laid out as lanes keeps its lanes. `edit_flowchart` and `layout_flowchart` don't keep it: send it again with each call that lays the chart out.
- **Split it**: break a long flow into shorter charts, one per stage, each added below the last (`placement: {"relative_to": <the last chart's bounds>, "direction": "below", "align": "start"}`, or `"right"` for a top-down flow), with the stage's last step repeated as the next chart's first, or merge steps. Do this when the chart is too big both ways, or when it's still too big wrapped.

## ER Diagrams

Draw an entity-relationship diagram from Mermaid `erDiagram` syntax in `data.mermaid`, even though Mermaid is otherwise the alternative: only this makes each entity a native table, its name over its attributes' type, name, keys (`PK`, `FK`, `UK`) and comment. Each relationship becomes a connector with a crow's foot at each end (`|o` zero-one, `||` one-one, `}o` zero-many, `}|` one-many), dashed when it isn't identifying (`..` instead of `--`), labelled after the `:`. `direction LR` lays it out left to right; the default is top down.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "erDiagram\n  USER ||--o{ ORDER : places\n  ORDER ||--|{ LINE_ITEM : contains\n  USER {\n    uuid id PK\n    string email UK \"login\"\n  }\n  ORDER {\n    uuid id PK\n    uuid user_id FK\n  }"
  }
})
```

Aliases (`u[User]`), quoted names and the frontmatter `title` show, and colors (`classDef`, `class`, `style`) color each table's heading, snapped to the theme as a flowchart's are. A `subgraph … end` becomes a titled group around its tables, nested as written, and a relationship to a subgraph's id joins its group. Each table counts as one board object and is held to a board table's limits (`how_to('table')`).

## Class Diagrams

Draw a UML class diagram from Mermaid `classDiagram` syntax in `data.mermaid`: only this makes each class a native table, its name (under its `<<annotation>>`) over a row of its attributes and a row of its methods, a line each, abstract (`*`) members in italics. Each relation becomes a connector: an arrow for inheritance and realization (`<|--`, `<|..`) and for association and dependency (`-->`, `..>`), a diamond for composition and aggregation (`*--`, `o--`), a circle for a lollipop interface (`()--`), dashed for `..`, labelled after the `:`, with the cardinalities in quotes by its ends.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "classDiagram\n  class Shape {\n    <<interface>>\n    +area() double*\n  }\n  class Circle {\n    -double radius\n    +area() double\n  }\n  Shape <|.. Circle\n  Canvas \"1\" o-- \"*\" Shape : holds"
  }
})
```

Labels (`class A["Label"]`), generics (`List~T~`), the frontmatter `title` and `direction LR` work as in Mermaid. A `note "…"` or `note for Class "…"` becomes a note shape, a `namespace Name { … }` a titled group around its classes, nested as written, and colors (`classDef`, `cssClass`, `:::`, `style`) color each table's heading. Each table counts as one board object and is held to a board table's limits (`how_to('table')`).

## Requirement Diagrams

Draw a SysML requirement diagram from Mermaid `requirementDiagram` syntax in `data.mermaid`: only this makes each requirement and element a native table, its name in bold under its kind (`«Functional Requirement»`, `«Element»`) over its fields, a line each. A requirement is `requirement`, `functionalRequirement`, `interfaceRequirement`, `performanceRequirement`, `physicalRequirement` or `designConstraint`, then its name and a body of `id`, `text`, `risk` (`low`, `medium`, `high`) and `verifymethod` (`analysis`, `inspection`, `test`, `demonstration`), a field a line; an `element` has `type` and `docref`. Each relation, `source - kind -> target` or `target <- kind - source`, becomes a connector labelled with its kind (`contains`, `copies`, `derives`, `satisfies`, `verifies`, `refines`, `traces`): a dashed arrow, or for `contains` a solid line with a circle at the requirement that contains the other.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "requirementDiagram\n  requirement login {\n    id: 1\n    text: \"Users sign in with a password.\"\n    risk: high\n    verifymethod: test\n  }\n  functionalRequirement lockout {\n    id: 1.1\n    text: \"Five failed attempts lock the account.\"\n  }\n  element auth_service {\n    type: service\n    docref: docs/auth.md\n  }\n  login - contains -> lockout\n  auth_service - satisfies -> login"
  }
})
```

Quote a name or a text that holds punctuation; Markdown (`**bold**`, `*italic*`) and `<br>` in them show as formatting and line breaks. The frontmatter `title` and `direction LR` work as in Mermaid, and colors (`classDef`, `class`, `:::`, `style`) color each table's heading. One name or field is 2,000 characters at most, and one requirement or element 200 lines. Each table counts as one board object and is held to a board table's limits (`how_to('table')`).

## Swimlanes

Draw a swimlane diagram, a flow across the people or systems that take part in it, from Mermaid in `data.mermaid`: a flowchart that starts with `swimlane-beta` in place of `flowchart`. Each top-level subgraph becomes a lane, a titled group as long as the chart, the lanes side by side along the flow: columns for `TB` and `BT`, rows for `LR` and `RL`. Nodes outside any subgraph share an untitled lane before the others, and a subgraph inside a lane stays a group in it. Everything else is a flowchart's: shapes, link styles, labels, `classDef` and `style` colors.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "swimlane-beta LR\n  subgraph Sales\n    A[Quote] --> B[Close]\n  end\n  subgraph Legal\n    C[Review]\n  end\n  A --> C\n  C -->|approved| B"
  }
})
```

A link to another lane runs across on one rank where nothing is in its way, and a flow that comes back to a lane comes back further along it. A chart of more than 1,000 nodes, 2,000 links or 200 lanes is drawn as a flowchart, its lanes as groups.

## Event Models

Draw an event model from Mermaid `eventmodeling` syntax in `data.mermaid`. A frame is a line `tf <number> <kind> <Name>`; frames read left to right in the order given, each a shape in the lane of its kind: `ui` screens (white) and `pcr` automations (purple) in UI/Automation, `cmd` commands (blue) and `rmo` read models (green) in Command/Read Model, `evt` events (orange) in Events. A name written `Namespace.Name` sits in a lane of its namespace, under its kind's. An arrow leads to each frame from the nearest frame before it in another lane; `->> 01 ->> 02` after a frame names the frames that lead to it instead, and `rf` in place of `tf` starts a new flow that nothing leads to.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "eventmodeling\n  title Shopping cart\n  tf 01 ui Cart\n  tf 02 cmd AddItem [[AddItem]]\n  tf 03 evt Cart.ItemAdded { sku: string }\n  tf 04 rmo CartItems ->> 03\n  tf 05 ui Cart\n  data AddItem {\n    sku: string\n    quantity: number\n  }"
  }
})
```

Data shows under a frame's name: `{ … }` after it on its line, or `[[Name]]` for a `data Name { … }` block, whose lines are kept. `title` shows above. The long words work too (`timeframe`, `resetframe`, `command`, `event`, `readmodel`, `processor`). `note`, `gwt` and `entity` statements are skipped, as Mermaid draws none of them.

## Timelines

Draw a timeline from Mermaid `timeline` syntax in `data.mermaid`: periods in the order given, each a shape joined to the next by an arrow, its events shapes stacked under it, joined by dashed lines. A line names a period and, after `:`, its events; a line starting with `:` adds events to the period above. `section Name` starts a titled group around the periods after it, in its own color (its periods filled, their events outlined), and `title` shows above. `timeline TD` runs the periods down, each one's events in a row beside it.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "timeline\n  title Product history\n  section Early days\n    2019 : Founded : First hire\n    2020 : Beta\n         : First customer\n  section Growth\n    2022 : Series A"
  }
})
```

Texts are plain: `<br>` breaks a line, and a colon inside one is kept unless a space follows it (`10:30`). `%%` and `#` start a comment line; accessibility lines are skipped. A period's name, an event, a section's name and the title are each 2,000 characters at most, and a timeline makes 3,000 objects at most (a shape per period and event, the connectors between them, a group per section).

## Block Diagrams

Draw a block diagram from Mermaid `block-beta` syntax in `data.mermaid`, when you want to place the blocks yourself: they fill a grid in the order written, left to right, wrapping at `columns N` (one row without it). `a:2` spans two columns, `space` or `space:2` leaves cells empty, and `block:id … end` is a group with a grid of its own (`block:id["Title"]:3` titles it and spans three columns). Every block fills its cell, so a grid's columns are as wide as its widest block.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "block-beta\n  columns 3\n  Frontend arrow<[\" \"]>(right) Backend\n  space:2 down<[\" \"]>(down)\n  block:storage:3\n    Cache Database[(\"Database\")] Queue\n  end\n  Backend --> Database\n  style Frontend fill:#696"
  }
})
```

Shapes are a flowchart's (`a["Text"]`, `b("Round")`, `c(("Circle"))`, `d{"Decision"}`, `e[("Database")]`, `f{{"Hexagon"}}`); a block without one shows its id. `arrow<["Label"]>(right)` is a block arrow across its cell, pointing `right`, `left`, `up` or `down`, or both ways for `x` and `y`. Links (`a --> b`, `a -- "label" --> b`, `---`, `-.->`, `<-->`) run between blocks and groups: straight where the two face each other, else round the blocks between them; leave a `space` between two blocks for a link's label. `style a fill:#696`, `classDef` and `class` color blocks. A block diagram makes 3,000 objects at most (a shape per block, a group per group, a connector per link and block arrow).

## State Diagrams

Draw a state diagram (a state machine) from Mermaid `stateDiagram-v2` syntax in `data.mermaid`, even though Mermaid is otherwise the alternative: only this draws its start and end and its choices, forks and composite states. Each state becomes a rectangle, showing its description (`s1 : Moving`, `state "Moving" as s1`) in place of its id, and further descriptions under a bold first one. `[*]` is a dark dot where a transition starts from it and a ring where one ends at it, one of each for the chart and for each composite state. Each transition becomes a connector, labelled after the `:`. `state c <<choice>>` is a small diamond, `<<fork>>` and `<<join>>` dark bars across the flow, `state X { … }` a titled group around its states (nested as written; `--` inside one splits it into dashed regions), and `note left of S : text` or `note right of S` … `end note` a yellow note joined to its state by a dashed line. `direction LR` lays it out left to right; a composite state runs top to bottom unless it has its own `direction`, as in Mermaid.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "stateDiagram-v2\n  [*] --> Idle\n  Idle --> Running : start\n  state Running {\n    [*] --> Working\n    Working --> Waiting : block\n    Waiting --> Working : unblock\n  }\n  Running --> Idle : stop\n  Running --> [*]"
  }
})
```

The frontmatter `title` shows above it, and colors (`classDef`, `class`, `A:::hot`, `style`) color states, snapped to the theme as a flowchart's are. `click`, `hide empty description`, `scale` and accessibility lines are skipped.

## C4 Diagrams

Draw a C4 architecture diagram from Mermaid C4 syntax in `data.mermaid`, starting `C4Context`, `C4Container`, `C4Component`, `C4Dynamic` or `C4Deployment`. Each element becomes a shape holding its name in bold, its kind and technology in brackets (`[Container: Node.js]`) and its description: `Person(alias, "Name", "Description")` a shape with a person's icon, `System(alias, "Name", "Description")`, `Container(alias, "Name", "Technology", "Description")` and `Component(…)` rectangles, their `Db` forms (`ContainerDb`) cylinders, their `Queue` forms cylinders on their side, and their `_Ext` forms (`System_Ext`) gray. A boundary (`Enterprise_Boundary`, `System_Boundary`, `Container_Boundary` or `Boundary(alias, "Name") { … }`) becomes a dashed group around what its braces hold, and a deployment node (`Deployment_Node(alias, "Name", "Type", "Description") { … }`, `Node`) an outlined one. `Rel(from, to, "Label", "Technology")` becomes a connector labelled with both, `BiRel` one with an arrow at each end and `Rel_Back` one with its arrow at its source; either end may be a boundary. A `C4Dynamic` diagram numbers its relationships in the order given.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "C4Container\n  title Internet banking\n  Person(customer, \"Customer\", \"Has a bank account\")\n  System_Boundary(bank, \"Internet banking\") {\n    Container(web, \"Web app\", \"React\", \"Shows accounts\")\n    ContainerDb(db, \"Database\", \"Postgres\", \"Stores accounts\")\n  }\n  System_Ext(mail, \"E-mail system\")\n  Rel(customer, web, \"Uses\", \"HTTPS\")\n  Rel(web, db, \"Reads and writes\", \"SQL\")\n  Rel(web, mail, \"Sends e-mail with\")"
  }
})
```

`title` shows above it. `UpdateElementStyle(alias, $bgColor="…", $borderColor="…")` and `UpdateRelStyle(from, to, $lineColor="…", $textColor="…")` color an element or a relationship, snapped to the theme as a flowchart's colors are, and `$shape="database"` (or `queue`, `person`, `box`) changes an element's shape. An element's text takes its color from its fill, so `$fontColor` is skipped. Arguments may be named (`$descr="…"`, `$techn="…"`). The diagram is laid out as a flowchart, top down: `Rel_U`, `Rel_Left` and the like draw as `Rel`, and `UpdateLayoutConfig`, sprites, tags and links are skipped, as is `$offsetX`/`$offsetY`.

## Use Case Diagrams

Draw a UML use case diagram from Mermaid `usecase-beta` syntax in `data.mermaid`. `actor Customer` becomes a figure with its name under it (`actor Admin("Shop admin")` names it otherwise, `actor A, B` declares several). A name alone, `Login("Sign in")`, a quoted string, or a relation's end that nothing declares becomes a use case's ellipse, and `Report[Monthly report]` a rectangle. `systemBoundary shop["Web shop"]` … `end` becomes a group around the actors and use cases declared inside it. `A --> B` is an association, with `--` for a plain line, `<--`, `--o` and `--x` for other ends and `A -- "label" --> B` for a label; `A ..> : include B` and `A ..> : extend B` are dashed arrows labelled «include» and «extend», and `A --|> B` is a generalization. `note for Login "text"` becomes a yellow shape on a dashed line to what it's about, and `json Order@{ "status": "paid" }` a table of its keys and values.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "usecase-beta\n  actor Customer\n  actor Admin(\"Shop admin\")\n  systemBoundary shop[\"Web shop\"]\n    Browse(\"Browse products\")\n    Checkout(\"Check out\")\n    Pay(\"Pay\")\n  end\n  Customer --> Browse\n  Customer -- \"buys\" --> Checkout\n  Checkout ..> : include Pay\n  Admin --> Browse\n  note for Checkout \"Needs an account\""
  }
})
```

It reads left to right unless it says `direction TB` (or `BT`, `RL`), and frontmatter's `title` shows above it. A stereotype after a name (`Checkout("Check out") <<Core>>`) shows over it in guillemets. Metadata after an actor's name picks its figure (`actor Bot@{ type: hollow }`, `awesome`) or an icon from Whimsical's set (`@{ icon: "fa:robot" }`), and `@{ business: true }` marks an actor or a use case «business». Labels may be Markdown strings (``"`**bold**`"``). Colors (`classDef`, `class`, `A:::hot`, `style`) color actors, use cases, boundaries and relations with an id (`pays@-->`), snapped to the theme as a flowchart's are. A boundary's `@{ type: package }`, an edge's `animate` and accessibility lines are skipped. Beyond Mermaid's own syntax, boundaries may nest and hold relations, a relation may end at a boundary, and a label may follow a colon (`A --> B : pays`).

## Architecture Diagrams

Draw a cloud or system architecture from Mermaid `architecture-beta` syntax in `data.mermaid`. `service id(icon)[Title]` becomes the icon with its title under it, where Whimsical has the icon (Mermaid's `cloud`, `database`, `disk`, `internet` and `server`, and pack names such as `logos:aws-lambda` or `logos:aws-s3`) or a close match, which is reported (`amazon-lambda` draws `aws-lambda`), else a rectangle holding its title. `group id(icon)[Title]` is a dashed box round the services, junctions and groups declared `in` it, titled at its top left, and `junction id` a dot edges meet at. An edge names the side each end leaves or enters, `L`, `R`, `T` or `B`, and those sides place its ends: `a:R -- L:b` puts b right of a, `a:B -- T:b` below it, and `a:R -- T:b` right of a and below it. `<` and `>` next to the dashes put arrows at that end (`a:R <--> L:b`), `-[label]-` labels the edge, and `{group}` after an id ends the edge at the border of that service's group.

```json
add_board_content({
  "type": "flowchart",
  "board_id": "<board_id>",
  "data": {
    "mermaid": "architecture-beta\n  title Web app\n  group api(cloud)[API]\n  service db(database)[Database] in api\n  service disk(disk)[Storage] in api\n  service server(server)[Server] in api\n  service web(internet)[Web]\n  db:L -- R:server\n  disk:T -- B:server\n  web:R -[HTTPS]-> L:server{group}"
  }
})
```

`align row a b c` and `align column a b c` line services up, `title` shows above, and accessibility lines are skipped. Parts of the diagram no edge joins sit side by side. Unlike Mermaid, an edge may leave out its sides (`a --> b` runs left to right), and an edge to an id not declared makes a service of it. A diagram makes 3,000 objects at most.

## Mind Maps

Mermaid `mindmap` syntax in `data.mermaid` makes a native mind map, as `type: "mindmap"` does (`how_to('mindmap')`), not a flowchart: its nodes can be edited with `edit_mindmap` afterwards.

## Kanbans

Mermaid `kanban` syntax in `data.mermaid` makes native stacks and cards, as `type: "stack"` and `type: "task"` do (`how_to('board_edit')`), not a flowchart: a stack per column, its cards in it in order, which can be edited and moved between stacks afterwards. A line is a node; the first and those indented as it is are the columns, and the lines indented more are the cards of the column above them.

```json
{
  "board_id": "<board_id>",
  "type": "flowchart",
  "data": {
    "mermaid": "kanban\n  todo[Todo]\n    Write the docs\n    login[Fix login]@{ ticket: T-1, assigned: 'Ada', priority: 'High' }\n  [In progress]\n    Design review@{ assigned: 'Lin' }\n  Done"
  }
}
```

A card's text is its title, without formatting. `@{ … }` after a card holds its `ticket`, who it's `assigned` to and its `priority`: they go in the card's description, a line each, the ticket as a link when the frontmatter's `config: kanban: ticketBaseUrl` says where tickets are (`#TICKET#` where a card's goes). A card of `High` priority is orange and one of `Very High` red. `assigned` is text, not a workspace member: set a card's `assignee` with an `update` afterwards. One column's name, one card's text or one ticket's address is 2,000 characters at most, and a kanban makes 3,000 stacks and cards at most.

## Positioning

- Omit `x`/`y` to auto-position below existing content
- Use `placement` (top-level param, not inside `data`) to position relative to a previous diagram's bbox:
  ```json
  add_board_content({
    "type": "flowchart",
    "board_id": "<board_id>",
    "placement": {"relative_to": {"x": 0, "y": 0, "width": 600, "height": 400}, "direction": "right"},
    "data": {"nodes": [...], "edges": [...]}
  })
  ```
- See `how_to("positioning")` for details

## Check the Layout

After adding the flowchart, read it as text first:

```json
fetch({ "id": "<board_id>", "expand_groups": true })
```

Its `Spatial` section lists layout problems by ID: `crossed-by` (a connector runs across a shape's text), `label-overlaps` (a connector's label lies on a shape or another label), `loose-end` (a connector end attached to nothing, next to a shape) and `overlaps` between shapes. Without `expand_groups`, the flowchart's row counts them as `layout-issues=N`. See `how_to("fetch")`, Spatial facts. Fix them with `edit_flowchart`, `edit_board` or `layout_flowchart`, or rebuild with fewer cross-edges, and read again.

Then look at it to check it matches the request:

```json
fetch({ "id": "<board_id>", "image": true })
```

It returns a PNG snapshot of the board. On a large diagram the snapshot is too small to read labels, so don't judge labels from it: the text read above is what says whether they're clear. Look for long edges looping around the diagram and text cut off by its shape, which the text read doesn't check. Don't open the board's URL in a browser: it needs a signed-in session.

## Icon Tips

300+ cloud icons available. Common AWS aliases: `aws-lambda`, `aws-s3`, `aws-ec2`, `aws-rds`, `aws-dynamodb`, `aws-api-gateway`, `aws-cloudfront`, `aws-sqs`, `aws-sns`, `aws-ecs`. See `how_to("icons")` for the full list.

## Mermaid (alternative)

A limited Mermaid subset is also accepted via `data.mermaid`. Only use this if specifically requested: the structured format above is preferred.

```json
add_board_content({
  "type": "flowchart",
  "title": "My Flow",
  "data": {
    "mermaid": "graph TD\nA[Start] --> B{Decision}\nB -->|Yes| C[Done]\nB -->|No| D[Retry]"
  }
})
```

**Supported:** `graph`/`flowchart` declarations (the direction is optional and defaults to `TD`), frontmatter (its `title` becomes text above the chart) and `%%` comments before the declaration or at the end of a line, node IDs with hyphens, dots or any script's letters (`back-order`, `api.v1`), node shapes (`[]`, `()`, `{}`, etc., and Mermaid 11's `A@{ shape: doc, label: "Report" }`, whose shapes a board lacks are rectangles), icon nodes (`A@{ icon: "fa:user" }`, drawn when Whimsical has the icon or a close match, which is reported, as `amazon-lambda` draws `aws-lambda`), image nodes (`A@{ img: … }`, drawn as an image placeholder), normal, thick and dotted links with any end on either side (`-->`, `---`, `<-.->`, `==x`, `o--o`; thick ones are drawn as normal lines), invisible links (`A ~~~ B`) that place nodes without a connector, edge IDs (`A e1@--> B`, whose `e1@{ … }` options are skipped), labels, `subgraph … end` (a `direction` inside one applies when no link crosses its border, as in Mermaid), `style`/`linkStyle`, and classes (`classDef hot fill:#f00`, then `class A,B hot` or `A:::hot`; `classDef default` and `linkStyle default` style every node and link). Colors snap to the nearest theme color, and `font-weight`, `font-style` and `font-size` style labels; other style properties are skipped.

**Labels:** Markdown strings (``A["`**bold** and _italic_`"]``), simple HTML (`<b>`, `<i>`, `<code>`, `<a href>`, `<br>`) and escape codes (`#quot;`, `#9829;`, `&amp;`) are drawn as formatting and characters. A node label's first Font Awesome icon (`fa:fa-car`) goes on its shape when Whimsical has the icon, and icons are removed from the text. Quote a label that holds brackets, parentheses or pipes: `A["Total (EUR)"]`, and write a quote inside it as `#quot;` or `\"`.

**Ignored:** `click` handlers.

## Edit existing flowcharts

Use `edit_flowchart`: insert/delete/update nodes and edges, naming new nodes as above and edges by `from`, `to`, `label`, `color`, `from_endpoint` and `to_endpoint`, plus an optional `id` and `deco` (not `icon`, `bg_deco` or `style`: `dotted-arrow` is `deco:"dashes"`, `thick-arrow` is `deco:"fill"`, `open` is `to_endpoint:"none"`; new edges get an arrow), edit labels by ID, choose `td|lr|bt|rl`, keep a main path straight with `main_path` (connector IDs, or inserted edges' `id`s), and explicitly accept disconnected results with `allow_split:true`. Select any of its shapes by UUID or full base58 ID from fetch. The chart can be on the board's top level or inside one section, frame or group, where new nodes go too; a section grows to hold it, and a frame too small for it refuses (`how_to('edit-diagram')`). Every surviving object keeps its ID. Fetch reads effective kind, color, decoration, text and connector ends/labels.

Input objects, projected objects and write items (indirect, palette and pointer writes included) each have a 500 ceiling. Nested diagrams, shapes inside shapes, charts across containers or in a component or instance, loose/table ends, rewiring through update and reparenting are not supported. Literal text preserves unchanged formatting; losses and removed labels are reported. Layout uses one packed layout solve and an exact survivor/old-centre anchor, without desktop's grid snap, then moves the chart only to keep it inside its section or frame. Failed final sizing/parent checks save nothing; network failures can partially save. Fetch before retrying. See `how_to('edit-diagram')` for fields, resets and label budgets.

## References

Read these when the task needs them:

- `references/edit-diagram.md`: Editing Compound Diagrams
- `references/icons.md`: Icon Reference
- `references/colors.md`: Color Reference
