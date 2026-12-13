# 3.7.0 — BO4 / BOCW 视角骨骼与动画导入适配

为 Maya 工具包新增 Treyarch **Call of Duty: Black Ops 4（`t8`）** 与 **Call of Duty: Black Ops Cold War（`t9`）** 视角武器挂载与 `.cast` 动画导入支持，同时保持既有 MW19 / MWII / MWIII / Vanguard / BO6 / BO7 流程 100% 兼容。Blender 本次仅同步版本号，未改动算法。

## 原因与适配内容

### 1. Treyarch BO4 / BOCW 骨骼挂点自动识别

MW / BO6 / BO7 的标准挂接为武器 `j_gun` -> 手臂 `tag_weapon`（且手臂内含同名碰撞骨 `j_gun`）；而 BO4 与 BOCW 的手臂不含 `j_gun` 与 `tag_weapon`，挂点位于 `tag_weapon_right` / `tag_weapon_left`，武器根骨本身名为 `tag_weapon`。

本版在保持默认配置为 `j_gun -> tag_weapon` 的前提下：

- 单武器预检与组装（`preflight_inputs` / `_build_single_attachment`）检测到武器无 `j_gun` 但含唯一 `tag_weapon`、且手臂无 `tag_weapon` 但含唯一 `tag_weapon_right` 时，自动解析为 `tag_weapon -> tag_weapon_right`；
- 双持预检与组装（`preflight_dual_inputs` / `attach_dual_wield`）自动将武器根骨解析为 `tag_weapon`；
- 场景挂接识别（`import_cast_file` 拖放与菜单导入、`import_animation_file`、批量动画队列、`validate_attachment`、静态 SMD 导出）自动识别 `tag_weapon -> tag_weapon_right` / `tag_weapon_left`。

### 2. 挂载时同步清零 `rotate` 与 `jointOrient`

BO4 与 BOCW 手臂的 `tag_weapon_right`（以及 BO4 的 `tag_weapon_left`）在静止姿态下自带约 `48°–49°` 的世界旋转。此前 `cmds.parent(..., absolute=True)` 仅清零平移，Maya 会将补偿反向角度写入武器根骨的 `rotate` / `jointOrient`，导致导入动画后整把武器永久歪斜。本版在单持与双持挂载后通过 `_zero_orientation()` 同步清零武器根骨的本地 `rotate` 与 `jointOrient`（对世界角原本为 `0°` 的 MW / BO6 / BO7 挂点无任何影响）。

### 3. 无碰撞手臂标记骨的动画路由

BO4 / BOCW 手臂不含同名 `tag_weapon`，因此不存在 `viewhands_tag_weapon`。`_resolve_viewhands_animation_joint()` 与 `import_animation_file()` 现允许无碰撞标记骨时将 `tag_weapon` 直接路由至挂载后的武器根骨（保留 `protect_translation=True` 平移保护），保证 `tag_weapon` 旋转轨与 BO4 `CurveModeOverride` 祖先匹配正常工作。

### 4. 内置 CAST 2.01 后端独立 `overrideTargets` 祖先匹配

BO4 `vm_*` 动画将曲线导出为 `absolute`，并依赖 `CurveModeOverride(tag_weapon / tag_weapon_le -> relative)` 让 `tag_clip` 等武器子骨骼按相对位移解算。双持模式下武器根骨被加前缀并跳过 K 帧（`targets[source_joint] = None`），会导致子骨骼丢失 `relative` 覆盖。

本版在私有 `castplugin.py` 中为 `utilityAnimationTargets(targets=None, overrideTargets=None)` 增加独立祖先覆盖映射表，并在双持路由中将 `tag_weapon` / `tag_weapon_le` 指向实际武器根骨 DAG 路径，同时同步放宽无手臂共享标记骨时 `validate_dual_wield()` 对共享曲线区间的限制。

## 验证范围

2026-12-13 已通过的检查：

- Python 3.14（全部 8 项无宿主源码与构建检查）：`verify_source_contracts.py`（65 个源码文件、8 个 Maya 运行时文件通过 Python 3.7 语法检查）、`verify_vendored_cast.py`、`verify_empty_material_references.py`、`verify_cast_import_names.py`、`verify_vendored_blender_cast.py`、`verify_build_release.py`、`verify_standalone_exports.py`、`verify_standalone_export_ui.py`。
- Maya 2027 / Python 3.13.9：
  - 新增 `tests/verify_treyarch_bo4_bocw_animation.py`：覆盖合成 BO4/BOCW 夹具（49° 挂点旋转清零、BO4 `CurveModeOverride` 弹匣相对位移、长短动画重置、BOCW 相对位移与躯干单轨重置、BO4 双持 `CurveModeOverride` 保留）并通过中英文入口验证。
  - 使用本地真实 BO4（`c_t8_mp_spe_outrider_superhero_viewarms1` + `wpn_t8_loot_smg_minigun_view` + `vm_smg_minigun_reload_empty` / `vm_smg_minigun_fire`）与 BOCW（`c_t9_uk_pl_mi6_derby_viewarms` + `wpn_t9_ar_krig6_dragon_view` + `vm_ar_accurate_t9_reload_empty` / `vm_ar_accurate_t9_inspect_dragon`）资产完成端到端校验，确认武器根骨 `jointOrient=(0,0,0)`、双手与握把/护木间距及弹匣相对位置均吻合。
  - 通过既有核心回归：`verify_plugin_identity.py`、`verify_cast_v201.py`、`verify_private_cast_backend.py`、`verify_animation_read_session.py`、`verify_cast_import_gateway.py`、`verify_maya_drop_module_path.py`、`verify_optional_outputs.py`、`verify_reference_pose_compensation.py`。
  - Maya 中英文发布包（`cod-viewmodel-toolkit-3.7.0-maya-en.zip` / `zh-CN.zip`）解压后通过 `verify_release_package.py` 与 `verify_treyarch_bo4_bocw_animation.py` 验证。
- Blender：本次仅同步版本号，未改动 Blender 算法；已通过 `verify_vendored_blender_cast.py` 与 `verify_build_release.py`（包结构、版本与中文转换检查），本机未安装 Blender 5.2+，未执行 Blender 宿主运行时验证。
