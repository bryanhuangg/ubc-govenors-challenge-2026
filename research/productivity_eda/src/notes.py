"""What each variable tells us about the slack thesis. Numbers are filled from the computed stats."""
from __future__ import annotations


def f(x, nd=1, sign=False):
    if x is None:
        return "n/a"
    s = f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"
    return s.replace("-", "−")


def notes(V, S):
    """V: variables dict (with stats). S: story dict. Returns {id: (tag, reading, caveat)}."""
    st = lambda k: V[k]["stats"]
    ok = S["okun"]["u15"]
    sp = S["supply"]
    pr = S["prod"]
    ga = S["growth_acct"]
    out = {}

    s = st("ur15")
    out["ur15"] = ("supports",
        f"At {f(s['latest'])}% the unemployment rate sits exactly at its 2015 to 2019 average ({f(s['pre_mean'])}%), a stretch when the Bank's output gap averaged about zero. "
        f"The climb from {f(sp['u0'])}% (Jul 2022) to {f(sp['peak_u'])}% ({sp['peak_u_date']}) started from an overheated labour market, so the headline rise overstates how much slack opened up. "
        f"Read through Okun's law (2003 to 2019 fit), today's rate implies a gap of about {f(ok['last_implied'], sign=True)}%, not the Bank's {f(ok['last_gap'])}%.",
        "Trend unemployment (u*) moves with demographics: youth and recent newcomers have higher unemployment rates, which pushes u* up and would mean even less slack. "
        "Periodic LFS population revisions move the levels of employment and the labour force much more than the rate.")

    s = st("ur2554")
    out["ur2554"] = ("supports",
        f"Core-age unemployment ({f(s['latest'])}%) is also at its pre-pandemic norm ({f(s['pre_mean'])}%). This age group strips out most of the youth and retirement effects, "
        "so it is the cleaner read on cyclical slack, and it tells the same story as the headline rate.",
        "Monthly LFS changes have a standard error of roughly 0.1 to 0.2 pp. Use 3-month averages before reading anything into one month.")

    s = st("er2554")
    out["er2554"] = ("supports",
        f"The core-age employment rate is {f(s['latest'])}%, {f(s['vs_pre'], sign=True)} pp above its 2015 to 2019 average and in the {f(s['pctile'],0)}th percentile of its history since 1976. "
        "Employment rates do not depend on how people answer the job-search question, so this is the strongest labour-side evidence that slack is limited.",
        f"The series trends up because of rising women's participation (ADF p = {f(s['adf_p'],2)}, non-stationary), so its percentile overstates tightness somewhat. Compare it with recent years, not with the 1970s.")

    s = st("pr15")
    out["pr15"] = ("context",
        f"Participation ({f(s['latest'])}%) is below its 2015 to 2019 average ({f(s['pre_mean'])}%), mostly because the population is aging. "
        "That is a structural drag on labour input (the Bank's TLI), not a sign of discouraged workers waiting to come back.",
        "Do not read lower participation as hidden slack without first adjusting for age. The core-age rates above already do that.")

    s = st("pop15")
    out["pop15"] = ("context",
        f"Working-age population growth has collapsed from about 3.6% y/y in mid-2024 to {f(s['latest'],2)}% after the cuts to temporary-resident permits. "
        f"Since Jul 2022 the labour force grew {f(sp['lf_g'])}% while employment grew {f(sp['e_g'])}%: unemployment rose because supply outran hiring, not because jobs disappeared. "
        "With supply now barely growing, even modest hiring brings unemployment down.",
        "LFS population totals are projections tied to StatCan's demographic estimates and get revised. The 2025 and 2026 values are the least certain.")

    s = st("vacrate")
    out["vacrate"] = ("mixed",
        f"The vacancy rate ({f(s['latest'])}%) is right at its 2015 to 2019 level ({f(s['pre_mean'],2)}%). Labour demand is not weak by pre-pandemic standards, but it is not hot either.",
        "History starts in 2015, so the pre-pandemic window is the only benchmark available, and percentiles are computed over a short sample dominated by 2021 to 2022.")

    s = st("vu")
    out["vu"] = ("mixed",
        f"There are {f(s['latest'],2)} vacancies per unemployed person, close to the 2015 to 2019 average ({f(s['pre_mean'],2)}). "
        "Research on the Beveridge curve (Ball, Leigh and Mishra 2022; Benigno and Eggertsson 2023) finds wage and price pressure turns nonlinear only near V/U of 1, so this says 'normal', not 'tight'.",
        "It mixes two surveys: SEPH vacancies (payroll employers) over LFS unemployed. It is good for the trend, but don't over-read month-to-month moves.")

    s = st("lmi")
    out["lmi"] = ("supports",
        f"The Bank's labour market indicator combines several labour measures and is expressed in unemployment-rate units. At {f(s['latest'])} it reads tighter than the unemployment rate itself and below its 2015 to 2019 average ({f(s['pre_mean'],2)}). "
        "The Bank's own composite says the labour market has less slack than the headline rate.",
        "Quarterly and published with a lag. Check the Bank's indicators page for the exact component list before quoting it in Q&A.")

    s = st("bos_ls")
    out["bos_ls"] = ("against",
        f"Only {f(s['latest'],0)}% of firms report labour shortages, against a 2015 to 2019 average of {f(s['pre_mean'],0)}%. Firms do not feel labour-constrained, which is consistent with the Bank's excess-supply call.",
        "About 100 firms, chosen to mirror GDP composition. It is a balance of opinion, not a measured quantity, and tariff uncertainty may be depressing it beyond the labour market.")

    s = st("bos_cap")
    out["bos_cap"] = ("against",
        f"{f(s['latest'],0)}% of firms say they would have some or significant difficulty meeting an unexpected rise in demand, versus {f(s['pre_mean'],0)}% before the pandemic. On the firm side, spare capacity exists.",
        "This is the indicator most directly about output capacity, so it is the main counterweight to the labour-side evidence. A judge will raise it.")

    s = st("cu")
    out["cu"] = ("against",
        f"Industrial capacity utilization is {f(s['latest'])}%, {f(s['vs_pre'],1,True)} pp from its 2015 to 2019 average. Tariffs hit manufacturing and resources hardest, and this measure covers only those industries.",
        f"Covers industrial sectors only (roughly a quarter of GDP), and the latest available quarter is {s['end']}. It says little about services, where most of the labour market is.")

    s = st("gap_mpr")
    out["gap_mpr"] = ("against",
        f"The Bank's headline estimate is {f(s['latest'])}% for {s['end']} (the July MPR puts Q2 2026 at −1.5% to −0.5%). This is the number the thesis is arguing against. "
        f"Unemployment alone explains none of it: the unemployment-implied gap is {f(ok['last_implied'],1,True)}%, which leaves a wedge of {f(ok['last_wedge'],1)} pp that must come from output per worker.",
        "The full history is re-estimated every MPR, so past values here are today's view of the past, not what the Bank thought at the time. Real-time gaps get revised a lot (Champagne et al. 2018).")

    s = st("gap_if")
    out["gap_if"] = ("against",
        f"The integrated framework builds potential as trend labour input times trend labour productivity, and puts the gap at {f(s['latest'])}%. "
        "It is the estimate most exposed to the thesis: if trend productivity is lower than assumed, this gap shrinks one-for-one.",
        "TLP is the hardest part to pin down. The Bank's 2026 potential output assessment revised history up by about 0.4 pp a year after GDP and capital stock data revisions.")

    s = st("gap_emvf")
    out["gap_emvf"] = ("against",
        f"The filter-based estimate is the most negative at {f(s['latest'])}%. The 1 pp spread between the Bank's own methods is a measure of how uncertain the gap is.",
        "Statistical filters suffer from end-point bias: the last few quarters lean toward recent growth and get revised most.")

    s = st("rgdp")
    out["rgdp"] = ("context",
        f"Real GDP is up {f(s['latest'],2)}% y/y in {s['end']}, below the 2015 to 2019 pace ({f(s['pre_mean'],2)}%). With potential growth now about 1.1 to 1.2% (Bank of Canada 2026), growth this slow does not widen the gap much.",
        "Q2 2026 was boosted by temporary factors (the Bank's September statement). The level of GDP will be revised in the November release.")

    s = st("bgdp"); h = st("hours")
    out["bgdp"] = ("context",
        f"Business output grew {f(s['latest'],2)}% y/y while business hours grew {f(h['latest'],2)}%. Over the past year almost all output growth came from productivity, not more hours.",
        "Business sector excludes government, non-profits and owner-occupied housing, about three-quarters of GDP.")
    out["hours"] = ("mixed",
        f"Hours worked are flat ({f(h['latest'],2)}% y/y) after the population surge ended. Flat hours alongside rising output is the opposite of the labour-hoarding pattern in Q1.",
        "Hours come from the LFS and SEPH, benchmarked by StatCan's productivity program, and are revised with each release.")

    s = st("lp")
    out["lp"] = ("mixed",
        f"Productivity grew {f(s['latest'],2)}% y/y in {s['end']}. Q2 rose {f(pr['q_last'],2)}% q/q after {f(pr['q_prev'],2)}% in Q1. A rebound that fast after a dip looks cyclical (hoarding unwinding), "
        "and that cuts against the purely structural story.",
        "Quarterly productivity is noisy (output and hours are measured separately). Use 4-quarter changes or levels against trend for conclusions.")

    s = st("lp_dev")
    out["lp_dev"] = ("supports",
        f"Output per hour is {f(s['latest'],1)}% below its 2010 to 2019 trend ({f(pr['trend_pct_yr'],2)}% a year). This is the size of the hole. "
        f"It is about the same size as the {f(ok['last_wedge'],1)} pp Okun wedge, which is the link the thesis needs: the Bank's slack sits in productivity, not in unemployment. "
        "Whether it is slack depends on whether that output per hour comes back (cyclical) or is gone (structural).",
        "The trend depends on the fit window. A 2000 to 2019 window gives a slightly different slope, so show the result for both. The 2020 spike is a composition effect (low-wage jobs lost first).")

    out["lp_goods"] = ("context",
        f"Goods-sector productivity is up {f(st('lp_goods')['latest'],2)}% y/y versus {f(st('lp_serv')['latest'],2)}% in services. The Q1 2026 drop was concentrated in construction, agriculture and forestry.",
        "Goods output is volatile (weather, energy outages, wildfires), so swings here are often not about slack at all.")
    out["lp_serv"] = ("mixed",
        f"Services productivity ({f(st('lp_serv')['latest'],2)}% y/y) is running above its 2015 to 2019 average ({f(st('lp_serv')['pre_mean'],2)}%). This is where most hiring of newcomers happened, so it is where the composition reversal should show up first.",
        "Services real output is hard to measure (finance, real estate). Treat sector comparisons as suggestive.")

    s = st("avgh")
    out["avgh"] = ("against",
        f"Average hours per job are {f(s['latest'],1)}% below their 2015 to 2019 level, the {f(s['pctile'],0)}th percentile of their history. Shorter hours are an intensive-margin form of slack that the unemployment rate never sees.",
        f"There is a strong downward trend (ADF p = {f(s['adf_p'],2)}): aging, more part-time work and sector mix all lower hours. Part of the gap is structural, so compare with a trend, not a level.")

    out["mfp"] = ("supports",
        f"Multifactor productivity fell {f(st('mfp')['latest'],1)}% in 2023. It averaged {f(ga['2020-2023']['mfp'],2)}% a year in 2020 to 2023 versus {f(ga['2010-2019']['mfp'],2)}% in 2010 to 2019. Persistent MFP weakness is the hallmark of a structural (lower potential) productivity problem, not a cyclical one.",
        "Annual and ends in 2023, with 2022 and 2023 still preliminary. MFP is a residual, so it absorbs measurement error and utilization swings (Basu, Fernald and Kimball 2006).")
    out["capint"] = ("supports",
        f"Capital deepening subtracted {f(abs(st('capint')['latest']),2)} pp from productivity growth in 2023. Hours grew faster than the capital stock as the population surged, so each hour had less capital behind it. "
        "This matches the Bank's finding that newcomer inflows lowered capital per hour by about 4%. It is a supply-side drag that lowers potential, not slack.",
        "Capital input uses StatCan's capital services. Weak business investment after the tariffs means this drag does not reverse on its own.")
    out["labcomp"] = ("context",
        f"Labour composition still added {f(st('labcomp')['latest'],2)} pp in 2023. StatCan measures composition by education and experience, and many newcomers are well educated, "
        "so this measure misses the wage-based composition drag the Bank estimates (newcomers earning about 60% less).",
        "This is why a wage-weighted composition adjustment is worth building: the official index does not capture the effect the thesis relies on.")

    s = st("npr")
    out["npr"] = ("supports",
        f"Non-permanent residents were {f(s['latest'],2)}% of the population in {s['end']}, down from a peak of {f(s['max'],2)}% ({s['max_date']}). "
        "The Bank's assessment attributes about 70% of the recent fall in labour productivity to the capital-dilution and composition effects of this inflow. As the share falls, measured productivity should recover without any change in slack.",
        "This cuts both ways in Q&A: measured productivity can rise just because the workforce mix changes. A composition-adjusted series is needed before claiming a cyclical rebound.")

    s = st("us_lp")
    out["us_lp"] = ("context",
        f"US productivity is up {f(pr['us_since19'],1)}% since 2019Q4 versus {f(pr['ca_since19'],1)}% in Canada. StatCan finds the whole post-pandemic Canada-US gap in unit labour cost growth comes from this productivity gap.",
        "Nonfarm business (BLS) and business sector (StatCan) differ in coverage. Compare growth paths, not levels.")

    c = S["costs"]
    out["ulc"] = ("supports",
        f"Unit labour costs are up {f(c['ulc'],1)}% y/y versus {f(c['ulc_pre'],1)}% on average in 2015 to 2019. Compensation per hour (+{f(c['comp'],1)}%) is outrunning productivity (+{f(c['lp'],1)}%). Costs are rising at a pace above what 2% inflation needs, which is hard to square with a lot of slack.",
        "ULC jumped in 2026 partly because Q1 productivity fell. One more strong productivity quarter would pull it back down quickly.")
    out["comp"] = ("supports",
        f"Compensation per hour is up {f(c['comp'],1)}% y/y versus {f(c['comp_pre'],1)}% before the pandemic. Hourly pay growing well above trend productivity is a symptom of limited slack.",
        "This includes employer social contributions and benefits, so it can diverge from survey wage measures, which are closer to 3%.")
    s = st("lshare")
    out["lshare"] = ("against",
        f"The labour share is {f(s['latest'],1)} (2017 = 100), below its 2015 to 2019 average of {f(s['pre_mean'],1)}. In the New Keynesian Phillips curve (Galí and Gertler 1999), the labour share is real marginal cost. "
        "A falling share means labour costs are not pushing prices up. The squeeze here comes from output prices jumping, not from weak pay.",
        "The Q2 2026 drop is mostly the oil shock lifting the output deflator (energy profits rise, labour's share falls). Strip out energy before using it as a cost-pressure gauge.")
    out["defl"] = ("context",
        f"Business output prices are up {f(st('defl')['latest'],1)}% y/y, the {f(st('defl')['pctile'],0)}th percentile of history. This is the terms-of-trade side of the oil shock, and it is why the labour share fell.",
        "This is a value-added deflator: it rises with export prices, so it is not a consumer-price measure.")
    s = st("ulc_te")
    out["ulc_te"] = ("supports",
        f"The Bank's whole-economy unit labour cost series is up {f(s['latest'],1)}% y/y, above the 2015 to 2019 average of {f(s['pre_mean'],1)}%. It confirms the business-sector reading over a broader scope.",
        "Defined as labour income over nominal GDP, so oil-driven nominal GDP gains pull it down. That makes the elevated reading more notable, not less.")
    for k, lab in [("w_lfsm", "LFS-Micro, which adjusts for workforce composition"), ("w_seph", "SEPH (payroll data)"),
                   ("w_nac", "National Accounts"), ("w_lfs", "LFS (household survey)")]:
        s = st(k)
        out[k] = ("supports" if s["vs_pre"] > 0.3 else "mixed",
            f"Wage growth by {lab} is {f(s['latest'],1)}% y/y versus {f(s['pre_mean'],1)}% in 2015 to 2019. Wage growth near 3% minus trend productivity of about 1% is roughly consistent with 2% inflation, so this reads as 'no slack' rather than 'overheating'.",
            "Monthly LFS wages slowed to 2.0% y/y in August 2026, after this quarterly reading. Watch whether the other measures follow.")
    s = st("cpi_trim")
    out["cpi_trim"] = ("context",
        f"CPI-trim is {f(s['latest'],1)}% ({s['end']}), on target. This is the outcome variable: if slack is small and the oil shock spreads into other prices, it is the first core measure that would show it.",
        "Trimmed-mean measures are revised as seasonal factors update. Use the latest vintage.")
    s = st("cpi_median")
    out["cpi_median"] = ("context",
        f"CPI-median is {f(s['latest'],1)}% ({s['end']}). Both preferred core measures are near 2%, so there is no sign yet of second-round effects from the oil shock.",
        "As with CPI-trim, it is revised when seasonal factors change.")
    out["us_ulc"] = ("context",
        f"US unit labour costs are up {f(st('us_ulc')['latest'],1)}% y/y, about half Canada's pace. Faster US productivity explains the difference.",
        "BLS revises quarterly productivity and costs substantially in the second release.")
    return out
