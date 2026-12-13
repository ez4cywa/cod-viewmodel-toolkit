# Changelog

All notable changes to this project are documented here.

## [3.7.0] - 2026-12-13

- Add native Maya support for Treyarch **Black Ops 4 (`t8`)** and **Black Ops Cold War (`t9`)**
  viewmodel rigs and animations while keeping existing IW/MW/Vanguard/BO6/BO7 workflows unchanged.
- Automatically detect `weapon:tag_weapon -> viewhands:tag_weapon_right` (and dual-wield
  `tag_weapon` weapon roots) when default joint names are used on rigs without `j_gun`, across
  preflight, single/dual builders, `Import CAST...`, drag-and-drop animation imports, batch
  animation queues, and static SMD exports.
- Zero local `rotate` and `jointOrient` alongside `translate` on parented weapon roots so
  Treyarch viewhands mounts with ~48–49° rest world rotations (`tag_weapon_right` /
  `tag_weapon_left`) no longer bake compensating orientation offsets into the attached weapon.
- Allow single-weapon animation routing when viewhands has no colliding marker joint
  (`viewhands_tag_weapon`), routing `tag_weapon` tracks cleanly to the attached weapon root while
  retaining `protect_translation` guards and `CurveModeOverride` ancestor matching.
- Extend the private CAST 2.01 backend (`utilityAnimationTargets(..., overrideTargets=None)`) so
  dual-wield weapon roots skipped for keying still match `CurveModeOverride` (`tag_weapon` /
  `tag_weapon_le` -> `relative`) for descendant joints such as `tag_clip`; update dual-wield
  shared-curve validation for rigs without a colliding viewhands marker joint.
- Add synthetic and optional real-asset BO4/BOCW regression coverage in
  `tests/verify_treyarch_bo4_bocw_animation.py`. Blender receives version alignment only.

## [3.6.2] - 2026-10-24

- Reset single-weapon animation state (`importReset=True`) when importing a new
  animation CAST after verifying that at least one track matches the current
  scene. Importing a shorter clip after a longer clip now clears prior animation
  curves and notetracks, restores previously animated joints to their saved
  `castRestPosition`, refreshes the timeline range, and updates open standalone
  FBX/SMD export frame fields instead of stitching the two animations together.
- Delete emptied animation curves, restore `castRestPosition` on unkeyed routed
  joints, and rebuild `CastNotetracks` when replacing one side of a dual-wield
  scene in-place.
- Add single-weapon and dual-wield long-to-short animation replacement
  regressions in `verify_animation_read_session.py` and
  `verify_cast_import_gateway.py`.

## [3.6.1] - 2026-10-17

- Remove the default `cast_import:` model namespace from Import CAST and model
  drops. Preserve original names; append digits only on collisions, including
  names that already end in digits. Retain explicit namespace API compatibility.
- Stage each import independently and move only its new nodes by real UUID;
  keep duplicate skeletons, materials and skin connections independent. Restore
  the old scene on failed publication without deleting pre-existing nodes.
- Fix CAST model export merging same-named joints from different DAG branches.
  Map bone parents and vertex influences by full path, uniquely suffix names in
  the output file, and preserve linear / dual-quaternion skinning metadata.
- Reject weighted influences outside the exported skeleton, weighted non-joint
  influences, unsupported blended skinning and ambiguous animated skeleton names
  instead of silently exporting incorrect bones or animation targets.
- Add original-name, numeric-suffix, duplicate-skin independence and complete
  CAST weight round-trip regressions, including sparse influence indices.

- Treat empty optional Mesh/Hair material references as unassigned instead of
  raising `IndexError`. Preserve binary serialization and existing valid,
  missing and unresolved reference behavior in the shared Maya/Blender reader.
- Add binary round-trip contracts and a Maya regression for default materials,
  geometry/skin preservation and no-output attachment; record the serializer patch
  and its exact hash in the third-party notices.

## [3.6.0] - 2026-10-13

- Add a built-in Import CAST menu and fixed-backend model/animation drops,
  without requiring an external CAST plugin. Model imports use fresh namespaces;
  animations require a valid toolkit assembly and retain collision-safe routing.
- Reject malformed/ambiguous, mixed model-animation and instance inputs without
  falling back to an external translator; unrelated file drops remain unchanged.
- Fix material-name qualification in the bundled Maya importer so namespace
  isolation does not reuse or change a root-namespace material.
- Default all four Maya outputs to off. Single/dual/quick builders retain the
  assembly without creating files when no format is selected.
- Migrate only the four saved output choices once; preserve other settings
  and allow subsequent explicit choices to be saved normally.
- Add English/Chinese standalone FBX and SMD export dialogs with explicit
  static/animated mode, frame range and output units.
- Export a scene copy in an isolated Maya worker; preserve the live scene,
  publish only the chosen format and version filenames without overwriting.
- Allow a scene-only result to allocate its first selected outputs later via
  Save Current Result. Batch exporters still require at least one format.
