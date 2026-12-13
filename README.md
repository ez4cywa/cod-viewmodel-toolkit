<div align="center">

# CoD Viewmodel Toolkit

**Assemble viewhands and weapons. Compose animations. Export from Maya or Blender.**

A local toolkit for Call of Duty first-person CAST models and skeletal animations.

[![Release](https://img.shields.io/github/v/release/ez4cywa/cod-viewmodel-toolkit)](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/latest)
[![Static checks](https://github.com/ez4cywa/cod-viewmodel-toolkit/actions/workflows/static-checks.yml/badge.svg)](https://github.com/ez4cywa/cod-viewmodel-toolkit/actions/workflows/static-checks.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[**Download**](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/latest) · [Maya guide](docs/MAYA.md) · [Blender guide](docs/BLENDER.md) · [Changelog](CHANGELOG.md) · [Report an issue](https://github.com/ez4cywa/cod-viewmodel-toolkit/issues/new/choose)

[**简体中文**](README.zh-CN.md) · English

</div>

## What you can do

| Task | Toolkit workflow |
| --- | --- |
| Attach a weapon to viewhands | Parent weapon `j_gun` to the hand rig's `tag_weapon` and zero the weapon's local translation without freezing joints. |
| Assemble dual wield | Duplicate one weapon for the left/right tags; play two clips simultaneously or sequentially. |
| Change one side's animation | Replace the left or right clip without rebuilding the assembly. |
| Import CAST directly in Maya | Use the built-in **Import CAST...** entry for isolated models or safely routed animation, without a separate CAST plugin. |
| Correct an offset caused by a different rest pose | Supply compatible reference viewhands to compensate relative/additive weapon-tag translation tracks. |
| Export a set of animations | Queue single clips or explicit left/right pairs, choose formats and separate folders, and inspect per-item JSON reports. |
| Export one current-scene file in Maya | Use the standalone FBX/SMD menu, choosing static or animated content without rebuilding the assembly. |
| Deliver meter-scaled assets | Optionally convert output copies from assumed feet to meters; keep the source files and working assembly unchanged. |

Maya includes a private, project-patched [CAST 2.01](https://github.com/dtzxporter/cast/releases/tag/v2.01) backend; Blender retains its project-patched CAST 2.00 backend and does not require Maya. Models, animations and textures are supplied by you; no game assets or host applications are bundled.

```mermaid
flowchart LR
    H[Viewhands CAST] --> A[Single or dual assembly]
    W[Weapon CAST] --> A
    A --> C[Apply or replace clips]
    L[Animation CAST files] --> C
    C --> E[Choose formats and output units]
    E --> N[MA or BLEND scene]
    E --> X[CAST / FBX / SMD]
    E --> J[JSON verification report]
```

## Download and install

Current release: **3.7.0**. Maya now supports Treyarch **Black Ops 4 (`t8`)** and **Black Ops Cold War (`t9`)** viewmodel rigs and animations alongside IW/MW/BO6/BO7: automatic `tag_weapon -> tag_weapon_right` (and dual `tag_weapon`) detection, local `rotate` and `jointOrient` zeroing on attachment to prevent ~49° tilted weapon roots, animation routing without requiring a colliding viewhands marker joint, and independent `CurveModeOverride` ancestor routing in the private CAST 2.01 backend for dual-wield BO4 rigs. Blender receives version alignment. [Release notes](docs/RELEASE_NOTES_3.7.0.md).

| Host | English ZIP | 简体中文 ZIP | Runtime |
| --- | --- | --- | --- |
| Maya | [Download](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/download/3.7.0/cod-viewmodel-toolkit-3.7.0-maya-en.zip) | [下载](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/download/3.7.0/cod-viewmodel-toolkit-3.7.0-maya-zh-CN.zip) | Maya 2027 / Windows is the current verification host; Maya 2025 was verified in prior releases; targets Maya 2022+ in Python 3 mode. |
| Blender | [Download](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/download/3.7.0/cod-viewmodel-toolkit-3.7.0-blender-en.zip) | [下载](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/download/3.7.0/cod-viewmodel-toolkit-3.7.0-blender-zh-CN.zip) | Requires Blender 5.2+; Windows Blender 5.2.1 LTS is the package verification host. |

Download a **platform/language ZIP**, not GitHub's automatically generated “Source code” archive. [SHA-256 checksums](https://github.com/ez4cywa/cod-viewmodel-toolkit/releases/download/3.7.0/SHA256SUMS.txt) are included in the release. Python runs inside the selected host; no separate Python installation is needed for normal use.

### Maya

1. Save your work and close Maya before upgrading. Back up existing plugin files; keep your personal `cast.cfg` unchanged.
2. Extract the ZIP and copy **all files and folders** from `plug-ins` into a directory on `MAYA_PLUG_IN_PATH`. Keep `cod_viewmodel_units.py`, `cod_viewmodel_exports.py`, `cod_viewmodel_cast_backend.py` and the complete `cod_viewmodel_cast` folder beside the core file. Do not overwrite an independently installed `cast.py`, `castplugin.py` or `cast.cfg`.
3. Open Maya's Plug-in Manager. Load `viewmodel_weapon_toolkit.py` for English, or `viewmodel_weapon_toolkit_zh_CN.py` for Chinese. Enable only one language entry point.
4. Open **CoD Viewmodel Toolkit** / **CoD 视角模型工具包** in the main menu.

Upgrading from Attach Gun? The legacy `attach_gun.py` and `attachGun` command remain supported. See [installation and compatibility](docs/MAYA.md#installation) before switching entry points.

The toolkit registers its own `CoDToolkitCast` translator. No separate CAST plugin is required for the toolkit's imports. An existing external CAST plugin may remain installed: its version and preferences no longer select the toolkit's backend. Load only the toolkit entry point, not the nested `cod_viewmodel_cast/castplugin.py`. Source checkouts can load their entry point directly without copying files from `third_party`.

### Blender

1. In **Edit → Preferences → Add-ons → Install from Disk**, select the Blender ZIP directly.
2. Enable **CoD Viewmodel Toolkit**, then press `N` in the 3D Viewport and open **Viewmodel**.
3. To switch languages, disable the old edition before installing the other; both use the same module name and do not change Blender's global language.

See the [Blender guide](docs/BLENDER.md) for assembly selection, scene behavior and Python API examples.

## Quick start

Prepare model-only viewhands and weapon CAST files, plus animation-only clips when needed. Texture files should remain available at their referenced paths.

| Goal | Maya | Blender |
| --- | --- | --- |
| First assembly | Open the single-weapon builder, choose viewhands and weapon, check inputs, optionally select outputs and build. | Choose **Single Weapon**, fill the model paths, run **Check Inputs**, then **Build Assembly**. |
| Import a CAST model | Use **Import CAST...**, or drop one model-only CAST with **Built-in CAST Drag and Drop** enabled. This does not attach the model. | Use the toolkit builder to assemble model inputs. |
| Animate one weapon | Use **Import Animation Safely...**, or drop a pure-animation CAST into a valid toolkit assembly. | Select the toolkit armature and apply the selected clip. |
| Assemble dual wield | Open the dual builder; choose one weapon and left/right clips, then simultaneous or sequential playback. | Choose **Dual Wield**, supply both clips and select playback mode. |
| Replace a dual clip | Use **Replace Left Clip... / Replace Right Clip...** in the dual window. | Select the toolkit armature and use **Replace Left / Replace Right**. |
| Export multiple clips | Use **Single Animation Batch... / Dual Animation Batch...**. | Use **Animation Batch**, then **Start Batch Export**. |
| Export one file | Use **Export FBX... / Export SMD...**, then choose static/current animation, frame range and units. | Choose the selected assembly's output formats and export. |

Maya's **Import CAST...** and built-in model drops keep source names, without `cast_import:`. If a name is already used, only a number is appended: `j_gun` → `j_gun1`, or `bone7` → `bone71`. Repeated models keep independent bones, materials and skin links; internal temporary isolation leaves no namespace in the scene. Imports do not zero bones or attach them. Explicit Python API `namespace` arguments remain supported. Animation-only files require a valid single/dual toolkit assembly; the gateway does not guess targets on an ordinary skeleton. Mixed model/animation and instance containers are rejected: supply separate model-only inputs and animation-only clips. With **Built-in CAST Drag and Drop** enabled (default), unsupported, malformed or multi-file CAST drops are rejected without falling back to another importer. Disabling it restores Maya's default drop behavior. Maya's ordinary **File → Import** and an external `Cast` translator are not covered by this gateway. See the [CAST import guide](docs/MAYA.md#import-cast-without-a-separate-plugin).

Maya batch jobs start from isolated scenes; save the current scene when prompted. Blender builds a dedicated assembly collection and exports the selected assembly rather than unrelated scene objects. Blender's supported animation workflow uses the toolkit panel; Maya's built-in external-drop behavior is not a shared cross-platform feature.

## Outputs and skinning

The table describes **animated export**. Maya builders default to no disk outputs. Select formats to save an assembly, or use **Export FBX... / Export SMD...** for one static/animated file without rebuilding. Animation batch export writes every selected format. Blender exports animation when the selected toolkit assembly has it.

| Format | Contents | DQS behavior |
| --- | --- | --- |
| MA / BLEND | Native scene or scoped assembly with skinning and animation | Preserves native DQS / Preserve Volume settings. |
| CAST | Assembled model and baked skeletal animation | Writes `quaternion` skinning metadata; the receiving importer must support it. |
| FBX | Skinned model and baked skeletal animation | Maya animation exports retain DQS. Blender FBX does not enforce it: enable **Dual Quaternion / Preserve Volume** in the receiving application. |
| SMD | Animated export: skeleton and animation only, no mesh | Does not encode DQS, bone scale or frame rate; configure the receiving application. |
| JSON | Inputs, verification, output paths, warnings and batch results | Inspection report, not a scene or animation format. |

Maya animation exports explicitly set DQS; standalone exports apply it to the worker copy, preserving the live scene. Pure static Maya exports do not force that conversion. Existing files are not overwritten: Maya uses version suffixes such as `_v001`, Blender `_001`. Each enabled format can use its own folder.

For Maya CAST exports, bone identity uses the full DAG path, so same-named bones in different branches do not collapse into one influence. Duplicate names receive numeric suffixes only in the exported file; scene names and weights are not renamed or merged. The exporter writes the current linear or quaternion skinning method instead of silently dropping DQS metadata.

**Units:** default **Keep original**. **Meters (input: ft)** assumes the source distance values are feet and applies `1 ft = 0.3048 m` to output copies. This is not automatic unit detection. Maya FBX may retain centimeter storage metadata while preserving the converted physical size. See [output units](docs/OUTPUT_UNITS.md) before applying another scale conversion.

## Skeletons and scope

- Single weapon: weapon `j_gun` attaches to viewhands `tag_weapon`. The **weapon root** is zeroed, not the hand rig's mount offset.
- Dual wield: viewhands need `tag_weapon_left/right`. The toolkit duplicates the **same weapon skeleton**; it does not merge two unrelated weapon rigs.
- Simultaneous mode uses the right clip for shared root/torso tracks. Sequential mode places the clips in consecutive ranges; paired clips must have matching frame rates.
- Reference-pose compensation requires compatible tag parents and affects relative/additive translation only; it is not general animation retargeting.
- Skeleton naming and source data determine compatibility. Support is not guaranteed for every Call of Duty title or extractor.
- Blender composes skeletal animation; blend-shape animation is skipped, and CAST IK/constraints/hair are disabled in this workflow. Textures remain external references.

Detailed behavior: [Maya guide](docs/MAYA.md) · [Blender guide](docs/BLENDER.md).

## Common questions

**Why is `tag_weapon` translation nonzero?** It positions the hand rig's mount relative to its parent. The attachment check concerns weapon `j_gun` under that tag, whose local XYZ translation should be zero. Do not zero the tag just to clear its displayed values.

**Maya rejects a dropped animation with `NameError: __file__`.** Update the complete plugin set to 3.4.1 or later and restart Maya. This registered-plugin path-resolution issue was fixed in 3.4.1. If another error appears, include its full Script Editor traceback in an issue.

**A dual scene fails through the ordinary single-weapon animation menu.** Use **Import CAST...**, which routes the side from the filename/track signature, or the dual window's explicit left/right replacement controls. The single-weapon attachment validator is not the dual-scene entry point.

**One weapon moves but floats away from the hand.** First check the import entry: use **Import CAST...**, **Import Animation Safely...** or enabled built-in drops. An external `Cast` import can target the wrong same-named `j_gun`; ordinary Maya imports are not redirected. Also check whether the animation was authored against a different viewhands rest pose. A compatible reference model can compensate tag translation; blindly zeroing bones cannot replace these checks.

**The FBX deforms differently after importing.** Check DQS / Preserve Volume in the receiving app, especially for Blender FBX. For frame-by-frame comparisons in Blender, use animation offset `0`; also verify units and frame rate.

**Some animation tracks have no matching bone.** Extra tracks such as `j_gripsafety` can be skipped with a warning. A warning is not proof the entire import failed; inspect the remaining keys and the result report.

**What improved in 3.5.0?** GUI and batch operations share the same private backend and operation-local options. A tested single-animation drop now parses its CAST file once instead of four times. Animation targets use full DAG paths, with lookup caches discarded after each clip. This parse count is not a promise of a fixed speedup; see [measurements](docs/CAST_BACKEND_BENCHMARK.md). Attachment rules, output skinning and error dialogs are unchanged; successful attachment still has no completion dialog.

## Build and verify

For contributors; normal installation uses the ZIPs above. Run from the repository root:

```powershell
git clone https://github.com/ez4cywa/cod-viewmodel-toolkit.git
cd cod-viewmodel-toolkit
python tests/verify_vendored_cast.py
python tests/verify_empty_material_references.py
python tests/verify_cast_import_names.py
python tests/verify_vendored_blender_cast.py
mayapy tests/verify_plugin_identity.py
mayapy tests/verify_private_cast_backend.py
mayapy tests/verify_cast_v201.py
mayapy tests/verify_animation_read_session.py
mayapy tests/verify_maya_drop_module_path.py
mayapy tests/verify_cast_import_gateway.py
mayapy tests/verify_cast_duplicate_names.py
mayapy tests/verify_skin_weight_roundtrip.py
mayapy tests/verify_optional_outputs.py
python tests/verify_standalone_exports.py
python tests/verify_standalone_export_ui.py
mayapy tests/verify_standalone_export_host.py
python scripts/build_release.py ../release-output
```

`mayapy` is Maya's Python executable; use its full path if it is not on `PATH`. The build command produces **four** platform/language ZIPs and refuses to overwrite existing archives. Source installation details are in the [Maya](docs/MAYA.md#installation) and [Blender](docs/BLENDER.md#install) guides.

GitHub Actions checks source syntax, every Maya runtime file's Python 3.7 syntax, backend integrity, standalone export/UI contracts, release-build failures, localization, package layouts and reproducible archives. It does **not** run Maya or Blender. Host verification is recorded in the [current release notes](docs/RELEASE_NOTES_3.7.0.md) and [release checklist](docs/RELEASE_CHECKLIST.md); prior [backend measurements](docs/CAST_BACKEND_BENCHMARK.md) and [metric output records](docs/VERIFICATION_3.4.0.md) remain available. Maya 2022 compatibility is a syntax/API target, not a full host regression run.

## Project layout

```text
plug-ins/                         Maya core, language entry points and units
blender/cod_viewmodel_toolkit/     Blender assembly, animation, export and UI
third_party/                      Pinned CAST backends, licenses and patches
scripts/                          Release packaging and Blender localization
tests/                            Host checks and synthetic fixture regressions
docs/                             Platform guides and verification records
```

## Contributing and license

Report bugs through [Issues](https://github.com/ez4cywa/cod-viewmodel-toolkit/issues/new/choose) or submit a pull request. Include the toolkit version, host version, workflow, full error and expected result. Prefer synthetic or shareable reproduction files; the public repository does not distribute game assets. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

The toolkit uses the [MIT License](LICENSE). Thanks to [dtzxporter/cast](https://github.com/dtzxporter/cast) for the upstream format and translators. Bundled backends contain project-specific patches and are not unmodified upstream releases: [Maya patches](third_party/cast/PATCHES.md), [Blender patches](third_party/cast_blender/PATCHES.md), [third-party notices](THIRD_PARTY_NOTICES.md).
