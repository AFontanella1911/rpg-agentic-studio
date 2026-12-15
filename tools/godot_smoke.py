"""Generate disposable, original test scenes. Never target an existing game."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = '''extends Node3D
var player := CharacterBody3D.new()
var npc := Sprite3D.new()
var dialogue := Label.new()
var automated := "--test" in OS.get_cmdline_user_args()
var tick := 0

func cube(at: Vector3, size: Vector3, color: Color):
    var mesh := MeshInstance3D.new()
    var box := BoxMesh.new()
    box.size = size
    mesh.mesh = box
    var material := StandardMaterial3D.new()
    material.albedo_color = color
    mesh.material_override = material
    mesh.position = at
    add_child(mesh)

func shape(body: PhysicsBody3D, size: Vector3):
    var collision := CollisionShape3D.new()
    var box := BoxShape3D.new()
    box.size = size
    collision.shape = box
    body.add_child(collision)

func actor(sprite: Sprite3D, tint: Color):
    var pixels := Image.create(16, 48, false, Image.FORMAT_RGBA8)
    pixels.fill_rect(Rect2i(5, 0, 6, 6), Color("bf946c"))
    pixels.fill_rect(Rect2i(2, 7, 12, 19), tint)
    for x in [3, 9]:
        pixels.fill_rect(Rect2i(x, 26, 4, 22), Color("352e31"))
    sprite.texture = ImageTexture.create_from_image(pixels)
    sprite.pixel_size = 0.04
    sprite.billboard = BaseMaterial3D.BILLBOARD_ENABLED
    sprite.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST

func _ready():
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = 12
    camera.position = Vector3(0, 8, 10)
    add_child(camera)
    camera.look_at(Vector3.ZERO)
    var light := DirectionalLight3D.new()
    light.rotation_degrees = Vector3(-60, -30, 0)
    light.light_color = Color("ffe4bc")
    add_child(light)
    cube(Vector3(0,-0.1,0), Vector3(15,0.2,12), Color("77624b"))
    var wall := StaticBody3D.new()
    wall.position = Vector3(2,1,0)
    add_child(wall)
    cube(wall.position, Vector3(1,2,3), Color("514539"))
    if not "--broken" in OS.get_cmdline_user_args():
        shape(wall, Vector3(1,2,3))
    player.position = Vector3(0,1,0)
    add_child(player)
    shape(player, Vector3(0.5,1.8,0.5))
    var hero := Sprite3D.new()
    actor(hero, Color("427f86"))
    player.add_child(hero)
    actor(npc, Color("a04238"))
    npc.position = Vector3(1.2,1,-1.1)
    add_child(npc)
    add_child(dialogue)
    for arg in OS.get_cmdline_user_args():
        if arg.begins_with("--capture="):
            await RenderingServer.frame_post_draw
            var image := get_viewport().get_texture().get_image()
            if image.save_png(arg.trim_prefix("--capture=")) != OK:
                fail("capture")

func fail(reason: String):
    print("FAIL ",reason)
    get_tree().quit(1)

func _physics_process(_dt):
    tick += 1
    if automated:
        if tick == 1: Input.action_press("ui_right")
        if tick == 60: Input.action_release("ui_right")
    var direction := Input.get_vector("ui_left","ui_right","ui_up","ui_down")
    player.velocity = Vector3(direction.x,0,direction.y)*3
    player.move_and_slide()
    var near := player.position.distance_to(npc.position) < 1.4
    if not near: dialogue.text = ""
    var interact := Input.is_action_just_pressed("ui_accept") or (automated and tick in [1,61,65])
    if interact and near:
        if dialogue.text != "":
            get_tree().change_scene_to_file("res://exit.tscn")
            return
        dialogue.text = "Welcome, traveler. Enter to leave."
    if automated:
        if tick == 1 and (near or dialogue.text != ""): fail("far dialogue")
        if tick == 60:
            print("Wall x=",player.position.x)
            if abs(player.position.x - 1.25) > 0.03: fail("collision")
        if tick == 62 and dialogue.text == "": fail("near dialogue")
        if tick > 70: fail("exit")
'''


def generate(game):
    game.mkdir()
    subprocess.run(['git', 'init', '-q', game], check=True)
    (game/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Studio Smoke"\nrun/main_scene="res://room.tscn"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
    for scene, kind, source in [('room','Node3D',SCRIPT), ('exit','Node2D',
            'extends Node2D\nfunc _ready():\n\tvar label := Label.new()\n\tlabel.text = "Courtyard"\n\tadd_child(label)\n\tprint("PASS exit 2D")\n\tif "--test" in OS.get_cmdline_user_args(): get_tree().quit()\n')]:
        (game/(scene+'.tscn')).write_text(f'[gd_scene load_steps=2 format=3]\n[ext_resource path="res://{scene}.gd" type="Script" id="1"]\n[node name="{scene}" type="{kind}"]\nscript = ExtResource("1")\n')
        (game/(scene+'.gd')).write_text(source)


def run(game, args):
    generate(game)
    revision = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    for op in ('preview','install','check'):
        cmd = [sys.executable, ROOT/'tools/bootstrap.py', op, game]
        if op != 'check':
            cmd += ['--revision', revision, '--engine', 'godot']
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    for broken in (False, True, False):
        flags = ['--broken'] if broken else []
        r = subprocess.run([args.godot,'--headless','--path',game,'--fixed-fps','60',
                            '--quit-after','150','--','--test',*flags],
                           capture_output=True,text=True,timeout=30)
        out = r.stdout+r.stderr
        print(out.strip())
        if ('ERROR:' in out or r.returncode != int(broken) or
                ('FAIL collision' if broken else 'PASS exit 2D') not in out):
            raise SystemExit('Unexpected playtest result')
    bad = game/'broken.gd'
    bad.write_text('extends Node\nfunc bad(:\n')
    try:
        r = subprocess.run([args.godot,'--headless','--path',game,'--check-only','--script',
                            'res://broken.gd'],capture_output=True,text=True,timeout=30)
        if 'Parse Error' not in r.stderr+r.stdout:
            raise SystemExit('Missing parse diagnostic')
        print('PASS seeded script error detected')
    finally:
        bad.unlink()
    if args.window:
        capture = game.parent / (game.name + '-room.png')
        if capture.exists() or capture.is_symlink():
            raise SystemExit('Refusing to overwrite capture')
        subprocess.run([args.godot,'--path',game,'--','--capture='+str(capture.absolute())],check=True)
        if not capture.is_file() or capture.stat().st_size == 0:
            raise SystemExit('Missing window capture')
        print('Inspect', capture)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot',default='godot')
    parser.add_argument('--keep',type=Path,help='New disposable path only')
    parser.add_argument('--window',action='store_true')
    args = parser.parse_args()
    if args.window and not args.keep:
        parser.error('--window requires --keep NEW_PATH for the screenshot')
    with tempfile.TemporaryDirectory() as tmp:
        run(args.keep or Path(tmp)/'game',args)
