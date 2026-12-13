"""One model selection for Lab 4; reject unverified training techniques.

Generic fineTune flags establish tier visibility, not whether SFT or RFT is
supported. A previously accepted exact-model job can supply that narrower proof.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = Path(__file__).with_name("model-config.json")
METHOD_TYPES = {"rft": "reinforcement", "sft": "supervised"}
TIER_FLAGS = {"Developer": "devTierFineTune", "Global": "globalFineTune",
              "Standard": "fineTune", "DataZone": "dataZoneFineTune"}


@dataclass(frozen=True)
class ModelConfig:
    model_id: str
    version: str
    technique: str
    training_tier: str = "Developer"
    format: str = "Microsoft"
    technique_evidence: str | None = None

    @property
    def training_model(self) -> str:
        return f"{self.model_id}-{self.version}"

    @property
    def method_type(self) -> str:
        return METHOD_TYPES[self.technique]

    @property
    def training_type_wire(self) -> str:
        return {"Developer": "developerTier", "Global": "globalStandard",
                "Standard": "standard", "DataZone": "dataZoneStandard"}[self.training_tier]

    def to_dict(self) -> dict:
        return {**asdict(self), "training_model": self.training_model,
                "method_type": self.method_type, "training_type_wire": self.training_type_wire}


def load_model_config(path: str | Path | None = None) -> ModelConfig:
    value = json.loads(Path(path or DEFAULT_CONFIG).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("Model config must be an object")
    for key in ("model_id", "version"):
        if not isinstance(value.get(key), str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", value[key]):
            raise ValueError(f"Model config {key} must be a nonempty catalog identifier")
    if value.get("technique") not in METHOD_TYPES:
        raise ValueError("Model config technique must be rft or sft")
    if value.get("training_tier", "Developer") not in TIER_FLAGS:
        raise ValueError("Unknown training tier")
    config = ModelConfig(**value)
    if config.technique_evidence:
        evidence = (ROOT / config.technique_evidence).resolve()
        if not evidence.is_relative_to(ROOT.resolve()):
            raise ValueError("Technique evidence must be inside this repository")
    return config


def model_rows(catalog) -> list[dict]:
    if isinstance(catalog, dict):
        catalog = catalog.get("value", catalog.get("data", []))
    if not isinstance(catalog, list):
        raise ValueError("Model catalog must contain a list")
    return [row.get("model", row) for row in catalog if isinstance(row, dict)
            and isinstance(row.get("model", row), dict)]


def explicit_techniques(model: dict) -> list[str]:
    """Read explicit methods only; do not infer from model names or generic flags."""
    methods = set()
    aliases = {"rft": "rft", "reinforcement": "rft", "sft": "sft", "supervised": "sft"}
    for key in ("supportedFineTuningMethods", "fineTuningMethods", "fine_tuning_methods"):
        values = model.get(key, [])
        if isinstance(values, str):
            values = values.split(",")
        if isinstance(values, list):
            methods.update(aliases[v.strip().lower()] for v in values
                           if isinstance(v, str) and v.strip().lower() in aliases)
    for bag in (model.get("capabilities", {}), model.get("finetuneCapabilities", {})):
        if not isinstance(bag, dict):
            continue
        for key, technique in (("rft", "rft"), ("reinforcementFineTune", "rft"),
                               ("sft", "sft"), ("supervisedFineTune", "sft")):
            if str(bag.get(key, "")).lower() == "true":
                methods.add(technique)
    return sorted(methods)


def validate_catalog(config: ModelConfig, catalog, *, admission: dict | None = None) -> dict:
    """Require current model/version/tier visibility and exact technique evidence.

    This validates the request design, not present-day job/deployment admission.
    A prior receipt remains historical, explicitly labeled in the return value.
    """
    matches = [row for row in model_rows(catalog)
               if row.get("name") == config.model_id and row.get("version") == config.version
               and row.get("format", config.format) == config.format]
    if not matches:
        raise ValueError("Configured exact model/version is not visible in the account catalog")
    flag = TIER_FLAGS[config.training_tier]
    if not any(str(row.get(bag, {}).get(flag, "")).lower() == "true"
               for row in matches for bag in ("capabilities", "finetuneCapabilities")):
        raise ValueError("Configured training tier is not advertised by the exact model/version")
    advertised = sorted(set(t for row in matches for t in explicit_techniques(row)))
    if config.technique in advertised:
        return {"model": config.training_model, "technique": config.technique,
                "training_tier": config.training_tier, "technique_source": "current_catalog",
                "current_admission_verified": False}
    if advertised:
        raise ValueError("Configured technique conflicts with explicit catalog methods")
    if admission is None and config.technique_evidence:
        admission = json.loads((ROOT / config.technique_evidence).read_text(encoding="utf-8"))
    job = (admission or {}).get("response", {}).get("creation", admission or {})
    if (job.get("object") != "fine_tuning.job" or not str(job.get("id", "")).startswith("ftjob-")
            or job.get("model") != config.training_model
            or (job.get("method") or {}).get("type") != config.method_type):
        raise ValueError("Training technique is UNVERIFIED: need explicit catalog method or exact-model admission evidence")
    return {"model": config.training_model, "technique": config.technique,
            "training_tier": config.training_tier, "technique_source": "historical_job_admission",
            "admission_job_id": job["id"], "current_admission_verified": False}
