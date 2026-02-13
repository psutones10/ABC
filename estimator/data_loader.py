import json
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class DataLoader:
    """Loads construction estimating data from the data directory."""

    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir) if data_dir else DATA_DIR
        self._materials = {}
        self._labor = {}
        self._equipment = {}
        self._regions = {}
        self._assemblies = {}
        self._loaded = False

    def _load_all(self):
        if self._loaded:
            return
        self._load_materials()
        self._load_labor()
        self._load_equipment()
        self._load_regions()
        self._load_assemblies()
        self._loaded = True

    def _load_materials(self):
        materials_dir = self.data_dir / "materials"
        if not materials_dir.exists():
            return
        for path in materials_dir.glob("*.json"):
            with open(path) as f:
                data = json.load(f)
            for item in data.get("items", []):
                self._materials[item["id"]] = item

    def _load_labor(self):
        path = self.data_dir / "labor" / "rates.json"
        if not path.exists():
            return
        with open(path) as f:
            data = json.load(f)
        self._labor_burden_factor = data.get("burden_factor", 1.0)
        for trade in data.get("trades", []):
            self._labor[trade["id"]] = trade

    def _load_equipment(self):
        path = self.data_dir / "equipment" / "rates.json"
        if not path.exists():
            return
        with open(path) as f:
            data = json.load(f)
        for item in data.get("equipment", []):
            self._equipment[item["id"]] = item

    def _load_regions(self):
        path = self.data_dir / "regional" / "factors.json"
        if not path.exists():
            return
        with open(path) as f:
            data = json.load(f)
        for region in data.get("regions", []):
            self._regions[region["id"]] = region

    def _load_assemblies(self):
        path = self.data_dir / "assemblies" / "assemblies.json"
        if not path.exists():
            return
        with open(path) as f:
            data = json.load(f)
        for asm in data.get("assemblies", []):
            self._assemblies[asm["id"]] = asm

    def get_material(self, material_id):
        self._load_all()
        if material_id not in self._materials:
            raise KeyError(f"Material not found: {material_id}")
        return self._materials[material_id]

    def get_labor(self, trade_id):
        self._load_all()
        if trade_id not in self._labor:
            raise KeyError(f"Labor trade not found: {trade_id}")
        return self._labor[trade_id]

    def get_labor_burden_factor(self):
        self._load_all()
        return self._labor_burden_factor

    def get_equipment(self, equipment_id):
        self._load_all()
        if equipment_id not in self._equipment:
            raise KeyError(f"Equipment not found: {equipment_id}")
        return self._equipment[equipment_id]

    def get_region(self, region_id):
        self._load_all()
        if region_id not in self._regions:
            raise KeyError(f"Region not found: {region_id}")
        return self._regions[region_id]

    def get_assembly(self, assembly_id):
        self._load_all()
        if assembly_id not in self._assemblies:
            raise KeyError(f"Assembly not found: {assembly_id}")
        return self._assemblies[assembly_id]

    def list_materials(self):
        self._load_all()
        return list(self._materials.keys())

    def list_labor(self):
        self._load_all()
        return list(self._labor.keys())

    def list_equipment(self):
        self._load_all()
        return list(self._equipment.keys())

    def list_regions(self):
        self._load_all()
        return list(self._regions.keys())

    def list_assemblies(self):
        self._load_all()
        return list(self._assemblies.keys())
