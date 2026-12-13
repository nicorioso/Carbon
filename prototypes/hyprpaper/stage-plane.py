"""Prepare a review bundle in a new staging directory."""

import argparse
import hashlib
import os
from pathlib import Path
import shutil
from string import Template

ROOT = Path(__file__).resolve().parents[2]
ASSET = ROOT / "assets/wallpapers/carbon-v1/plane/wallpaper.png"
TEMPLATE = ROOT / "templates/theme/hyprpaper-plane.conf.tmpl"
RESOURCE = Path("carbon/wallpapers/carbon-v1/carbon-plane.png")
APPROVED_SHA256 = "679969df1d5096ef4a62fa8da1efa8b416d248dec358cfeb89f39026a36f7e7a"


def stage(output, data_home):
    if not data_home.is_absolute():
        raise ValueError("XDG_DATA_HOME debe ser absoluto")
    destination = str(data_home / RESOURCE)
    if any(character in "#$\\" or not character.isprintable() for character in destination):
        raise ValueError("Ruta con caracteres incompatibles con Hyprlang")
    image = ASSET.read_bytes()
    if hashlib.sha256(image).hexdigest() != APPROVED_SHA256:
        raise ValueError("El PNG difiere de la exportación Carbon Plane aprobada")
    config = Template(TEMPLATE.read_text(encoding="utf-8")).substitute(wallpaperPath=destination)
    output.mkdir(mode=0o700)
    try:
        (output / RESOURCE.name).write_bytes(image)
        (output / "hyprpaper.conf").write_text(config, encoding="utf-8")
        (output / "hyprpaper.conf").chmod(0o600)
    except OSError:
        shutil.rmtree(output)
        raise
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="directorio nuevo de staging")
    parser.add_argument("--data-home", type=Path, help="destino XDG_DATA_HOME para renderizar")
    args = parser.parse_args()
    data_home = args.data_home or Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    try:
        print(stage(args.output, data_home))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
