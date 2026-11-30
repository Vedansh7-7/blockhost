"""Optional datapacks that ship with BlockHost. They live inside the world, so they travel with it."""
import os
import shutil
import sys

from . import config

PACKS = {"talking_villagers": "blockhost_villagers"}  # world setting -> folder in app/datapacks


def _source(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, "datapacks", name)


def apply(world_settings):
    """Installs or removes each add-on before the server boots. Other datapacks are left alone."""
    folder = os.path.join(config.SERVER_DIR, "world", "datapacks")
    for setting, name in PACKS.items():
        dest = os.path.join(folder, name)
        if os.path.isdir(dest):
            shutil.rmtree(dest)
        if world_settings.get(setting):
            shutil.copytree(_source(name), dest)
