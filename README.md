# Construction Estimating Data

A structured repository of construction cost estimating data organized by CSI MasterFormat divisions. Includes material costs, labor rates, equipment rates, and regional adjustment factors.

## Project Structure

```
data/
  materials/       - Material unit costs by CSI division
  labor/           - Labor rates by trade
  equipment/       - Equipment rental/ownership rates
  regional/        - Regional cost adjustment factors
  assemblies/      - Pre-built assembly cost data
estimator/         - Python library for building estimates
examples/          - Example estimate scripts
```

## Data Organization

Material costs follow the **CSI MasterFormat** division structure:

| Division | Description |
|----------|-------------|
| 03 | Concrete |
| 04 | Masonry |
| 05 | Metals |
| 06 | Wood, Plastics, Composites |
| 07 | Thermal & Moisture Protection |
| 08 | Openings |
| 09 | Finishes |
| 22 | Plumbing |
| 23 | HVAC |
| 26 | Electrical |
| 31 | Earthwork |
| 32 | Exterior Improvements |

## Quick Start

```python
from estimator import Estimate

est = Estimate(name="Office Renovation", region="southeast")

est.add_material("concrete_3000psi", quantity=150, unit="cy")
est.add_labor("carpenter", hours=320)
est.add_equipment("backhoe_medium", days=5)

summary = est.summarize()
print(summary)
```

## Usage

```bash
# Install dependencies
pip install -r requirements.txt

# Run the example estimate
python examples/office_renovation.py

# Run tests
pytest tests/
```

## Data Sources

Cost data is representative and intended for estimating purposes. Always verify against current local pricing for actual project bids.

## License

MIT
