"""Load ``config.yaml`` for analysis projects."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_NAME = "config.yaml"


@dataclass
class ProjectConfig:
    """Parsed project configuration."""

    project_root: Path
    course: str = ""
    run: dict[str, Any] = field(default_factory=dict)
    paths: dict[str, Any] = field(default_factory=dict)
    input_files: dict[str, str] = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)
    parameters: dict[str, Any] = field(default_factory=dict)
    npwgd: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, config_path: Path) -> ProjectConfig:
        """Load configuration from a YAML file.

        Args:
            config_path: Path to ``config.yaml``.

        Returns:
            Parsed configuration object.
        """
        config_path = config_path.resolve()
        raw = yaml.safe_load(config_path.read_text()) or {}
        project_root = config_path.parent
        paths = raw.get("paths", {})
        outputs = paths.get("outputs", raw.get("outputs", {}))
        cfg = cls(
            project_root=project_root,
            course=str(raw.get("course", "")),
            run=dict(raw.get("run", {})),
            paths=dict(paths),
            input_files=dict(raw.get("input_files", {})),
            outputs=dict(outputs),
            parameters=dict(raw.get("parameters", {})),
            npwgd=dict(raw.get("npwgd", {})),
        )
        cfg.apply_npwgd_overrides()
        return cfg

    @classmethod
    def from_project_root(cls, anchor: str | Path) -> ProjectConfig:
        """Load ``config.yaml`` from a project directory.

        Args:
            anchor: File or directory inside the project (e.g. ``src/module.py``).

        Returns:
            Parsed configuration object.
        """
        path = Path(anchor).resolve()
        start = path.parent if path.is_file() else path
        for parent in [start, *start.parents]:
            candidate = parent / DEFAULT_CONFIG_NAME
            if candidate.is_file():
                return cls.from_yaml(candidate)
        raise FileNotFoundError(f"No {DEFAULT_CONFIG_NAME} found near {path}")

    def apply_npwgd_overrides(self) -> None:
        """Apply optional NPWGD database path override from config."""
        db = self.npwgd.get("database")
        if not db:
            return
        import usgs_npwgd.config as npwgd_config

        resolved = (self.project_root / db).resolve() if not Path(db).is_absolute() else Path(db)
        npwgd_config.DB_PATH = resolved
        npwgd_config.FORMATTED_DIR = resolved.parent
        logger.debug("NPWGD database override: %s", resolved)

    @property
    def data_dir(self) -> Path:
        rel = self.paths.get("data_dir", "data")
        return (self.project_root / rel).resolve()

    def data_path(self, key: str) -> Path:
        """Resolve an input file under ``data_dir`` from ``input_files`` keys."""
        name = self.input_files[key]
        return self.data_dir / name

    def output_path(self, key: str) -> Path:
        """Resolve an output path from ``outputs`` keys."""
        rel = self.outputs[key]
        path = Path(rel)
        return path if path.is_absolute() else (self.project_root / path).resolve()

    def param(self, key: str, default: Any = None) -> Any:
        """Return a value from the ``parameters`` section."""
        return self.parameters.get(key, default)

    def configure_logging(self) -> None:
        """Configure root logging from ``run.log_level``."""
        level_name = str(self.run.get("log_level", "INFO")).upper()
        level = getattr(logging, level_name, logging.INFO)
        logging.basicConfig(
            level=level,
            format="%(asctime)s | %(levelname)s | %(message)s",
            force=True,
        )


def load_config(anchor: str | Path) -> ProjectConfig:
    """Load project config for a course project.

    Args:
        anchor: Path to any file inside the project.

    Returns:
        Parsed :class:`ProjectConfig`.
    """
    return ProjectConfig.from_project_root(anchor)
