"""Landing dashboard and guided jury story."""
from base64 import b64encode
from html import escape

import streamlit as st

from .config import DEFAULT, Settings
from .engineering import buyer_monthly, installed_comparison
from .investment import gates
from .model import comparator, nameplate, simulate
from .ui import BACKUP, BLUE, HEAT, INK, activate_preset, baseline, engineering_markup, fmt, navigate, note, option_labels, svg_asset, tr, workspace_bar


def hero(*, show_lab=False):
    with st.container(key="campus_hero_group"):
        campus_hero()
    if show_lab:
        st.button(tr("Open scenario lab", "Szenarien öffnen"), type="primary", on_click=navigate,
                  args=("Scenario lab",), key="campus_lab", icon=":material/tune:")


def campus_hero():
    details = (
        (tr("Initial computing capacity", "IT-Leistung zum Start"), "50 MW"),
        (tr("Computing capacity at full build", "IT-Leistung im Vollausbau"), "75 MW"),
        (tr("Proposed grid connection", "Geplanter Netzanschluss"), "100 MW"),
        (tr("First heat pump capacity", "Leistung der ersten Wärmepumpe"), "5 MWth"),
    )
    rows = "".join(f'<div><dt>{escape(label)}</dt><dd>{engineering_markup(value)}</dd></div>'
                   for label, value in details)
    intro = tr(
        "An Austrian data centre concept that turns server waste heat into a useful heat supply. The servers stay cool even when the customer needs no heat.",
        "Ein österreichisches Rechenzentrumskonzept, das Serverabwärme nutzbar macht. Die Server bleiben auch dann gekühlt, wenn der Abnehmer keine Wärme braucht.",
    )
    paused = st.session_state.get("campus_motion_paused")
    offline = st.session_state.get("campus_buyer_offline", False)
    source = svg_asset("campus-flow.svg", bool(paused), offline)
    still = source if paused else svg_asset("campus-flow.svg", True, offline)
    equipment = (tr("Grid", "Netz"), tr("Servers", "Server"),
                 tr("Heat pump", "Wärme\u00adpumpe"), tr("Heat user", "Ab\u00adnehmer"))
    equipment_labels = "".join(f"<span>{escape(label)}</span>" for label in equipment)
    state = (tr("Heat buyer offline", "Keine Wärmeabnahme") if offline else
             tr("Heat delivery", "Wärmelieferung"))
    explanation = (tr("The heat pump stops. The dry coolers keep the servers running.",
                      "Die Wärmepumpe steht. Die Trockenkühler kühlen die Server weiter.") if offline else
                   tr("The heat pump lifts the temperature of captured server heat for the nearby customer.",
                      "Die Wärmepumpe hebt die Temperatur der Serverabwärme für den Abnehmer an."))
    mark = svg_asset("thermocircular-mark.svg")
    alt = tr("Campus cutaway with rooftop solar, liquid-cooled racks, independent dry coolers, a heat pump and a customer heat meter.",
             "Campus im Schnitt mit Photovoltaik, flüssiggekühlten Racks, unabhängigen Trockenkühlern, Wärmepumpe und Wärmezähler beim Abnehmer.")
    st.html(f"""<section class="tc-hero">
        <div>
          <div class="tc-hero-brand"><img src="{mark}" alt=""><div class="tc-kicker">Infineon InnoScope Challenge 2026</div></div>
          <h1>ThermoCircular <span>AI Campus</span></h1><p>{escape(intro)}</p>
          <div class="tc-team"><strong>Syed Danish Ali &amp; Lara Haselsteiner</strong>
            <span>TU Wien (Technische Universität Wien)</span></div>
        </div>
        <figure class="tc-campus">
          <div class="tc-scene-heading">{escape(tr("Campus cutaway", "Campus im Schnitt"))}<small>{escape(tr("Concept illustration", "Konzeptdarstellung"))}</small></div>
          <div class="tc-campus-scene{' tc-motion-auto' if paused is None else ''}">
            <img class="tc-motion-art" src="{source}" alt="{escape(alt)}">
            <img class="tc-still-art" src="{still}" alt="{escape(alt)}">
            <div class="tc-callout tc-solar-label" aria-hidden="true">{escape(tr("Rooftop solar", "Photovoltaik"))}</div>
            <div class="tc-callout tc-cooler-label" aria-hidden="true">{escape(tr("Dry coolers", "Trockenkühler"))}</div>
          </div>
          <div class="tc-equipment">{equipment_labels}</div>
          <figcaption>
            <div class="tc-flow-legend">
              <span class="tc-electric-flow">{escape(tr("Grid power", "Netzstrom"))}</span>
              <span class="tc-heat-flow">{escape(tr("Recovered heat", "Abwärme"))}</span>
              <span class="tc-return-flow">{escape(tr("Return water", "Rücklaufwasser"))}</span>
            </div>
            <div class="tc-scene-state" aria-live="polite"><strong>{escape(state)}</strong> {escape(explanation)}</div>
          </figcaption>
        </figure>
    </section>""")
    with st.container(key="campus_animation_control"):
        mode, motion = st.columns(2)
        mode.button(tr("Show heat delivery", "Wärmelieferung zeigen") if offline
                    else tr("Show buyer outage", "Abnahmeausfall zeigen"),
                    on_click=toggle_campus_buyer, key="campus_buyer", width="stretch",
                    help=tr("Switch the illustration between useful heat delivery and independent cooling.",
                            "Zwischen Wärmelieferung und unabhängiger Kühlung in der Grafik wechseln."))
        with motion:
            if paused is None:
                with st.container(key="campus_auto_pause"):
                    campus_motion_button(False)
                with st.container(key="campus_auto_play"):
                    campus_motion_button(True)
            else:
                campus_motion_button(paused)
    st.html(f'<div class="tc-brief"><dl>{rows}</dl></div>')


