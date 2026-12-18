"""Loads a setting profile from spec/settings/<setting>.yaml."""
import os
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(setting="elderly"):
    with open(os.path.join(ROOT, "spec", "settings", f"{setting}.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)
