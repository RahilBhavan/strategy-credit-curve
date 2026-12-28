"""Synthetic date sensitivity only. Fixed illustrative prices and benchmark curves."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import inputs, curve, run


def scenario(day):
    source = Path(__file__).resolve().parents[1]/'data/scenarios/later-date'
    with TemporaryDirectory() as directory:
        market, rates = [Path(directory)/name for name in ('market-inputs.json','rates.json')]
        for path in (market, rates):
            data = json.loads((source/path.name).read_text())
            if data['kind'] != 'synthetic_scenario':
                raise ValueError('Do not redate observed inputs')
            data['valuation_date'] = day
            path.write_text(json.dumps(data))
        data = inputs.load(market, rates)
    data["scenario_daily_strc"] = day == "2026-12-21"
    return data


def comparison():
    matrix = {}
    for day in ('2026-10-21','2026-12-21'):
        data = scenario(day)
        for row in curve.build(data)['rows']:
            matrix.setdefault(row['ticker'], {})[day] = row['effective_yield']
        for row in run.note_scenarios(inputs=data)['notes']:
            name = row['terms']['name']
            for item in row['scenarios']:
                key = f"{name} vol={item['vol_assumption']} spread={item['spread_assumption']}"
                matrix.setdefault(key, {})[day] = item['value_per_1000_usd']
    return matrix


if __name__ == '__main__':
    print(json.dumps({'kind':'synthetic_scenario','preferred':'effective annual yield as fraction',
                      'notes':'USD per 1000 face','rows':comparison()},indent=2))