- Add optional-output, CAST import gateway, standalone export and UI regressions.
  MAX output is deferred; Blender behavior and its CAST importer are unchanged.

## [3.5.1] - 2026-10-13

- Resolve the metric export worker's actual core implementation independently
  of Maya's registered language entry and missing module attributes.
- Validate worker dependencies before allocating output files or saving a
  temporary scene; preserve the live scene and existing unit conversion.
- Preflight all release inputs, versions and localization before building
  archives. Clean up this build's outputs on failure without overwriting
  existing packages; retain CLI, archive layout and reproducible timestamps.
- Consolidate common documentation lists and check release versions with
  explicit errors that remain active under Python optimization.
- Detect missing or ambiguous Chinese UI transformations instead of silently
  producing incomplete localized packages.
- Add host-independent build regressions and all Maya runtime Python 3.7
  syntax checks to CI; update the release checklist and contributor guide.
- Maya and Blender CAST backends and import algorithms are unchanged.

## [3.5.0] - 2026-09-24

- Integrate a private Maya CAST 2.01 backend and `CoDToolkitCast` translator,
  independent of any external CAST plugin's load order, module or settings.
- Package the backend in `plug-ins/cod_viewmodel_cast`, with the loader beside
  the toolkit. Do not replace standalone CAST files or distribute `cast.cfg`.
  Source checkouts resolve `third_party/cast` without copying runtime files.
- Share backend implementation and exception-safe operation options between GUI
  and batch workflows. Retain the existing English, Chinese and legacy entries.
- Extend operation-local parsed-document reuse to animation drops/imports;
  the single-animation drop regression reduces physical parses from four to one.
- Reuse the animation time range instead of querying all key times twice.
  The measured 200-bone/240-frame synthetic import median is 18.3% lower;
  this is not a speed claim for all animations or model imports.
- Route single/dual animation through explicit DAG targets instead of temporary
  joint renaming. Cache node/rest/curve lookup per clip and restore nested state
  on errors; retain absolute, relative and additive track semantics.
- Merge upstream 2.01's skeleton-parent export fix and separately fix multiple
  curve-mode override handling. Preserve existing mesh/skin import patches,
  attachment rules, output DQS behavior and error feedback.
- Add private-backend coexistence, target-routing, settings-lifetime and parse
  regressions in Maya 2027. See `docs/RELEASE_NOTES_3.5.0.md` and
  `docs/CAST_BACKEND_BENCHMARK.md` for scope and measurement limitations.
- Blender remains on its patched CAST 2.00 backend; only package versions are
  synchronized, with no Blender import/export algorithm changes.

## [3.4.3] - 2026-09-24

- Further reduce Maya CAST import buffer allocation without changing UV tables,
  normals, colors, topology or skin weights.
- Reuse parsed documents within one attachment operation and release them on
  success/error; count preflight face health using unique indices for healthy meshes.
- Add alternating 3.4.2/current benchmarks with scene equivalence checks, cache
  lifetime/invalidation checks, and malformed-face diagnostic comparisons.
- See `docs/CAST_IMPORT_OPTIMIZATION.md` for measurements and validation.
- Blender functionality is unchanged; package versions remain synchronized.

## [3.4.2] - 2026-09-23

- Speed up Maya model attachment by writing CAST skin weights in bounded API
  blocks instead of one command per vertex. Preserve influence mapping, duplicate
  influence accumulation, non-normalized weights and rigid-mesh behavior.
- Remove completion dialogs from single, quick, dual and batch attachment.
  Keep error dialogs, partial export failures, and unsaved-scene confirmation.
- Verify Maya 2027 loading, attachment, weights and animation regression paths.
- Blender behavior is unchanged; release versions remain synchronized.

## [3.4.1] - 2026-09-12

- Fix Maya CAST animation drops failing with `NameError: __file__` in the
  registered plugin. Resolve the units module from the recorded plugin path;
  cover single and dual drops without importing a second core module in tests.
- Blender functionality is unchanged; package versions are synchronized.

## [3.4.0] - 2026-09-11

- Optional ft-to-meter output copies for Maya and Blender, with original behavior as the default.
- Native meter scenes, numeric-meter CAST/SMD, correctly sized FBX, conversion reports and repeat-export protection. Maya FBX retains centimeter storage metadata; see `docs/OUTPUT_UNITS.md`.
- Preserve source scenes and foot-valued inputs. Fix Maya repeated clip imports when existing animation curves are reused.

## [3.3.0] - 2026-09-11

- Renamed the cross-platform project to CoD Viewmodel Toolkit, focused on
  Call of Duty first-person CAST workflows. Maya loader filenames, commands
  and saved settings remain compatible.
- Added an independent Blender 5.2+ edition using pinned upstream CAST 2.00:
  single/dual assembly, routed skeletal animation, sequential/simultaneous
  playback, single-side replacement and reference-pose translation compensation.
- Added scoped BLEND/CAST/FBX/SMD exports, per-format directories, versioned
  outputs and cancellable batch queues with per-item failure reports.
