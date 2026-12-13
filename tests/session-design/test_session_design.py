"""Check Carbon session candidates without starting a compositor or locker."""
import os
from pathlib import Path
import shlex
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[2]
GENERATOR = ROOT / "dotfiles/.config/carbon/scripts/generate-theme.py"
TOKENS = ROOT / "dotfiles/.config/carbon/theme.json"


class SessionDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stage = tempfile.TemporaryDirectory(prefix="carbon-session-tests-")
        cls.addClassCleanup(stage.cleanup)
        cls.stage = Path(stage.name)
        cls.parser = cls.stage / "parse"
        flags = subprocess.check_output(["pkg-config", "--cflags", "--libs", "hyprlang"], text=True)
        subprocess.run(["g++", "-std=c++23", "-Wall", "-Wextra", str(Path(__file__).with_name("parse.cpp")),
                        "-o", str(cls.parser), *shlex.split(flags)], check=True)
        for target in ("focus", "identity", "wallpaper"):
            cls.generate(target, cls.stage / target)

    @staticmethod
    def generate(target, path, env=None, *, check=True):
        return subprocess.run([sys.executable, "-B", str(GENERATOR), "--input", str(TOKENS),
                               "--target", "session-" + target, "--output", str(path)],
                              check=check, capture_output=True, text=True, env=env)

    def parse(self, component, path, *, check=True):
        return subprocess.run([self.parser, component, path], check=check, capture_output=True, text=True)

    def test_plane_inventory_dimensions_and_svg_reproducibility(self):
        root = ROOT / "assets/wallpapers/carbon-v1/plane"
        previews = {"desktop-mockup.png", "wofi-mockup.png", "lockscreen-mockup.png"}
        self.assertEqual({p.name for p in root.iterdir()}, {"wallpaper.svg", "wallpaper.png", "previews"})
        self.assertEqual({p.name for p in (root / "previews").iterdir()}, previews)
        for path in root.rglob("*.png"):
            image = path.read_bytes()
            self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(image[12:24], struct.pack(">4sII", b"IHDR", 1920, 1080))
        rendered = subprocess.check_output(["rsvg-convert", str(root / "wallpaper.svg")])
        self.assertEqual(rendered, (root / "wallpaper.png").read_bytes())

    def test_plane_stage_is_portable_reproducible_and_parseable(self):
        workspace = self.stage / "plane rehearsal"
        workspace.mkdir()
        xdg_data = workspace / "data con espacios"
        env = {**os.environ, "XDG_DATA_HOME": str(xdg_data)}
        command = [sys.executable, "-B", str(ROOT / "prototypes/hyprpaper/stage-plane.py")]
        bundles = [workspace / name for name in ("stage-a", "stage-b")]
        for bundle in bundles:
            subprocess.run([*command, "--output", str(bundle)], env=env, check=True, capture_output=True)
        self.assertFalse(xdg_data.exists())
        staged = {p.name: p.read_bytes() for p in bundles[0].iterdir()}
        self.assertEqual(set(staged), {"hyprpaper.conf", "carbon-plane.png"})
        self.assertEqual(staged, {p.name: p.read_bytes() for p in bundles[1].iterdir()})
        config = bundles[0] / "hyprpaper.conf"
        self.assertEqual(config.stat().st_mode & 0o777, 0o600)
        asset = xdg_data / "carbon/wallpapers/carbon-v1/carbon-plane.png"
        self.assertNotEqual(self.parse("paper-plane", config, check=False).returncode, 0)
        asset.parent.mkdir(parents=True)
        asset.write_bytes(staged[asset.name])
        self.assertEqual(set(self.parse("paper-plane", config).stdout.splitlines()),
                         {f"{monitor} cover {asset}" for monitor in ("*", "eDP-1")})
        retry = subprocess.run([*command, "--output", str(bundles[0])],
                               env=env, capture_output=True)
        self.assertNotEqual(retry.returncode, 0)
        self.assertEqual(config.read_bytes(), staged["hyprpaper.conf"])

    def test_plane_portable_inputs_have_no_private_paths(self):
        for relative in ("templates/theme/hyprpaper-plane.conf.tmpl",
                         "assets/wallpapers/carbon-v1/plane/wallpaper.svg",
                         "prototypes/hyprpaper/stage-plane.py",
                         "docs/WALLPAPER-DESIGN.md", "docs/HYPRPAPER.md"):
            with self.subTest(relative=relative):
                source = (ROOT / relative).read_text()
                self.assertNotRegex(source, r"(?:/(?:home|Users|root)/|file://|\b[A-Za-z]:\\)")

    def test_outputs_repeat_byte_for_byte(self):
        for name in ("focus", "identity", "wallpaper"):
            first = self.stage / name
            with self.subTest(bundle=name):
                second = self.stage / (name + "-repeat")
                self.generate(name, second)
                self.assertIn("idéntica", self.generate(name, second).stdout)
                self.assertEqual({p.name: p.read_bytes() for p in first.iterdir()},
                                 {p.name: p.read_bytes() for p in second.iterdir()})

    def test_hyprlock_native_directive_subset(self):
        for name, widgets in (("focus", "background 1\nlabel 2\nshape 0\ninput-field 1\n"),
                              ("identity", "background 1\nlabel 4\nshape 2\ninput-field 1\n")):
            path = self.stage / name / "hyprlock.conf"
            source = path.read_text()
            self.assertEqual(self.parse("lock", path).stdout, widgets)
            for value in ("$TIME", "date +%d/%m/%Y", "$PAMFAIL", "check_text = Verificando",
                          "fade_on_empty = false", "rounding = 0", "rgb(121212)", "rgb(1b1b1b)"):
                self.assertIn(value, source)
            self.assertNotRegex(source, r"(?m)^\s*(auth|pam|source|grace|immediate_render)\b")
            self.assertEqual("$USER" in source, name == "identity")

    def test_wallpaper_uses_parsed_wildcard_and_exact_monitors(self):
        folder = self.stage / "wallpaper"
        self.assertEqual(self.parse("paper", folder / "hyprpaper.conf").stdout, "* cover\n")
        self.assertEqual(set(self.parse("paper", folder / "hyprpaper-multimonitor.example.conf").stdout.splitlines()),
                         {"* cover", "DP-1 contain", "HDMI-A-1 cover"})

    def test_missing_wallpaper_detected_and_partial_bundle_not_replaced(self):
        folder = self.stage / "broken-bundle"
        self.generate("wallpaper", folder)
        (folder / "carbon-fallback.png").unlink()
        self.assertNotEqual(self.parse("paper", folder / "hyprpaper.conf", check=False).returncode, 0)
        self.assertNotEqual(self.generate("wallpaper", folder, check=False).returncode, 0)
        self.assertFalse((folder / "carbon-fallback.png").exists())

    def test_fallback_is_plain_png_from_carbon_background(self):
        import json

        background = bytes.fromhex(json.loads(TOKENS.read_text())["colors"]["background"][1:])
        data = (self.stage / "wallpaper/carbon-fallback.png").read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(struct.unpack(">II", data[16:24]), (16, 16))
        self.assertEqual(data[37:41], b"IDAT")
        end = 41 + struct.unpack(">I", data[33:37])[0]
        self.assertEqual(zlib.decompress(data[41:end]), (b"\0" + background * 16) * 16)

    def test_review_html_standalone_and_states_present(self):
        for name in ("focus", "identity"):
            page = (self.stage / name / "preview.html").read_text()
            self.assertIn(f'class="screen {name.title()}"', page)
            for state in ("locked", "focus", "typing", "error", "checking", "long", "small"):
                self.assertIn(f'value="{state}"', page)
            self.assertNotRegex(page, r'(?i)(https?://|<input|<form|\bsrc=|\bhref=|@import)')

    def test_candidates_are_portable(self):
        for folder in ("focus", "identity", "wallpaper"):
            for path in (self.stage / folder).glob("*.conf"):
                source = path.read_text()
                self.assertNotRegex(source, r"(?m)^\s*path\s*=\s*[/~]")
                self.assertNotIn(str(Path.home()), source)
                self.assertNotIn("eDP-1", source)

    def test_publication_refuses_live_xdg_and_links(self):
        live = self.stage / "live-xdg"
        for path in (live / "hypr", live / "kitty", live / "sddm/themes/carbon"):
            path.mkdir(parents=True)
            (path / "protected").write_text("original")
        link = self.stage / "alias"
        link.symlink_to(live, target_is_directory=True)
        env = dict(os.environ, XDG_CONFIG_HOME=str(live))
        for destination in (live / "hypr", link / "inside"):
            result = self.generate("focus", destination, env, check=False)
            self.assertNotEqual(result.returncode, 0)
        self.assertFalse((live / "inside").exists())
        self.assertEqual([p.read_text() for p in live.rglob("protected")], ["original"] * 3)


if __name__ == "__main__":
    unittest.main()
