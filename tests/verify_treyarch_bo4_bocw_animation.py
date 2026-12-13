"""Mayapy: Treyarch BO4 (t8) and BOCW (t9) viewmodel attachment & animation tests.

Verifies:
1. Auto-detection of weapon:tag_weapon -> viewhands:tag_weapon_right (no j_gun,
   no viewhands colliding weapon-root joint).
2. Zeroing of local translate, rotate, and jointOrient on the parented weapon
   root even when tag_weapon_right / tag_weapon_left carries a ~48-49 deg rest
   world rotation.
3. Single-weapon BO4 absolute animation + CurveModeOverride(tag_weapon -> relative)
   through both import_animation_file and import_cast_file (drag-and-drop gateway),
   plus long-to-short clip reset.
4. Single-weapon BOCW relative-translation animation through import_cast_file,
   plus consecutive clip replacement (including torso-only clips) without drift.
5. Dual-wield BO4 animation routing where weapon roots are skipped for keying
   while descendant weapon joints still inherit CurveModeOverride(tag_weapon /
   tag_weapon_le -> relative).
"""

import argparse
import math
from pathlib import Path
import sys
import tempfile

import maya.cmds as cmds
import maya.standalone

if not hasattr(cmds, "pluginInfo"):
    maya.standalone.initialize(name="python")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from verify_maya_drop_module_path import loaded_plugin_globals


def _make_mesh(model, bone_index):
    mesh = model.CreateMesh()
    mesh.SetName("fixture_mesh_%d" % bone_index)
    mesh.SetVertexPositionBuffer([(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)])
    mesh.SetVertexNormalBuffer([(0.0, 0.0, 1.0)] * 3)
    mesh.SetFaceBuffer([0, 1, 2])
    mesh.SetUVLayerCount(1)
    mesh.SetVertexUVLayerBuffer(0, [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])
    mesh.SetMaximumWeightInfluence(1)
    mesh.SetVertexWeightBoneBuffer([bone_index, bone_index, bone_index])
    mesh.SetVertexWeightValueBuffer([1.0, 1.0, 1.0])
    return mesh


def _add_bone(skeleton, name, parent_index, pos=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0, 1.0)):
    bone = skeleton.CreateBone()
    bone.SetName(name)
    bone.SetParentIndex(parent_index)
    bone.SetLocalPosition(pos)
    bone.SetLocalRotation(rot)
    return bone


