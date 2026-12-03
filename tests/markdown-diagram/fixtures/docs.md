# A doc with every kind of block

A prompt, which isn't a diagram:

```text
Make a flowchart of place_order in src/checkout.py
```

Python with a return type, which isn't one either:

```python
def total(items) -> int:
    return sum(i.price for i in items)
```

An ASCII diagram drawn with box-drawing characters:

```text
 tasks  ─►  your agent  ─►  tree.json
                               │
                               ▼
                         new Whimsical board
```

An ASCII diagram drawn with plain characters, in a block without a language:

```
client --> api --> db
            |
            v
          cache
```

A Mermaid diagram:

```mermaid
flowchart LR
  A --> B
```

A file tree:

```text
app/
|-- api/
|   `-- orders.py
`-- worker.py
```

Shell output, which isn't a diagram:

```console
$ ls
README.md  docs
```

~~~text
a tilde fence --> with an arrow
another line --> with one
~~~
