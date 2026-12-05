# Workspace Rules — RAG ENG

## Automatic Structural Flow Updates

Every time a folder is created or a file is added, moved, or removed in this workspace, you MUST automatically update all structural documentation inside `strutural flow info/` in the same task:

1. [`strutural flow info/structural_flow_diagram.html`](strutural%20flow%20info/structural_flow_diagram.html) — Update the `TREE` data object with the new folder/file node (`id`, `name`, `path`, `category`, `badge`, `tech`, `desc`, and `children`).
2. [`strutural flow info/structural_flow_info.md`](strutural%20flow%20info/structural_flow_info.md) — Update the directory structure tree, pipeline flow diagram (if applicable), and folder/file tables.
3. [`strutural flow info/structural_flow_info.json`](strutural%20flow%20info/structural_flow_info.json) — Update the `folders` array (and `pipeline_flow` if a new pipeline stage is introduced).
