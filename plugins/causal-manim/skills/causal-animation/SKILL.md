---
name: causal-animation
description: Analyze CSV or Excel data for a treatment-outcome story, summarize a regression-based causal explanation, and generate a Manim walkthrough script.
---

# Causal Animation

Use this skill when the user wants to explain causal AI from tabular data with animation.

## Goals

- Inspect raw `.csv` or `.xlsx` data
- Identify the likely treatment, target, and control variables
- Produce a simple regression-style summary of the treatment effect
- Turn the summary into a Manim scene script that teaches the causal workflow

## Workflow

1. Confirm the dataset path and, if possible, the intended:
   - treatment variable
   - outcome or target variable
   - control variables
2. Run the analyzer script:

```powershell
python .\scripts\analyze_causal_data.py `
  --input "<dataset-path>" `
  --treatment <treatment-column> `
  --target <target-column> `
  --controls <control-1> <control-2> `
  --output ".\outputs\analysis.json"
```

3. Generate the Manim scene:

```powershell
python .\scripts\generate_manim_scene.py `
  --analysis ".\outputs\analysis.json" `
  --output ".\outputs\scene.py"
```

4. If Manim is installed, render the scene:

```powershell
manim -pqh .\outputs\scene.py CausalWalkthrough
```

## Guidance

- Explain clearly that regression from observational data is not automatic proof of causality.
- Use the treatment coefficient as an educational proxy for "estimated effect after controlling for
  the listed confounders."
- If the user has not specified treatment and target columns, inspect the dataset and suggest a
  plausible mapping before running the model.
- Prefer short, visual explanations in the generated animation:
  - raw data
  - confounders
  - regression adjustment
  - estimated effect
  - caution about assumptions
