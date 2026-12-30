"""Reading page of this model. Run: python reading_page.py"""
from model import Scenario, solve
from page import bars, build, line

PRICE, HEAT = (35, 90, 45, 70), (1.2, 1.8, 1.4, 1.6)


def run(cop=3.0, backup=90.0, pump=2):
    return solve(Scenario(PRICE, HEAT, 300, 6, pump, cop=cop, backup_heat_eur_mwh=backup))


def study():
    r, b = run(), run(pump=0); q = r['dispatch']; hours = [f'Hour {k} ({p} EUR)' for k, p in enumerate(PRICE, 1)]; save = lambda c, h: run(c, h, 0)['total_cost_eur'] - run(c, h)['total_cost_eur']
    cops, back = [2, 2.5, 3, 3.5, 4, 4.5, 5, 6], list(range(20, 141, 10)); val = [[save(c, h) for c in cops] for h in back]
    pct = 100*(1 - r['total_cost_eur']/b['total_cost_eur'])
    return dict(repo='electrolyzer-waste-heat-district-energy', thanks='Thank you to the author. I took only the topic from this thesis. The model, the numbers and the text here are my own.',
      refs=[('Vilma Saranpää', 'Electrolyser waste heat utilization in district heating applications, techno-economic optimization study', 'Thesis, Aalto University, 2024', 'https://aaltodoc.aalto.fi/items/fec32b74-ee9f-46a1-b183-85e726036c4b')],
      title='Can the waste heat of an electrolyzer warm homes?',
      lead='Part of the electricity in an electrolyzer ends up as heat. A heat pump could make it warm enough for district heating. I plan four hours to see what that saves.',
      guess=('the hydrogen amount is fixed. Can the waste heat still lower the cost?', f'Yes. In the example the operating cost falls by {pct:.0f} %, because the recovered heat replaces expensive backup heat.'),
      chapters=[dict(h='Hydrogen is made when power is cheap', t='The plant must make 300 kg in four hours. It runs at full power in the two cheapest hours and stops in the most expensive one. The number in brackets is the power price in EUR per MWh.', x='', y='Electrolyzer, MW', yr=[0, 7], bar=1, dec=1, traces=[bars('Electrolyzer', hours, [p['electrolyzer_mw'] for p in q])]),
                dict(h=f'The heat pump covers {r["heat_pump_output_mwh"]:.1f} of {sum(HEAT):.0f} MWh of heat', t='Waste heat only exists while the electrolyzer runs, and the model has no heat storage. Backup heat fills the gaps.', x='', y='Heat, MW', yr=[0, 2.2], bar=1, dec=1, traces=[bars('Heat pump', hours, [p['heat_pump_output_mw'] for p in q]), bars('Backup heat', hours, [p['backup_heat_mw'] for p in q])]),
                dict(h=f'The cost falls from {b["total_cost_eur"]:.0f} to {r["total_cost_eur"]:.0f} EUR', t='These are only the running costs of four hours. The heat pump itself also costs money, and I have not included that.', x='', y='EUR for four hours', yr=[0, 1500], bar=1, dec=0, traces=[bars('Operating cost', ['Without heat pump', 'With heat pump'], [b['total_cost_eur'], r['total_cost_eur']])])],
      tool=dict(t='Change the price of backup heat and the performance of the heat pump. A performance of 3 means 3 units of heat from 1 unit of electricity.', x='Price of backup heat, EUR per MWh', y='Saved, EUR', yr=[0, 600], xr=[15, 145], s=[dict(name='Backup heat', unit='EUR/MWh', v=back, start=7), dict(name='Heat pump performance', unit='', v=cops, start=2)],
                val=[[round(max(0, v), 3) for v in a] for a in val], text=[[f'{max(0, v):.0f} EUR saved in four hours' for v in a] for a in val]),
      inputs=[('Power prices', '35, 90, 45 and 70 EUR/MWh', 'own assumption'), ('Heat demand', '1.2, 1.8, 1.4 and 1.6 MW', 'own assumption'), ('Electrolyzer', '6 MW, 52 kWh per kg, 300 kg to make', 'own assumption'), ('Heating value of hydrogen (HHV)', '39.4 kWh per kg', ('NREL presentation, slide 9', 'https://www.energy.gov/sites/default/files/2021-05/8-jacobthorson-nrelhydrogenslides.pdf')), ('Usable share of the waste heat', '80 %', 'own assumption'), ('Heat pump', '2 MW of heat, performance 3', 'own assumption'), ('Backup heat', '90 EUR/MWh', 'own assumption')],
      limits='Only four hours are modelled. Temperatures, heat storage, network losses, start-up and the investment cost are missing.')


if __name__ == '__main__':
    build(study())
