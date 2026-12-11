---
name: finding-files
compatibility: "Needs the Whimsical MCP server (https://mcp.whimsical.com/mcp) connected: its tools do the work."
description: "Find, browse and read files in a Whimsical workspace: search, folders and teams, reading boards, docs and images with fetch, and moving, copying or renaming files. Use when the user refers to an existing board, doc or folder, or asks what is in their workspace."
---

# Finding Files, Folders, and Channels

These are the Whimsical MCP server's tools. Where this guide says `how_to("<topic>")`, read the reference of that name below if this skill has one, or call the `how_to` tool.

## Workspace layout

A workspace contains three kinds of **section**, each a container you can browse and create inside:

- **Private**: your personal section.
- **Shared**: shared with the whole workspace.
- **Channels**: one section per channel you belong to (e.g. "Trips", "Marketing").

Whimsical shows teams as **channels**, so users say "channel", while the API still says "team" (`filter: "teams"`, team ids). A channel **is** a section, not a separate workspace: "the Trips channel" lives _inside_ a workspace. Inside any section sit **folders** and **files** (boards, docs). Every section, folder, and file has an id you can pass as `folder_id` (to browse) or `parent_id` (to create).

## Browse everything

```json
get_resources({})
```

Lists Private, Shared, and every channel, with the folders and files inside each. Each row leads with its id.

### Tree pages

`get_resources` walks depth-first (preorder), with siblings sorted by UUID. `depth` is 1..5 (default 2);
`limit` is 1..500 new items per section page (default 500). A `depth` or `limit` over its maximum is lowered
to it, and the reply ends with a line saying so. Replies always print `truncated: true/false`
within that depth. A depth boundary alone is not truncation, and exactly 500 items need not be truncated.
A page also ends early once it has read 64 folder lists, counting the ones a cursor re-reads, with fewer rows than `limit`.
When more rows remain, copy the exact `Next page: get_resources(...)` call. Workspace browsing prints a
separate continuation for each overflowing section, using its `folder_id`.

Repeat `folder_id`, `depth` and `include_metadata` with `cursor`; `limit` may change. Later pages repeat
needed ancestors marked as context, not new rows. Each folder on the cursor's path is re-read; if one
has children added, removed, moved in/out or changed in type, the cursor is refused, so start again without it. Renames and edits keep cursors valid, as does moving the root folder itself. A root that is trashed or becomes inaccessible refuses the cursor. Folders finished
on earlier pages aren't re-read, so later changes there won't show.

Folders with more than 10,000 readable children return only a partial, unpageable child list in the
fetched order, up to the page's `limit`. A warning identifies the folder; the children it lists are
shown without their contents, and the rest are omitted. No cursor points into it: continuation skips to the next sibling.
A folder you can see but not open, such as a password-protected one, is listed without its contents,
with a warning naming it. Later pages keep a partial warning, even on the last page. Browse a subfolder
or use `search` instead.
Folder `fetch` uses the same 500-item cap at depth 1 and prints a `get_resources` continuation when possible.

## "Find the file about X in the Y channel"

1. **Resolve the channel name to an id:**

   ```json
   get_resources({"filter": "teams"})
   ```

   Returns each channel as `<id>  <name>`. Pick the id whose name matches "Y".

2. **Browse that channel:**

   ```json
   get_resources({"folder_id": "<channel id>"})
   ```

   Lists the folders and files under the channel. Raise `depth` (max 5) to go deeper.

   If the channel is large, search by name instead: `search` also matches section and channel names:

   ```json
   search({"query": "X", "mode": "files"})
   ```

3. **Open the file** with its id:

   ```json
   fetch({"id": "<file id>"})
   ```

## Search result limits

`search({"query":"roadmap", "limit":100})` requests up to 100 ranked matches; the default is 50,
and `limit` is an integer from 1 to 100. A larger one reads 100, and the reply says so in `warnings`.
When the returned count equals the requested limit, the reply warns that more may match, alongside
any search-index warning. This is not proof that more results exist. There is no search cursor:
refine the query, choose `mode:"files"`, or narrow the creation/update date bounds.

## Create inside a channel or folder

Pass the section, folder, or channel id as `parent_id`:

```json
create_resource({"resource_type": "board", "title": "Itinerary", "parent_id": "<Trips channel id>"})
```