- Patched Blender CAST combined-file animation targeting and segment-scale
  export. Added a scoped double-precision FBX rotation adapter for near-90°
  CoD skeleton orientations; documented receiving-side DQS requirements.
- Added native English Blender panels, Chinese/English guides, synthetic
  regressions, real single-weapon round-trip checks and backend hash checks.
- Release ZIPs now identify platform and language: Maya EN, Maya ZH-CN,
  Blender EN. Blender packages do not include or require Maya.

## [3.2.0] - 2026-09-11

- Updated the bundled Maya CAST translator to upstream v2.00, retaining
  batch-mode support, UV fallback, and per-operation option isolation.
- Matched model and animation preflight names to CAST v2.00 normalization;
  fixed hyphen and curve-mode override handling and reject name collisions.
- Resolve the bundled translator in both source checkouts and release packages.
- Unified temporary CAST preference handling and shared native UI builders.
- Grouped source files, joint mapping, output formats, and scene actions;
  added resizable scrolling forms with persistent primary actions.
- Added descriptive accessible names, visible keyboard focus, larger controls,
  wrapping labels, disabled unselected output folders, and queue empty feedback
  in both English and Simplified Chinese.
- Added CAST v2.00 special-name integration and interactive UI regression checks.

## [3.1.0] - 2026-09-06

- Fixed simultaneous one-frame dual animations being rejected after Maya
  expanded the zero-duration time-slider range, while keeping CAST, SMD, and
  FBX exports limited to the real animation frame.
- Rewrote About as a structured capability summary covering single/dual
  workflows, batch/export behavior, DQS, compatibility, and dual-wield scope.
- Added single-weapon animation queues and explicit left/right dual-animation
  pair queues in the English and Simplified Chinese interfaces.
- Added independently selected animated MA, CAST, FBX, and skeletal SMD
  outputs with separate folders, versioned names, progress, and cancellation.
- Use DQS skinning for both batch workflows and preserve it in MA/FBX/CAST.
- Preserve the assembled rest model for animated CAST exports instead of
  rebinding a posed mesh, and explicitly sample multi-axis rotation before
  CAST/FBX conversion while restoring the original scene curves afterward.
- Isolated every clip/pair to prevent leftover keys; record per-format and
  per-item failures without stopping subsequent jobs.
- Preserved dual simultaneous/sequential modes and reference-pose compensation;
  original builder model-export behavior remains unchanged.
- Added generated-fixture Maya regression coverage, including animated FBX
  round trips, queue deduplication, same-name collision handling, and failure continuation.
- Prefer a release package's adjacent CAST translator when no CAST plugin is
  already loaded, allowing self-contained installs without overwriting Maya's
  existing CAST files.

## [3.0.3] - 2026-09-04

- Added optional reference-viewhands rest-pose compensation for dual-wield
  target translation tracks.
- Limited compensation to CAST `relative` and `additive` translation axes;
  absolute tracks, rotations, weapon roots, and skin binding stay unchanged.
- Persisted reference paths and per-side offsets for validation and animation
  replacement while retaining compatibility with older dual-scene metadata.
- Added English and Simplified Chinese UI controls, documentation, and Maya
  regression coverage.

## [3.0.2] - 2026-09-04

- Fixed dual-wield validation rejecting scenes whose rig and animation
  metadata was complete but whose optional output bookkeeping was absent.
- Prevented interrupted dual-wield builds from persisting metadata before
  both weapon sides pass their initial animation and attachment validation.
- Added Maya regression coverage for incomplete dual-output metadata.

## [3.0.1] - 2026-09-04

- Fixed the Simplified Chinese file and folder browsers failing with
  `unhashable type: 'list'` after a selection.
- Limited localized return-value mapping to confirmation dialogs, while
  preserving Maya file-dialog path lists unchanged.
- Added a Maya regression test for localized file-dialog list results.

## [3.0] - 2026-09-03

- Renamed the product to Maya Viewmodel Weapon Toolkit.
- Added the `viewmodelWeaponToolkit` command while retaining `attachGun`.
- Added a legacy `attach_gun.py` loader for existing Maya installations.
- Added duplicated-weapon dual-wield assembly.
- Added simultaneous and sequential left/right animation composition.
- Added per-side animation replacement and persistent dual-scene metadata.
- Added collision-safe CAST animation drag and drop.
- Prevented CAST's global `Import Resets Scene` option from deleting the
  first animation when composing or replacing dual-wield clips.
- Added independently selectable Maya ASCII, CAST, SMD, and FBX outputs.
- Added output validation and JSON manifests.
- Added a separately loadable Simplified Chinese UI entry point backed by the
  same implementation and kept the release version at `3.0`.
- Documented Maya 2022 in Python 3 mode as the minimum compatibility target,
  while retaining Maya 2025, Python 3.11.4, CAST 1.99, and Windows as the
  verified release environment.
- Bundled a documented project-patched CAST Maya translator based on upstream
  v1.99, including its unmodified serializer and upstream MIT license.
