"""Assemble the EDA page: data/processed/eda.json + notes + story text -> site/index.html"""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from notes import notes, f  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
D = json.loads((ROOT / "data/processed/eda.json").read_text())
V, S = D["variables"], D["story"]
N = notes({k: {"stats": v["stats"]} | v for k, v in V.items()}, S)
for k, (tag, reading, caveat) in N.items():
    V[k].update(tag=tag, reading=reading, caveat=caveat)
missing = [k for k in V if "tag" not in V[k]]
assert not missing, missing

ok, ok25, sp, pr, ga, c = S["okun"]["u15"], S["okun"]["u25"], S["supply"], S["prod"], S["growth_acct"], S["costs"]
st = lambda k: V[k]["stats"]

slack_ids = ["ur15", "ur2554", "er2554", "lmi", "vacrate", "vu", "bos_ls", "bos_cap", "cu", "avgh"]
score = [st(k)["signal"] for k in slack_ids]

D["text"] = {
    "verdict": (f"The labour market shows little slack: unemployment ({f(st('ur15')['latest'])}%) is at its 2015 to 2019 average and core-age employment is near a record. "
                f"The Bank's {f(ok['last_gap'])}% output gap comes from the output side, because output per hour is {f(abs(st('lp_dev')['latest']))}% below its pre-pandemic trend. "
                "Whether slack is smaller than it looks depends on whether that productivity shortfall is structural."),
    "tiles": [
        {"label": f"Bank of Canada output gap, {st('gap_mpr')['end'][:4]}Q1", "value": f"{f(ok['last_gap'])}%", "note": "July MPR range for Q2: −1.5% to −0.5%"},
        {"label": "Gap implied by unemployment (Okun, 2003 to 2019 fit)", "value": f"{f(ok['last_implied'],1,True)}%", "note": f"Unemployment {f(ok['last_u'])}% in {ok['last_date'][:4]}Q1"},
        {"label": f"Labour productivity vs 2010 to 2019 trend, {pr['last'][:4]}Q2", "value": f"{f(st('lp_dev')['latest'])}%", "note": f"Trend growth {f(pr['trend_pct_yr'],2)}% a year"},
        {"label": "Trend unemployment needed to explain the Bank's gap", "value": f"{f(ok['breakeven_ustar'])}%", "note": f"Lowest quarterly rate in 2003 to 2019: {f(ok['u_min_2003_19'])}%"},
    ],
    "score": {"tighter": score.count("tighter"), "normal": score.count("normal"), "looser": score.count("looser"), "ids": slack_ids},
    "f1": dict(
        h="Unemployment can't explain the Bank's output gap",
        p=(f"Fitting the Bank's output gap on the unemployment rate over 2003 to 2019 gives an Okun coefficient of {f(ok['beta'],2)} (R² {f(ok['r2'],2)}, {ok['n']} quarters). "
           f"Applied to today's unemployment, that relationship puts the gap at {f(ok['last_implied'],1,True)}%. The Bank's estimate is {f(ok['last_gap'])}%, a wedge of {f(ok['last_wedge'],1)} pp. "
           f"For unemployment alone to justify the Bank's number, trend unemployment would have to be {f(ok['breakeven_ustar'])}%, below any quarter from 2003 to 2019. The core-age version gives the same answer (wedge {f(ok25['last_wedge'],1)} pp, breakeven u* {f(ok25['breakeven_ustar'])}%)."),
        cav="The fit assumes a constant trend unemployment rate. The table shows how the implied gap changes if u* is lower than the fit says. The wedge only closes if u* is about 5.4%."),
    "f2": dict(
        h="The rise in unemployment was supply-led",
        p=(f"Since July 2022 the labour force grew {f(sp['lf_g'])}% and employment {f(sp['e_g'])}%. Employment kept growing at about 1.7% a year. Unemployment rose from {f(sp['u0'])}% to a peak of {f(sp['peak_u'])}% because "
           f"population growth (+{f(sp['pop_g'])}% over the same period) outran hiring. That is a different kind of slack from layoffs: it fades on its own once population growth slows, which it now has."),
        cav="Some of the newcomers are slack in a real sense: they want work and do not have it. The point is that the unemployment rate's rise mostly reflects supply, not a collapse in labour demand."),
    "f3": dict(
        h="Output per hour is about 3% below its pre-pandemic path",
        p=(f"Business-sector productivity is {f(abs(st('lp_dev')['latest']))}% below a log-linear trend fitted to 2010 to 2019 ({f(pr['trend_pct_yr'],2)}% a year). "
           f"Since 2019Q4, Canadian output per hour is up {f(pr['ca_since19'])}% against {f(pr['us_since19'])}% in the US. This shortfall is roughly the same size as the Okun wedge, which is why productivity decides the slack question."),
        cav="A trend fitted to a different window changes the size of the gap. The structural-or-cyclical question cannot be answered from this chart alone."),
    "f4": dict(
        h="The productivity slowdown is capital dilution and weak MFP, not workforce skills",
        p=(f"In 2010 to 2019, labour productivity grew {f(ga['2010-2019']['lp'],2)}% a year: {f(ga['2010-2019']['capint'],2)} pp from capital intensity, {f(ga['2010-2019']['labcomp'],2)} pp from labour composition and {f(ga['2010-2019']['mfp'],2)} pp from MFP. "
           f"In 2020 to 2023 it grew {f(ga['2020-2023']['lp'],2)}% a year, with MFP at {f(ga['2020-2023']['mfp'],2)} pp. In 2022 and 2023 capital intensity subtracted from growth as hours grew faster than the capital stock. "
           "Persistently negative MFP and capital dilution are supply-side problems, which supports reading the productivity gap as lower potential."),
        cav="Annual data end in 2023, and 2022 to 2023 are preliminary. 2020 to 2021 swings are pandemic composition effects. The official labour-composition index is education-based and misses the wage-based newcomer effect."),
    "f5": dict(
        h="The counter-evidence: firms are running below capacity",
        p=(f"Average hours per job are {f(abs(st('avgh')['latest']))}% below their 2015 to 2019 level, and industrial capacity utilization is {f(abs(st('cu')['vs_pre']))} pp below its pre-pandemic average. "
           f"Only {f(st('bos_cap')['latest'],0)}% of firms in the Business Outlook Survey would struggle to meet extra demand (pre-pandemic: {f(st('bos_cap')['pre_mean'],0)}%). "
           "If the productivity gap is spare capacity inside firms, it is real slack, just not slack the unemployment rate can see."),
        cav="Average hours have a long downward trend from aging and part-time work, so not all of the gap is cyclical. Capacity utilization covers industrial sectors only."),
    "f6": dict(
        h="Costs are rising faster than slack would allow",
        p=(f"Business-sector unit labour costs are up {f(c['ulc'])}% y/y: compensation per hour +{f(c['comp'])}%, productivity +{f(c['lp'])}%. Before the pandemic ULC growth averaged {f(c['ulc_pre'])}%. "
           f"Core inflation is at target for now (CPI-trim {f(st('cpi_trim')['latest'])}%), but labour costs at this pace are the channel through which the oil shock could become persistent."),
        cav=f"The labour share fell to {f(st('lshare')['latest'],1)} because the oil shock lifted output prices ({f(c['defl'],1)}% y/y). In New Keynesian terms real marginal cost is falling, which works against a hike."),
    "sens": ok["sens"],
}

html = (ROOT / "src/template.html").read_text()
html = html.replace("/*__DATA__*/null", json.dumps(D, separators=(",", ":"), default=float))
(ROOT / "site").mkdir(exist_ok=True)
(ROOT / "site/index.html").write_text(html)
print("wrote site/index.html", round(len(html) / 1e3), "KB", "| score", D["text"]["score"])