When the user doesn't name a folder or channel to create it in:

1. If they ask for a shared or public file or folder, create it in the Shared section (everyone's channel; its id is the Shared row of `get_resources({})`).
2. If they ask for a private one, omit `parent_id`.
3. Otherwise, if `get_user_view` shows a folder or channel open, create it there.
4. Otherwise omit `parent_id`, which creates it in your Private section.

An open board or doc doesn't count as a place to create in.

## Move a file into a folder

`move_resource` takes the item and its destination, both as ids from `get_resources` or `search`:

```json
move_resource({"id": "<file id>", "parent_id": "<Archive folder id>"})
```

Use it to tidy a workspace or archive finished work: create the destination
folder first if it does not exist yet, then move each file into it.

The destination has to be something that holds files: a folder, a multipage
(a file with pages), a section, or a channel. A doc and a board are not destinations, and the
item and the destination have to be in the same workspace.

To put a file _inside_ a doc rather than beside it, that is a doc edit, not a
move_resource: use `edit_doc` with an `insert_nest` operation.

## Copy a file or folder

`copy_resource` makes a copy of a board, doc, folder or multipage, with everything in it, as the app's Duplicate does:

```json
copy_resource({"id": "<file id>"})
```

Without `parent_id` the copy goes into the same folder as the original, titled "<title> (copy)". Pass `parent_id` to
copy somewhere else (it goes at the end there, or at the end of a doc), and `title` to name the copy:

```json
copy_resource({"id": "<folder id>", "parent_id": "<Archive folder id>", "title": "Q3 plans"})
```

The copy is made at once; its contents are copied in the background, usually within seconds, longer for a large folder.
Until then `fetch` and `get_resources` say it is still being copied and edits to it are refused, so wait a moment before
reading or editing it. Sharing settings are not copied, and the original and the destination have to be in this
workspace.

Comments are copied only with `"copy_comments": true`, as the app's Copy to with Copy comments on, and only when you can
comment on the original; otherwise the copy is made without them. Inside a folder, anything you can only view is copied
without its comments. The reply says whether they were copied.

## Rename a file or folder, or change its icon

`update_resource` changes the title, icon or icon color of a board, doc, folder or multipage; what you don't pass stays
as it is:

```json
update_resource({"id": "<file id>", "title": "Q3 roadmap", "icon": "spaceship", "icon_color": "blue"})
```

`icon` takes an icon name, as `how_to({domain:{type:'icon', query:'...'}})` finds them; a near miss is corrected and the
reply says so. `icon_color` is one of silver, blue, whimsy-blue, dark-purple, purple, green, dark-green, brown,
pale-red, red, orange and yellow. `create_resource` takes the same `icon` and `icon_color` for a new file.

The title is used as written, on one line; markdown and emoji shortcodes stay text. Renaming a doc
changes its title, and comments on the words that stay keep their place. A locked file, one in the
trash and a library can't be changed. Board objects and doc blocks have no title of their own:
change their text with `edit_board` or `edit_doc`. Channels and sections are renamed in Whimsical.

## What changed in a file

`get_history` reads a board's or doc's edits, comments included. The default timeline lists edit sessions,
newest first: one person's edits with at most 10 minutes between them, each change a line with `+`, `~` or `-`,
the kind, the id and the text. Their edits through MCP are a session of their own, named "via MCP".

```json
get_history({"id": "<file id>", "since": "2026-11-01T00:00:00Z", "author": "dāvis@example.com"})
```

`view: "diff"` gives each item's net change between `since` and `until`, and who touched it. An object, block or
row id, or a link to one, narrows the history to that item and its comments. History older than the workspace's plan
allows (7 days on Free, 90 on Pro) isn't returned, and the reply says where it starts. On a very busy file only the
newest 25,000 edits are read; the reply says when it stopped there.

## Tips

- A channel name like "Trips" is not an id: always resolve it first with `get_resources({"filter": "teams"})`.
- `folder_id` accepts a folder, section, or channel id: anything that holds files. The same ids work as `move_resource`'s `parent_id`.
- Don't confuse a channel with a workspace: channels are sections within the workspace this connection is bound to; `get_resources({"filter": "teams"})` lists them.

## References

Read these when the task needs them:

- `references/fetch.md`: Reading Content with Fetch