def _make_treyarch_viewhands(serializer, path):
    """Create a BO4/BOCW-style viewhands rig with tilted weapon tags and no j_gun."""
    doc = serializer.Cast()
    model = doc.CreateRoot().CreateModel()
    model.SetName("treyarch_viewhands")
    skel = model.CreateSkeleton()
    _add_bone(skel, "tag_view", -1, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
    _add_bone(skel, "tag_torso", 0, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
    # Authentic ~47.9 deg and ~49.0 deg BO4/BOCW rest rotations.
    _add_bone(skel, "tag_weapon_left", 1,
              (35.329, 45.914, -44.024),
              (0.3047796, 0.2523205, 0.0905626, 0.9139158))
    _add_bone(skel, "tag_weapon_right", 1,
              (35.240, -45.670, -44.125),
              (-0.3045922, 0.2637413, -0.0969258, 0.9100931))
    _add_bone(skel, "j_wrist_le", 1, (10.0, 12.0, -20.0), (0.0, 0.0, 0.0, 1.0))
    _add_bone(skel, "j_wrist_ri", 1, (10.0, -12.0, -20.0), (0.0, 0.0, 0.0, 1.0))
    _make_mesh(model, 4)
    doc.save(str(path))


def _make_treyarch_weapon(serializer, path):
    """Create a BO4/BOCW-style weapon rig rooted at tag_weapon with offset tag_clip."""
    doc = serializer.Cast()
    model = doc.CreateRoot().CreateModel()
    model.SetName("treyarch_weapon")
    skel = model.CreateSkeleton()
    _add_bone(skel, "tag_weapon", -1, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0))
    _add_bone(skel, "tag_clip", 0, (-10.0, 0.0, 9.0), (0.0, 0.0, 0.0, 1.0))
    _make_mesh(model, 0)
    _make_mesh(model, 1)
    doc.save(str(path))


def _add_scalar_curve(anim, node, prop, frames, values, mode):
    curve = anim.CreateCurve()
    curve.SetNodeName(node)
    curve.SetKeyPropertyName(prop)
    curve.SetMode(mode)
    curve.SetKeyFrameBuffer(list(frames))
    curve.SetFloatKeyValueBuffer(list(values))


def _add_quat_curve(anim, node, frames, quats, mode):
    curve = anim.CreateCurve()
    curve.SetNodeName(node)
    curve.SetKeyPropertyName("rq")
    curve.SetMode(mode)
    curve.SetKeyFrameBuffer(list(frames))
    curve.SetVec4KeyValueBuffer(list(quats))


def _add_override(anim, node, mode, trans=True, rot=False, scale=False):
    ov = anim.CreateCurveModeOverride()
    ov.SetNodeName(node)
    ov.SetMode(mode)
    ov.SetOverrideTranslationCurves(trans)
    ov.SetOverrideRotationCurves(rot)
    ov.SetOverrideScaleCurves(scale)


def _make_bo4_animation(serializer, path, end_frame, weapon_x, clip_dx, side_tracks="both"):
    doc = serializer.Cast()
    anim = doc.CreateRoot().CreateAnimation()
    anim.SetFramerate(30.0)
    anim.SetLooping(False)
    _add_override(anim, "tag_weapon", "relative", trans=True)
    _add_override(anim, "tag_weapon_le", "relative", trans=True)
    _add_quat_curve(anim, "tag_weapon", [0], [(0.0, 0.0, 0.0, 1.0)], "absolute")
    if side_tracks in ("both", "right"):
        _add_scalar_curve(anim, "tag_weapon_right", "tx", [0, end_frame], [40.0, weapon_x], "absolute")
        _add_scalar_curve(anim, "tag_weapon_right", "ty", [0, end_frame], [-16.0, -16.0], "absolute")
        _add_scalar_curve(anim, "tag_weapon_right", "tz", [0, end_frame], [-20.0, -20.0], "absolute")
        _add_quat_curve(anim, "tag_weapon_right", [0, end_frame],
                        [(0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0)], "absolute")
        _add_scalar_curve(anim, "j_wrist_ri", "tx", [0, end_frame], [10.0, 14.0], "absolute")
    if side_tracks in ("both", "left"):
        _add_scalar_curve(anim, "tag_weapon_left", "tx", [0, end_frame], [42.0, weapon_x + 2.0], "absolute")
        _add_scalar_curve(anim, "tag_weapon_left", "ty", [0, end_frame], [16.0, 16.0], "absolute")
        _add_scalar_curve(anim, "tag_weapon_left", "tz", [0, end_frame], [-20.0, -20.0], "absolute")
        _add_quat_curve(anim, "tag_weapon_left", [0, end_frame],
                        [(0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0)], "absolute")
        _add_scalar_curve(anim, "j_wrist_le", "tx", [0, end_frame], [10.0, 15.0], "absolute")
    # Stored as absolute in BO4 vm_* but overridden to relative by tag_weapon override.
    _add_scalar_curve(anim, "tag_clip", "tx", [0, end_frame], [0.0, clip_dx], "absolute")
    _add_scalar_curve(anim, "tag_clip", "ty", [0, end_frame], [0.0, 0.0], "absolute")
    _add_scalar_curve(anim, "tag_clip", "tz", [0, end_frame], [0.0, -2.5], "absolute")
    doc.save(str(path))


def _make_bocw_animation(serializer, path, end_frame, rel_dx, clip_dx):
    doc = serializer.Cast()
    anim = doc.CreateRoot().CreateAnimation()
    anim.SetFramerate(60.0)
    anim.SetLooping(False)
    _add_quat_curve(anim, "tag_weapon", [0], [(0.0, 0.0, 0.0, 1.0)], "absolute")
    _add_scalar_curve(anim, "tag_weapon_right", "tx", [0, end_frame], [-8.0, rel_dx], "relative")
    _add_scalar_curve(anim, "tag_weapon_right", "ty", [0, end_frame], [36.0, 36.0], "relative")
    _add_scalar_curve(anim, "tag_weapon_right", "tz", [0, end_frame], [28.0, 28.0], "relative")
    _add_quat_curve(anim, "tag_weapon_right", [0, end_frame],
                    [(0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0)], "absolute")
    _add_scalar_curve(anim, "tag_clip", "tx", [0, end_frame], [0.0, clip_dx], "relative")
    _add_scalar_curve(anim, "tag_clip", "tz", [0, end_frame], [0.0, -3.0], "relative")
    doc.save(str(path))


def _make_bocw_torso_only_animation(serializer, path, end_frame):
    doc = serializer.Cast()
    anim = doc.CreateRoot().CreateAnimation()
    anim.SetFramerate(30.0)
    anim.SetLooping(False)
    _add_scalar_curve(anim, "tag_torso", "tz", [0, end_frame], [0.0, 1.5], "relative")
    _add_quat_curve(anim, "tag_torso", [0, end_frame],
                    [(0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0)], "absolute")
    doc.save(str(path))


def _assert_zero_vec(values, label, tol=1e-5):
    assert max(abs(float(v)) for v in values) < tol, (label, values)


def run_synthetic_suite(core, folder):
    serializer = core._cast_backend().serializer
    hands = folder / "treyarch_hands.cast"
    weapon = folder / "treyarch_weapon.cast"
    bo4_long = folder / "vm_bo4_reload.cast"
    bo4_short = folder / "vm_bo4_fire.cast"
    bocw_reload = folder / "vm_bocw_reload.cast"
    bocw_fall = folder / "vm_bocw_fall.cast"
    bo4_dual_l = folder / "vm_bo4_akimbo_l_reload.cast"
    bo4_dual_r = folder / "vm_bo4_akimbo_r_reload.cast"

    _make_treyarch_viewhands(serializer, hands)
    _make_treyarch_weapon(serializer, weapon)
    _make_bo4_animation(serializer, bo4_long, 12, 46.0, -5.0)
    _make_bo4_animation(serializer, bo4_short, 4, 42.0, -1.5)
    _make_bocw_animation(serializer, bocw_reload, 10, -10.0, -4.0)
    _make_bocw_torso_only_animation(serializer, bocw_fall, 5)
    _make_bo4_animation(serializer, bo4_dual_l, 8, 44.0, -6.0, side_tracks="left")
    _make_bo4_animation(serializer, bo4_dual_r, 8, 45.0, -3.5, side_tracks="right")

    # 1. Single-weapon auto-detection + orientation/jointOrient zeroing
    result = core.attach_gun(
        str(hands), str(weapon), core.AttachOptions(force_new_scene=True))
    assert result.source_joint_name == "tag_weapon", result.source_joint_name
    assert result.target_joint_name == "tag_weapon_right", result.target_joint_name
    _assert_zero_vec(cmds.getAttr(result.source_node + ".translate")[0], "tag_weapon.t")
    _assert_zero_vec(cmds.getAttr(result.source_node + ".rotate")[0], "tag_weapon.r")
    _assert_zero_vec(cmds.getAttr(result.source_node + ".jointOrient")[0], "tag_weapon.jo")

    # 2. BO4 animation via import_cast_file (same path as drag-and-drop)
    bo4_report = core.import_cast_file(str(bo4_long))
    assert bo4_report["kind"] == "animation", bo4_report
    assert bo4_report["playback_range"] == (0.0, 12.0), bo4_report
    assert bo4_report["routed_hand_node"] == "", bo4_report
    cmds.currentTime(12)
    assert abs(cmds.getAttr("tag_weapon_right.tx") - 46.0) < 1e-4
    _assert_zero_vec(cmds.getAttr(result.source_node + ".translate")[0], "bo4 tag_weapon.t")
    _assert_zero_vec(cmds.getAttr(result.source_node + ".rotate")[0], "bo4 tag_weapon.r")
    _assert_zero_vec(cmds.getAttr(result.source_node + ".jointOrient")[0], "bo4 tag_weapon.jo")
    # CurveModeOverride(tag_weapon -> relative): rest (-10, 0, 9) + (-5, 0, -2.5) = (-15, 0, 6.5)
    clip_pos = cmds.getAttr("tag_clip.translate")[0]
    assert abs(clip_pos[0] - (-15.0)) < 1e-4, clip_pos
    assert abs(clip_pos[2] - 6.5) < 1e-4, clip_pos

    # 3. BO4 long-to-short replacement resets playback range cleanly
    short_report = core.import_animation_file(str(bo4_short))
    assert short_report["playback_range"] == (0.0, 4.0), short_report
    assert cmds.playbackOptions(query=True, maxTime=True) == 4.0
    cmds.currentTime(4)
    assert abs(cmds.getAttr("tag_clip.tx") - (-11.5)) < 1e-4

    # 4. BOCW relative-translation animation via import_cast_file
    bocw_report = core.import_cast_file(str(bocw_reload))
    assert bocw_report["kind"] == "animation", bocw_report
    assert bocw_report["playback_range"] == (0.0, 10.0), bocw_report
    cmds.currentTime(10)
    # rest (35.240, -45.670, -44.125) + relative (-10.0, 36.0, 28.0) = (25.240, -9.670, -16.125)
    twr = cmds.getAttr("tag_weapon_right.translate")[0]
    assert abs(twr[0] - 25.240) < 1e-3, twr
    assert abs(twr[1] - (-9.670)) < 1e-3, twr
    assert abs(twr[2] - (-16.125)) < 1e-3, twr
    clip_pos = cmds.getAttr("tag_clip.translate")[0]
    assert abs(clip_pos[0] - (-14.0)) < 1e-4, clip_pos
    assert abs(clip_pos[2] - 6.0) < 1e-4, clip_pos

    # 5. BOCW torso-only animation resets tag_weapon_right back to castRestPosition
    fall_report = core.import_cast_file(str(bocw_fall))
    assert fall_report["playback_range"] == (0.0, 5.0), fall_report
    cmds.currentTime(5)
    assert not cmds.listConnections("tag_weapon_right.tx", source=True, destination=False, type="animCurve")
    twr_rest = cmds.getAttr("tag_weapon_right.translate")[0]
    assert abs(twr_rest[0] - 35.240) < 1e-3, twr_rest
    assert abs(cmds.getAttr("tag_torso.tz") - 1.5) < 1e-4

    # 6. Dual-wield BO4: auto-detect tag_weapon + zero orientation + preserve CurveModeOverride!
    dual = core.attach_dual_wield(
        str(hands), str(weapon), str(bo4_dual_l), str(bo4_dual_r),
        core.DualWieldOptions(force_new_scene=True))
    assert dual.source_joint_name == "akimbo_l_tag_weapon", dual.source_joint_name
    for src in (dual.source_node, dual.right_source_node):
        _assert_zero_vec(cmds.getAttr(src + ".translate")[0], src + ".t")
        _assert_zero_vec(cmds.getAttr(src + ".rotate")[0], src + ".r")
        _assert_zero_vec(cmds.getAttr(src + ".jointOrient")[0], src + ".jo")
    cmds.currentTime(8)
    # Left clip: rest (-10, 0, 9) + (-6.0, 0, -2.5) = (-16.0, 0, 6.5)
    l_clip = cmds.getAttr("akimbo_l_tag_clip.translate")[0]
    r_clip = cmds.getAttr("akimbo_r_tag_clip.translate")[0]
    assert abs(l_clip[0] - (-16.0)) < 1e-4, l_clip
    assert abs(l_clip[2] - 6.5) < 1e-4, l_clip
    assert abs(r_clip[0] - (-13.5)) < 1e-4, r_clip
    assert abs(r_clip[2] - 6.5) < 1e-4, r_clip
    core.validate_dual_wield()

    print("TREYARCH_SYNTHETIC_OK", flush=True)


def run_real_assets(core, args):
    bo4_hands = Path(args.bo4_hands) if args.bo4_hands else None
    bo4_weapon = Path(args.bo4_weapon) if args.bo4_weapon else None
    bo4_fire = Path(args.bo4_fire) if args.bo4_fire else None
    bo4_reload = Path(args.bo4_reload) if args.bo4_reload else None

    bocw_hands = Path(args.bocw_hands) if args.bocw_hands else None
    bocw_weapon = Path(args.bocw_weapon) if args.bocw_weapon else None
    bocw_reload = Path(args.bocw_reload) if args.bocw_reload else None
    bocw_inspect = Path(args.bocw_inspect) if args.bocw_inspect else None

    def world_pos(node):
        return tuple(cmds.xform(node, query=True, worldSpace=True, translation=True))

    def dist(a, b):
        return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))

    if all(p is not None and p.is_file() for p in (bo4_hands, bo4_weapon, bo4_fire, bo4_reload)):
        res = core.attach_gun(str(bo4_hands), str(bo4_weapon), core.AttachOptions(force_new_scene=True))
        assert res.source_joint_name == "tag_weapon"
        assert res.target_joint_name == "tag_weapon_right"
        _assert_zero_vec(cmds.getAttr(res.source_node + ".jointOrient")[0], "BO4 real jointOrient")
        rep = core.import_cast_file(str(bo4_reload))
        cmds.currentTime(0)
        d_ri = dist(world_pos("j_wrist_ri"), world_pos("tag_grip"))
        d_le = dist(world_pos("j_wrist_le"), world_pos("tag_foregrip"))
        clip_local = cmds.getAttr("tag_clip.translate")[0]
        assert d_ri < 12.0, ("BO4 right wrist far from grip", d_ri)
        assert d_le < 12.0, ("BO4 left wrist far from foregrip", d_le)
        assert abs(clip_local[0] - (-10.719)) < 0.05, ("BO4 tag_clip lost relative override", clip_local)
        rep2 = core.import_cast_file(str(bo4_fire))
        assert rep2["playback_range"][1] < rep["playback_range"][1]
        print("REAL_BO4_OK d_ri=%.2f d_le=%.2f clip_x=%.2f reload_frames=%s fire_frames=%s"
              % (d_ri, d_le, clip_local[0], rep["playback_range"], rep2["playback_range"]), flush=True)

    if all(p is not None and p.is_file() for p in (bocw_hands, bocw_weapon, bocw_reload, bocw_inspect)):
        res = core.attach_gun(str(bocw_hands), str(bocw_weapon), core.AttachOptions(force_new_scene=True))
        assert res.source_joint_name == "tag_weapon"
        assert res.target_joint_name == "tag_weapon_right"
        _assert_zero_vec(cmds.getAttr(res.source_node + ".jointOrient")[0], "BOCW real jointOrient")
        rep = core.import_cast_file(str(bocw_reload))
        cmds.currentTime(0)
        d_ri = dist(world_pos("j_wrist_ri"), world_pos("tag_weapon"))
        d_le = dist(world_pos("j_wrist_le"), world_pos("tag_ik_loc_le_foregrip"))
        assert d_ri < 11.0, ("BOCW right wrist far from weapon grip", d_ri)
        assert d_le < 11.0, ("BOCW left wrist far from foregrip", d_le)
        rep2 = core.import_cast_file(str(bocw_inspect))
        cmds.currentTime(0)
        d_ri2 = dist(world_pos("j_wrist_ri"), world_pos("tag_weapon"))
        assert d_ri2 < 11.0, ("BOCW inspect right wrist drifted", d_ri2)
        print("REAL_BOCW_OK d_ri=%.2f d_le=%.2f d_ri_inspect=%.2f reload_frames=%s inspect_frames=%s"
              % (d_ri, d_le, d_ri2, rep["playback_range"], rep2["playback_range"]), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plugin", type=Path, default=ROOT / "plug-ins/viewmodel_weapon_toolkit.py")
    parser.add_argument("--bo4-hands", default="")
    parser.add_argument("--bo4-weapon", default="")
    parser.add_argument("--bo4-fire", default="")
    parser.add_argument("--bo4-reload", default="")
    parser.add_argument("--bocw-hands", default="")
    parser.add_argument("--bocw-weapon", default="")
    parser.add_argument("--bocw-reload", default="")
    parser.add_argument("--bocw-inspect", default="")
    args = parser.parse_args()
    plugin = args.plugin.resolve()
    cmds.loadPlugin(str(plugin), quiet=True)
    namespace = loaded_plugin_globals(plugin)
    core = namespace["_core_runtime"]()
    with tempfile.TemporaryDirectory(prefix="cod_treyarch_verify_") as temporary:
        run_synthetic_suite(core, Path(temporary))
    run_real_assets(core, args)


if __name__ == "__main__":
    try:
        main()
    finally:
        maya.standalone.uninitialize()
