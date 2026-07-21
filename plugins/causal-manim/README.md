# Causal Manim

Causal Manim is a local Codex plugin scaffold for teaching causal AI with Manim.
It takes raw tabular data from `.csv` or `.xlsx`, summarizes a regression-based causal story,
and generates a Manim scene script that explains the workflow in a visual way.

## What it does

- Loads CSV and Excel datasets
- Identifies treatment, outcome, and control variables from your input
- Fits a simple regression-style model to estimate the treatment effect
- Produces a JSON analysis brief for downstream automation
- Generates a Manim script that animates the data-to-causality pipeline

## Main workflow

1. Analyze a dataset:

```powershell
python .\scripts\analyze_causal_data.py `
  --input "C:\data\marketing.xlsx" `
  --sheet "Sheet1" `
  --treatment ad_spend `
  --target sales `
  --controls price season discount `
  --output ".\outputs\marketing_analysis.json"
```

2. Generate a Manim scene:

```powershell
python .\scripts\generate_manim_scene.py `
  --analysis ".\outputs\marketing_analysis.json" `
  --output ".\outputs\marketing_scene.py"
```

3. Render the scene after installing Manim:

```powershell
manim -pqh .\outputs\marketing_scene.py CausalWalkthrough
```

## Notes

- The generated regression summary is educational. It helps explain how causal AI workflows often
  start from observational data, but it does not prove causality on its own.
- For stronger causal claims, pair this with domain assumptions, DAGs, interventions, or dedicated
  causal libraries such as DoWhy, EconML, or CausalML.
