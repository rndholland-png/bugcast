
import os, sys, argparse, yaml
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from bugcast.weather import fetch_forecast
from bugcast.engine import RULES, pick_top_action
from bugcast.generate import gbp_post, faq_block, schema_faq, schema_service

# Load config.yaml
cfg_path = os.path.join(ROOT, 'config.yaml')
if os.path.exists(cfg_path):
    cfg = yaml.safe_load(open(cfg_path))
else:
    cfg = {}

DEFAULT_DAYS = cfg.get('forecast_days', 7)
DEFAULT_THRESHOLDS = {k: v.get('threshold', 50) for k, v in cfg.get('pests', {}).items()}
DEFAULT_INPUT = cfg.get('locations_file', 'data/service_areas.csv')
DEFAULT_OUT = cfg.get('out_dir', 'out')

def main():
    parser = argparse.ArgumentParser(description="BugCast – Predictive Local SEO for Pest Control")
    parser.add_argument("--input", default=DEFAULT_INPUT, help="Path to CSV of service areas")
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS, help="Days to forecast")
    parser.add_argument("--out", default=DEFAULT_OUT, help="Output folder")
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)
    import pandas as pd

    areas = pd.read_csv(args.input)
    actions = []
    for _, row in areas.iterrows():
        if pd.isna(row.get("lat")) or pd.isna(row.get("lon")):
            continue
        city = f"{row.get('city','')}, {row.get('state','')}".strip().strip(',')
        try:
            forecast = fetch_forecast(float(row["lat"]), float(row["lon"]), days=args.days)
        except Exception as e:
            print(f"{city}: fetch failed -> {e}")
            continue
        for pest, rule in RULES.items():
            thresh = DEFAULT_THRESHOLDS.get(pest, 50)
            act = pick_top_action(city, pest, forecast, rule, thresh)
            if act:
                act['gbp_post'] = gbp_post(act['city'], act['pest'], act['score'], act['date'])
                faqs = faq_block(act['city'], act['pest'])
                act['faq_json'] = schema_faq(act['city'], act['pest'], faqs)
                act['service_json'] = schema_service(act['city'], act['pest'])
                actions.append(act)

    df = pd.DataFrame(actions)
    df.to_csv(os.path.join(args.out, "pest_actions.csv"), index=False)
    with open(os.path.join(args.out, "gbp_posts.md"), "w") as f:
        for _, r in df.iterrows():
            f.write(f"### {r['city']} – {r['pest']} ({r['date']})\n\n{r['gbp_post']}\n\n")
    with open(os.path.join(args.out, "faq_schema.json"), "w") as f:
        f.write("\n\n".join(df["faq_json"].tolist()))
    with open(os.path.join(args.out, "service_schema.json"), "w") as f:
        f.write("\n\n".join(df["service_json"].tolist()))
    print(f"✅ Wrote {len(df)} actions to {args.out}/pest_actions.csv")

if __name__ == "__main__":
    main()
