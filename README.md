# 🐞 BugCast — Predictive Local SEO for Pest Control

BugCast forecasts pest activity by city (up to 16 days ahead) using weather data
and auto-generates:
- Google Business Profile posts
- FAQPage JSON-LD and Service JSON-LD
- A prioritized action sheet (city × pest × date × score)

## Quick Start
To run from the command line:
    pip install -r requirements.txt
    python scripts/run_cli.py --input data/service_areas.csv --days 16 --out out

Outputs:
- out/pest_actions.csv — prioritized pest alerts
- out/gbp_posts.md — GBP post text
- out/faq_schema.json, out/service_schema.json — structured data

## Configuration
Edit thresholds, forecast days, and file paths in config.yaml:
    forecast_days: 16
    pests:
      ants:
        threshold: 45
      mosquitoes:
        threshold: 45
      rodents:
        threshold: 40
    locations_file: data/service_areas.csv
    out_dir: out

## Folder Structure
    bugcast/
    ├── bugcast/                # core package (engine, weather, generator)
    ├── scripts/                # CLI
    ├── data/                   # input city list
    ├── out/                    # generated outputs
    ├── config.yaml
    ├── requirements.txt
    ├── README.md
    └── .gitignore
