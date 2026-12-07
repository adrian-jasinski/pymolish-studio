# Commands of the pymolish plugin that are not here

[Roadmap](../../PLAN.md) · [Plan 12, the port](12-native-commands.md) ·
listed 2026-12-07 on the user's request

The [pymolish plugin](https://github.com/adrian-jasinski/pymolish) (0.1.27,
`b970e67`, the copy in `~/code/pymolish`) documents 58 commands in
`docs/commands/`. Each name was looked up in the command table
(`cmd.keyword`) of pymolish-studio 4.103.0: **16 are here under the same
name, 42 are not.** Of those 42, 21 have nothing here that does their job
and 21 are done by something else. The stand-ins come from the triage of
plan 12; that each exists was checked, that it behaves like the plugin's
command was not.

Here under the same name: `color_group_with_gradient`, `color_plddt`,
`copy_group`, `export_objects`, `fetch_by_uniprot`, `fetch_fold`,
`fetch_uniprot_ligands`, `group_disable`, `group_enable`, `group_next`,
`group_previous`, `list_uniprot_structures`, `load_files`, `load_smiles`,
`search_sequence`, `sort_group`.

## Nothing here does this (21)

| Family | Command | What it does in the plugin |
| --- | --- | --- |
| Groups | `copy_group_objects` | Copy explicitly listed objects into a new group with renamed members |
| Groups | `create_sorted_group` | Create a new group whose members are sorted alphabetically |
| Groups | `group_info` | Display metadata and sorting status for a group |
| Groups | `group_status` | Report enabled/disabled state of objects in a group or pattern |
| Groups | `group_toggle` | Toggle visibility of objects in a group or matching a pattern |
| Groups | `list_group_copies` | Find all copies of objects belonging to a group |
| Groups | `list_merged_objects` | List all objects that contain a merged structure |
| Groups | `merge_to_group` | Merge a structure into every object in a group |
| Groups | `merge_to_objects` | Merge a structure into specific objects |
| Groups | `sort_all_groups` | Sort objects in every group alphabetically |
| I/O | `export_byres_to_csv` | Write residues of a selection (chain, resname, resid) to CSV |
| I/O | `list_loadable_files` | Preview files that would be loaded without loading them |
| Structure | `list_objects_with_prefix` | List objects whose names start with a given prefix |
| Visualization | `list_cartoon_palettes` | List the secondary-structure color palettes |
| Meta | `pymolish_categories` | List categories with command counts |
| Meta | `pymolish_install_deps` | Install optional dependencies into PyMOL's Python |
| Meta | `pymolish_list` | List all registered commands, optionally by category |
| Meta | `pymolish_logo` | Show or hide the logo and version overlay in the viewer |
| Meta | `pymolish_reload` | Reload the plugin in place |
| Meta | `pymolish_search` | Search commands by name, description or tags |
| Meta | `pymolish_upgrade` | Install the newest plugin ZIP from GitHub |

## Not here by name, done by something else (21)

| Family | Command | What does it here |
| --- | --- | --- |
| Groups | `extract_chain_from_group` | `extract_chain` |
| Groups | `extract_chains_from_group` | `extract_chain` (takes several chains) |
| I/O | `export_by_pattern` | `export_objects` with a name pattern |
| I/O | `export_group` | `export_objects` with a group |
| I/O | `load_recursive` | `load_files` with `recursive=1` |
| I/O | `paste_smiles` | Build > From SMILES; the field starts with the clipboard text. No Ctrl+V in the viewer. |
| Selection | `ions` | the selector `inorganic`, as in `select ions, inorganic` |
| Selection | `water` | the selector `solvent` |
| Structure | `cluster_ligands_by_position` | `cluster_ligands` |
| Structure | `cluster_ligands_from_group` | `cluster_ligands` |
| Structure | `multialign` | `extra_fit`; the plugin's table of RMSD statistics was not compared |
| Structure | `remove_ions` | `remove inorganic`, and the cleanup rows of step 13 |
| Structure | `remove_metals` | `remove metals` |
| Visualization | `color_group_with_palette` | `palette` (step 11) |
| Visualization | `color_secondary_structure` | C > by ss in the menus (`util.cbss`) |
| Visualization | `list_available_palettes` | `palette` and its toolbar menu |
| Visualization | `register_extended_colors` | `palette` |
| Visualization | `ui_scale` | the scale button of the toolbar |
| Visualization | `ui_scale_reset` | the scale button of the toolbar |
| Meta | `pymolish_help` | `help` |
| Meta | `pymolish_version` | `get_version`, and the About box |

Nothing was ported in this run. Say which of the first table you use and
it becomes a slice of its own.
