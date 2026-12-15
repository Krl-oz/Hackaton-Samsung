"""Becas, cursos y programas para jóvenes. Se integra en el menú del joven."""

import json
from pathlib import Path

rol = "joven"
menu = {"becas": ("Becas y programas", "Target")}
globales = {"becas": json.loads(Path(__file__).with_name("programas.json").read_text(encoding="utf-8"))}
acciones = []