def toggle_campus_buyer():
    st.session_state["campus_buyer_offline"] = not st.session_state.get("campus_buyer_offline", False)


def campus_motion_button(paused):
    st.button(tr("Play campus animation", "Campus-Animation abspielen") if paused
              else tr("Pause campus animation", "Campus-Animation pausieren"),
              key="campus_play" if paused else "campus_pause", on_click=set_campus_motion,
              args=(not paused,), width="stretch",
              icon=":material/play_arrow:" if paused else ":material/pause:")


def set_campus_motion(paused):
    st.session_state["campus_motion_paused"] = paused


def project_story():
    with st.container(key="project_story"):
        st.subheader(tr("The challenge", "Die Herausforderung"))
        st.markdown(tr(
            "AI servers use a lot of electricity and release heat whenever they run. A nearby customer can use some of that heat "
            "when it has enough demand and the heat is delivered at the right temperature.",
            "KI-Server verbrauchen viel Strom und geben im Betrieb Wärme ab. Ein Abnehmer in der Nähe kann einen Teil "
            "davon nutzen, wenn genügend Bedarf besteht und die Wärme auf dem passenden Temperaturniveau ankommt.",
        ))
        st.subheader(tr("How the proposed campus works", "So funktioniert der geplante Campus"))
        steps = (
            (tr("Power AI servers", "KI-Server mit Strom versorgen"),
             tr("The grid and on-site solar supply the computing equipment and campus systems.",
                "Das Stromnetz und die Photovoltaik vor Ort versorgen die Rechner und die Gebäudetechnik.")),
            (tr("Collect server heat", "Serverabwärme aufnehmen"),
             tr("Liquid cooling draws heat directly from the chips into a cooling loop.",
                "Eine Flüssigkeitskühlung nimmt die Abwärme direkt an den Chips auf.")),
            (tr("Raise the temperature", "Temperatur anheben"),
             tr("An electric heat pump raises the water temperature to the level the customer needs.",
                "Eine elektrische Wärmepumpe hebt die Wassertemperatur auf das vom Abnehmer benötigte Niveau.")),
            (tr("Deliver useful heat", "Nutzbare Wärme liefern"),
             tr("An insulated pipe carries hot water to the customer. A meter records the heat actually delivered.",
                "Eine gedämmte Leitung bringt das Warmwasser zum Abnehmer. Ein Zähler erfasst die tatsächlich gelieferte Wärme.")),
        )
        cards = "".join(
            f'<li><div class="tc-step-title"><span aria-hidden="true">{step}</span><strong>{escape(title)}</strong></div>'
            f'<p>{escape(body)}</p></li>' for step, (title, body) in enumerate(steps, start=1)
        )
        fallback_title = tr("Cooling continues when heat delivery stops", "Die Kühlung läuft auch ohne Wärmelieferung weiter")
        fallback = tr(
            "Before exporting heat, the campus checks customer demand and available electrical capacity. "
            "Independent dry coolers remove the remaining heat. "
            "The customer keeps a separate backup heat source for times when the campus supplies too little.",
            "Vor der Wärmelieferung prüft der Campus den Bedarf des Abnehmers und die verfügbare elektrische Leistung. "
            "Unabhängige Trockenkühler führen die restliche Wärme ab. "
            "Der Abnehmer behält eine eigene Ersatzwärmequelle für Zeiten, in denen der Campus zu wenig liefert.",
        )
        st.html(f"""<figure class="tc-project-flow">
            <ol role="list">{cards}</ol>
            <figcaption><strong>{escape(fallback_title)}</strong><p>{escape(fallback)}</p></figcaption>
        </figure>""")

        st.subheader(tr("Why start with one heat pump?", "Warum mit einer Wärmepumpe starten?"))
        official = baseline()
        zero, one, two = official.investments[:3]
        delivered = fmt(one["delivered_heat_GWhth"])
        first_npv = fmt(one["heat_15y_NPV_MEUR"] - zero["heat_15y_NPV_MEUR"], signed=True)
        extra = fmt(two["delivered_heat_GWhth"] - one["delivered_heat_GWhth"])
        second_npv = fmt(two["heat_15y_NPV_MEUR"] - one["heat_15y_NPV_MEUR"], signed=True)
        with st.container(key="module_decision"):
            caption = tr("What each module adds in the audited baseline",
                         "Beitrag jedes Moduls in der geprüften Referenz")
            headers = (tr("Installation step", "Ausbauschritt"), tr("Additional heat per year", "Zusätzliche Wärme pro Jahr"),
                       tr("Change in 15-year net present value", "Änderung des Kapitalwerts über 15 Jahre"))
            rows = ((tr("First module", "Erstes Modul"), delivered, first_npv),
                    (tr("Second module", "Zweites Modul"), extra, second_npv))
            head = "".join(f'<th scope="col">{escape(title)}</th>' for title in headers)
            money = tr("€m", "Mio. €")
            body = "".join(f'<tr><th scope="row">{escape(label)}</th><td>{heat} GWh</td>'
                           f'<td>{value} {money}</td></tr>' for label, heat, value in rows)
            st.html(f'<table class="tc-decision"><caption>{escape(caption)}</caption>'
                    f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')
            st.markdown(tr("Start with one 5 MW thermal module. In the model, the second delivers less additional heat "
                           "and lowers the investment value. Reassess expansion once customer demand, grid capacity and costs are confirmed.",
                           "Zunächst ist ein Modul mit 5 MW Wärmeleistung vorgesehen. Im Modell liefert das zweite Modul weniger zusätzliche Wärme "
                           "und senkt den Kapitalwert. Der Ausbau wird erneut geprüft, sobald Abnahmebedarf, Netzkapazität und Kosten feststehen."))
        with st.expander(tr("Renewable power, hardware and site choice", "Erneuerbarer Strom, Hardware und Standortwahl")):
            st.markdown(tr(
                "- **Renewable power.** Use on-site solar and check how much of the remaining electricity demand can be matched with contracted renewable generation each hour.\n"
                "- **Hardware.** Repair and redeploy suitable equipment before sending end-of-life hardware for certified recovery.\n"
                "- **Site choice.** Screen industrial locations for a viable grid connection, space for the campus and a practical pipe route to a reliable heat customer.",
                "- **Erneuerbarer Strom.** Photovoltaik vor Ort nutzen und stündlich prüfen, wie viel des verbleibenden Strombedarfs sich durch vertraglich gesicherte erneuerbare Erzeugung decken lässt.\n"
                "- **Hardware.** Geeignete Geräte reparieren und weiternutzen. Ausgediente Hardware geht in die zertifizierte Verwertung.\n"
                "- **Standortwahl.** Industriestandorte auf Netzanschluss, Flächen für den Campus und eine umsetzbare Leitungstrasse zu einem verlässlichen Wärmeabnehmer prüfen.",
            ))


def kpis(run):
    r = run.d
    b = comparator(run.traces["B"], "Gas boiler", run.settings.gas_residual_t_mwh)
    d = comparator(run.traces["D"], "Gas boiler", run.settings.gas_residual_t_mwh)
    delta = d["combined_ktCO2e"] - b["combined_ktCO2e"]
    values = (
        (tr("Delivered heat"), fmt(r["delivered_heat_GWhth"]), tr("GWhth/yr", "GWhth/Jahr"),
         tr("At buyer meter", "Am Abnahmezähler"), "heat"),
        (tr("Grid imports"), fmt(r["grid_GWh"]), tr("GWh/yr", "GWh/Jahr"),
         tr("Physical campus imports", "Physischer Netzbezug"), "power"),
        (tr("Heat investment value", "Kapitalwert der Wärmeanlage"), fmt(r["heat_15y_NPV_MEUR"], 2, True), tr("€m", "Mio. €"),
         tr("Net present value over 15 years at 6%", "Kapitalwert über 15 Jahre bei 6 %"), "investment"),
        (tr("Annual IT electricity"), fmt(r["IT_GWh"], 1), tr("GWh/yr", "GWh/Jahr"),
         tr("IT workload", "IT-Last"), "power"),
        (tr("Change in joint emissions", "Änderung der gemeinsamen Emissionen"), fmt(delta, 2, True), tr("kt CO₂e/yr", "kt CO₂e/Jahr"),
         tr("Versus no heat recovery, with gas backup", "Gegenüber Betrieb ohne Wärmenutzung, mit Gasreserve"), "emissions"),
        (tr("Hourly renewable matching", "Stündliche Deckung mit Erneuerbaren"), fmt(r["hourly_renewable_matching_pct"]), "%",
         tr("Share of campus electricity matched by renewables", "Anteil des Campusstroms mit zeitgleicher erneuerbarer Erzeugung"), "renewable"),
    )
    cards = []
    for label, value, unit, detail, kind in values:
        cards.append(f'<div class="tc-kpi {kind}"><dt>{escape(label)}</dt>'
                     f'<dd><strong>{escape(value)}</strong> <span>{engineering_markup(unit)}</span>'
                     f'<small>{escape(detail)}</small></dd></div>')
    st.html(f'<dl class="tc-kpi-grid">{"".join(cards)}</dl>')


def architecture(run):
    st.subheader(tr("From grid connection to buyer meter", "Vom Netzanschluss zum Abnahmezähler"))
    flows = (
        ("electric", tr("Electricity [MW]", "Strom [MW]"),
         (tr("Grid + PV", "Netz + PV"), tr("IT / cooling + heat plant", "IT / Kühlung + Wärmeanlage"))),
        ("thermal", tr("Heat [MWth]", "Wärme [MWth]"),
         (tr("IT loop", "IT-Kreislauf"), tr("Heat pump", "Wärmepumpe"), tr("Buyer meter", "Abnahmezähler"))),
        ("thermal", tr("Fallback [MWth]", "Rückfall [MWth]"),
         (tr("IT loop", "IT-Kreislauf"), tr("Independent rejection", "Unabhängige Wärmeabfuhr"))),
        ("thermal", tr("Backup [MWth]", "Ersatz [MWth]"),
         (tr("Buyer backup", "Ersatzwärme"), tr("Unserved buyer demand", "Ungedeckter Wärmebedarf"))),
    )
    lanes = []
    for kind, label, blocks in flows:
        flow = "<small aria-hidden='true'>→</small>".join(f"<span>{escape(block)}</span>" for block in blocks)
        lanes.append(f'<div class="tc-lane tc-{kind}"><div class="tc-lane-title">{escape(label)}</div>'
                     f'<div class="tc-flow">{flow}</div></div>')
    schematic = campus_schematic()
    st.html(f'<figure class="tc-architecture">{schematic}<div class="tc-system">{"".join(lanes)}</div>'
            f'<figcaption>{escape(tr("Conceptual flow. Building and site details are illustrative.", "Konzeptioneller Ablauf. Anlage und Standort sind schematisch dargestellt."))}</figcaption></figure>')
    blocks = ("Grid & PV", "IT and cooling", "Independent rejection", "Heat pump", "Buyer meter", "Backup")
    labels = ("Netz und PV", "IT und Kühlung", "Unabhängige Wärmeabfuhr", "Wärmepumpe", "Abnahmezähler", "Ersatzwärme")
    selected = st.segmented_control(tr("Select a system block", "Systemblock auswählen"), blocks, default=blocks[0],
                                    format_func=option_labels(blocks, lambda x: tr(x, labels[blocks.index(x)])), key="network_block")
    r, t = run.d, run.traces["D"]
    infos = {
        "Grid & PV": ("Grid imports", f"{fmt(r['grid_GWh'])} GWh", "Power & renewables"),
        "IT and cooling": ("Annual IT electricity", f"{fmt(r['IT_GWh'])} GWh", "Power & renewables"),
        "Independent rejection": (tr("IT heat rejected", "Abgeführte IT-Wärme"), f"{fmt(t.rejected_IT_MWth.sum() / 1000)} GWhth", "Heat dispatch"),
        "Heat pump": (tr("Condenser output", "Kondensatorleistung"), f"{fmt(t.condenser_MWth.sum() / 1000)} GWhth", "Heat dispatch"),
        "Buyer meter": ("Delivered heat", f"{fmt(r['delivered_heat_GWhth'])} GWhth", "Heat dispatch"),
        "Backup": ("Buyer backup", f"{fmt(r['backup_heat_GWhth'])} GWhth", "Heat dispatch"),
    }
    label, val, destination = infos[selected or blocks[0]]
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    left.markdown(f"**{tr(label)}**　{val} · {tr('Case D')} · {tr('annual', 'pro Jahr')}")
    right.button(tr("Open engineering view", "Technische Ansicht öffnen"), on_click=navigate, args=(destination,), width="stretch")


def campus_schematic():
    nodes = (
        (18, 52, tr("Grid + PV", "Netz + PV"), "electric"),
        (212, 52, tr("IT and cooling", "IT und Kühlung"), "electric"),
        (406, 52, tr("Heat pump", "Wärmepumpe"), "thermal"),
        (600, 52, tr("Buyer meter", "Abnahmezähler"), "thermal"),
        (212, 151, tr("Heat rejection", "Wärmeabfuhr"), "fallback"),
        (600, 151, tr("Buyer backup", "Ersatzwärme"), "fallback"),
    )
    boxes = "".join(
        f'<g class="{kind}"><rect x="{x}" y="{y}" width="149" height="44" rx="9"/>'
        f'<text x="{x + 74.5}" y="{y + 28}" text-anchor="middle">{escape(label)}</text></g>'
        for x, y, label, kind in nodes
    )
    paths = (
        ("M167 74H210", "electric"), ("M93 51V23H480V50", "electric"),
        ("M361 74H404", "thermal"), ("M555 74H598", "thermal"),
        ("M286 96V149", "fallback"), ("M674 151V98", "fallback"),
    )
    arrows = "".join(
        f'<path d="{path}" class="{kind}" marker-end="url(#tc-arrow-{kind})"/>'
        for path, kind in paths
    )
    markers = "".join(
        f'<marker id="tc-arrow-{kind}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto">'
        f'<path d="M0 0L7 3.5L0 7Z" fill="{color}"/></marker>'
        for kind, color in (("electric", BLUE), ("thermal", HEAT), ("fallback", BACKUP))
    )
    label = tr("Conceptual campus energy flows", "Konzeptionelle Energieflüsse des Campus")
    description = tr(
        "Grid and solar power feed IT, cooling and the heat pump. IT heat goes to the heat pump or independent rejection. The heat pump and buyer backup supply the buyer.",
        "Netz und PV versorgen IT, Kühlung und Wärmepumpe. IT-Wärme geht zur Wärmepumpe oder Wärmeabfuhr. Wärmepumpe und Ersatzwärme versorgen den Abnehmer.",
    )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 767 220" role="img">
      <title>{escape(label)}</title>
      <desc>{escape(description)}</desc>
      <style>
        text {{ font: 650 15px Arial, sans-serif; fill: {INK}; }}
        .electric rect {{ fill: #e9eff5; stroke: #bdcddd; }}
        .thermal rect {{ fill: #f6eae2; stroke: #e2cdbf; }}
        .fallback rect {{ fill: #eeeee8; stroke: #d7dbd3; }}
        path.electric {{ stroke: {BLUE}; }}
        path.thermal {{ stroke: {HEAT}; }}
        path.fallback {{ stroke: {BACKUP}; stroke-dasharray: 4 3; }}
        .tc-electric-label {{ fill: {BLUE}; }}
        .tc-thermal-label {{ fill: {HEAT}; }}
      </style>
      <defs>{markers}</defs>
      <g class="tc-arrows" fill="none" stroke-width="2.5">{arrows}</g>
      {boxes}
      <text x="18" y="126" class="tc-electric-label">{escape(tr("Electricity [MW]", "Strom [MW]"))}</text>
      <text x="18" y="150" class="tc-thermal-label">{escape(tr("Heat [MWth]", "Wärme [MWth]"))}</text>
    </svg>'''
    image = b64encode(svg.encode()).decode("ascii")
    return f'<img class="tc-schematic" src="data:image/svg+xml;base64,{image}" alt="{escape(description)}">'


def page(run):
    hero(show_lab=True)
    project_story()
    st.subheader(tr("Test a change in operating conditions", "Geänderte Betriebsbedingungen testen"))
    with st.container(key="overview_actions"):
        right, third = st.columns(2)
        right.button(tr("Winter price stress", "Winter-Strompreis"), on_click=activate_preset,
                     args=("High winter price", "Heat dispatch"), width="stretch",
                     help=tr("Show how higher winter electricity prices affect when the heat pump runs.",
                             "Zeigt, wie sich höhere Winterstrompreise auf den Betrieb der Wärmepumpe auswirken."))
        third.button(tr("Buyer outage", "Abnahmeausfall"), on_click=activate_preset,
                     args=("Heat buyer outage 336 h", "Heat dispatch"), width="stretch",
                     help=tr("Model two weeks in winter when the customer cannot take campus heat.",
                             "Simuliert zwei Winterwochen, in denen der Abnehmer keine Wärme vom Campus beziehen kann."))
    st.subheader(tr("Annual performance", "Jahresergebnisse"))
    kpis(run)
    st.caption(tr("Modelled annual results for the proposed design (Case D). The emissions comparison includes the customer's backup heat.",
                  "Modellierte Jahresergebnisse für das vorgeschlagene Konzept (Fall D). Der Emissionsvergleich berücksichtigt die Ersatzwärme des Abnehmers."))
    a, b = st.tabs((tr("Buyer heat by month", "Wärmeabnahme nach Monat"), tr("System architecture", "Systemarchitektur")))
    with a:
        buyer_monthly(run)
        diff = run.d["heat_15y_NPV_MEUR"] - run.cases[4]["heat_15y_NPV_MEUR"]
        note(tr("Dispatch and investment", "Betrieb und Investition"),
             tr(f"The same hourly acceptance and limits inform both decisions. Coordination adds {fmt(diff, 3, True)} €m versus "
                "fixed dispatch at matched installed hardware in this run.",
                f"Dieselben stündlichen Abnahme- und Betriebsgrenzen bestimmen beide Entscheidungen. Der Kapitalwertunterschied "
                f"bei gleicher installierter Anlage beträgt {fmt(diff, 3, True)} Mio. €."))
    with b:
        architecture(run)


def shift_step(delta):
    st.session_state["jury_step"] += delta


def jury():
    run = baseline()
    sections = (
        ("Campus", "Campus"), ("Buyer heat", "Wärmeabnahme"), ("Investment", "Investition"),
        ("Winter stress", "Winter-Stresstest"), ("Sustainability", "Nachhaltigkeit"),
        ("Validation gates", "Validierungsstufen"),
    )
    st.session_state.setdefault("jury_step", 0)
    ix = st.session_state["jury_step"]
    workspace_bar(jury_winter() if ix == 3 else run)
    name = tr(*sections[ix])
    with st.container(key="jury_controls"):
        back, center, next_ = st.columns([1, 2, 1], vertical_alignment="center")
        back.button(tr("Previous", "Zurück"), key="jury_prev", disabled=ix == 0,
                    on_click=shift_step, args=(-1,), width="stretch")
        center.progress((ix + 1) / len(sections),
                        text=f"{tr('Jury mode')} · {ix + 1} / {len(sections)}")
        next_.button(tr("Next", "Weiter"), key="jury_next", type="primary", disabled=ix == len(sections) - 1,
                     on_click=shift_step, args=(1,), width="stretch")
    if ix == 0:
        hero()
        kpis(run)
    else:
        st.title(name)
    if ix == 1:
        buyer_monthly(run)
        architecture(run)
    elif ix == 2:
        gates(run)
        note(tr("Indicative full-build peak", "Indikative Spitze im Vollausbau"),
             f"{fmt(nameplate(run.settings, run.d['modules']))} MW / {fmt(run.settings.grid_mw, 0)} MW")
    elif ix == 3:
        installed_comparison(jury_winter())
    elif ix == 4:
        from .review import impact_results
        impact_results(run)
    elif ix == 5:
        from .review import jury_gates
        jury_gates()
    if st.button(tr("Restart pitch at baseline", "Präsentation bei der Referenz neu starten")):
        st.session_state["jury_step"] = 0
        st.rerun()


@st.cache_resource(show_spinner=False)
def jury_winter():
    return simulate(Settings.model_validate({**DEFAULT.model_dump(), "expensive_hours": 320}))
