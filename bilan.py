# Bilan mensuel des visites : PDF et vidéo, en français et en anglais.
# python bilan.py            -> mois précédent
# python bilan.py 2026-12    -> mois demandé (provisoire s'il n'est pas terminé)
import base64, calendar, collections, datetime as dt, json, os, re, subprocess, sys

from playwright.sync_api import sync_playwright

import update_statistiques as U

e, UTC = U.e, dt.timezone.utc
AVATAR = "data:image/jpeg;base64," + base64.b64encode(open("avatar.jpg", "rb").read()).decode() if os.path.exists("avatar.jpg") else ""
POLICE = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Source+Serif+4:opsz,wght@8..60,600;8..60,700&display=swap" rel="stylesheet">'

FR = dict(
    code="fr", titre="Bilan mensuel", sous="Plateformes et tableaux de bord", prov="Provisoire", du="Du {a} au {b}", visites="visites", visite="visite",
    k_plat="sur les plateformes et tableaux de bord", k_docs="documents ouverts", k_pays="pays", k_tel="des visites sur téléphone", moy="visites par jour en moyenne",
    bref="L'essentiel", jours="Visites par jour", heures="Visites selon l'heure (GMT, heure de Dakar et de Conakry)", ou="D'où viennent les visiteurs", regions="Principales régions (visites venues d'Afrique)",
    qui="Comment ils nous consultent", appareils="Appareils", langues="Langues du navigateur", sources="Par où ils arrivent", plat="Plateformes les plus consultées", mat="Matières les plus demandées",
    doc="Documents les plus ouverts", lire="Comment lire ces chiffres", total="visites au total", merci="Merci à tous les visiteurs", tout="Toutes les statistiques, en direct", page="ibrahimadiouf.com/statistiques",
    top="Les plus consultées", quand="Jour après jour", quandh="Heure par heure", part="{n} % des visites", autres="Autres", inconnue="Région inconnue",
    notes=["Une visite correspond à une page ou à un document ouvert. Une même personne peut compter plusieurs fois : ce n'est pas un nombre de personnes.",
           "Les visiteurs restent anonymes. Le pays et la région sont estimés d'après la connexion internet ; la région peut désigner la capitale alors que le visiteur est ailleurs.",
           "La langue est celle du navigateur, pas forcément celle du visiteur. Les pourcentages sont arrondis.",
           "Le compteur a démarré le 28 décembre 2026. Mesure : GoatCounter. Document produit automatiquement le {j}."],
    p1="{n} visites, dont {q} % sur les plateformes et tableaux de bord.", p2="Premier pays : {a} ({b} % des visites), puis {c} ({d} %).", p3="Plateforme la plus consultée : {a}, avec {n} visites.",
    p4="{n} documents ouverts ; matière la plus demandée : {m}.", p5="Journée la plus active : le {j}, avec {n} visites.", evo="{s} % par rapport à {m} ({n} visites).", affil="Université de Labé (Guinée) - LPAO-SF, ESP, UCAD (Sénégal)")
ANG = dict(
    code="en", titre="Monthly report", sous="Platforms and dashboards", prov="Provisional", du="{a} to {b}", visites="visits", visite="visit",
    k_plat="to the platforms and dashboards", k_docs="documents opened", k_pays="countries", k_tel="of visits on a phone", moy="visits per day on average",
    bref="Key points", jours="Visits per day", heures="Visits by hour (GMT, Dakar and Conakry time)", ou="Where visitors come from", regions="Main regions (visits from Africa)",
    qui="How they reach us", appareils="Devices", langues="Browser languages", sources="Sources", plat="Most visited platforms", mat="Most requested subjects",
    doc="Most opened documents (original French titles)", lire="How to read these figures", total="visits in total", merci="Thank you to all visitors", tout="All statistics, live", page="ibrahimadiouf.com/statistics",
    top="Most visited", quand="Day by day", quandh="Hour by hour", part="{n}% of visits", autres="Others", inconnue="Unknown region",
    notes=["A visit is one page or document opened. The same person can count several times: this is not a number of people.",
           "Visitors remain anonymous. Country and region are estimated from the internet connection; the region may show the capital when the visitor is elsewhere.",
           "The language is that of the browser, not necessarily that of the visitor. Percentages are rounded.",
           "The counter started on 28 December 2026. Measurement: GoatCounter. Document generated automatically on {j}."],
    p1="{n} visits, {q}% of them to the platforms and dashboards.", p2="Leading country: {a} ({b}% of visits), then {c} ({d}%).", p3="Most visited platform: {a}, with {n} visits.",
    p4="{n} documents opened; most requested subject: {m}.", p5="Busiest day: {j}, with {n} visits.", evo="{s}% compared with {m} ({n} visits).", affil="University of Labé (Guinea) - LPAO-SF, ESP, UCAD (Senegal)")


def lire_mois(a, m):
    now = dt.datetime.now(UTC)
    debut = dt.datetime(a, m, 1, tzinfo=UTC)
    fin = dt.datetime(a + m // 12, m % 12 + 1, 1, tzinfo=UTC)
    prov = now < fin
    _, hits, jours, heures, det = U.lire(debut.strftime("%Y-%m-%dT%H:%M:%SZ"), None if prov else fin)
    jours = collections.Counter({d: n for d, n in jours.items() if (d.year, d.month) == (a, m)})
    page = open(U.PAGE, encoding="utf-8").read()
    cat, sans = U.catalogue(page)
    U.construire(now if prov else fin - dt.timedelta(seconds=1), hits, jours, heures, det, cat, sans)
    D = dict(U.DONNEES, a=a, m=m, prov=prov, cat=cat, fin=(now if prov else fin - dt.timedelta(seconds=1)).date(), avant=None)
    if (a, m) >= (2027, 2) and not prov:  # comparaison seulement entre deux mois entièrement mesurés
        p = debut - dt.timedelta(days=1)
        t = U.gc("stats/total", start=p.strftime("%Y-%m-01T00:00:00Z"), end=debut.strftime("%Y-%m-%dT%H:%M:%SZ")).get("total")
        D["avant"] = (p.year, p.month, t) if t else None
    return D


class Vue:
    """Mots, nombres et noms dans la langue voulue."""
    def __init__(s, T, D):
        s.T, s.D, s.en = T, D, T["code"] == "en"
        s.p_en = {v: U.PAYS_EN.get(k, v) for k, v in U.PAYS.items()}
        s.l_en = {v: k for k, v in U.LANG.items()}

    def nb(s, n): return f"{n:,}" if s.en else f"{n:,}".replace(",", "\u202f")
    def pc(s, v, t=None):
        x = 100 * v / (t or s.D["tot"] or 1)
        x = f"{x:.0f}" if x >= 10 else f"{x:.1f}".rstrip("0").rstrip(".")
        return x if s.en else x.replace(".", ",")
    def mot(s, t): return t if not s.en else U.EN.get(t) or s.p_en.get(t) or s.l_en.get(t) or t
    def mois(s, a, m): return f"{U.MOIS_EN[m - 1]} {a}" if s.en else f"{U.MOIS[m - 1].capitalize()} {a}"
    def jour(s, d, an=False): return (f"{d.day} {U.MOIS_EN[d.month - 1]}" if s.en else f"{'1er' if d.day == 1 else d.day} {U.MOIS[d.month - 1]}") + (f" {d.year}" if an else "")
    def nom(s, k, t): return U.CAT_EN.get(k, t) if s.en else t
    def top(s, n): return [(s.nom(k, U.propre(t)), v) for v, t, k, _ in s.D["top"][:n]]
    def rangs(s, c, n, autres=True):
        L = [(s.mot(k), v) for k, v in c.most_common() if v]
        return L[:n] + ([(s.T["autres"], sum(v for _, v in L[n:]))] if autres and len(L) > n else [])
    def drap(s, c): return "".join(chr(127397 + ord(x)) for x in c)
    def pays(s, n):
        L = [(c, s.mot(U.PAYS[c]) if c in U.PAYS else s.mot("Inconnu"), v) for c, v in s.D["iso"].most_common() if v]
        r = [((s.drap(c) + " " if c in U.PAYS else "") + t, v) for c, t, v in L]
        return r[:n] + ([(s.T["autres"], sum(v for _, v in r[n:]))] if len(r) > n else [])
    def npays(s): return len([c for c, v in s.D["iso"].items() if v and c in U.PAYS])
    def docs(s, n): return [(t, v) for v, t, a, g in s.D["lignes"] if g != "page" and re.search(r"\d{4}", t)][:n]
    def jours(s):
        d, f = min(s.D["jours"]), s.D["fin"]
        return [(d + dt.timedelta(days=i), s.D["jours"][d + dt.timedelta(days=i)]) for i in range((f - d).days + 1)]
    def periode(s):
        j = s.jours()
        if len(j) == 1:
            return s.jour(j[0][0], True)
        return s.T["du"].format(a=s.jour(j[0][0]), b=s.jour(j[-1][0], True))
    def points(s):
        D, T, P = s.D, s.T, []
        P.append(T["p1"].format(n=s.nb(D["tot"]), q=s.pc(D["pt"])))
        if D["avant"]:
            a, m, t = D["avant"]
            x = round(100 * (D["tot"] - t) / t)
            P.append(T["evo"].format(s=f"{x:+d}", m=s.mois(a, m) if s.en else s.mois(a, m).lower(), n=s.nb(t)))
        L = [(s.mot(k), v) for k, v in D["pays"].most_common() if k != "Inconnu"][:2]
        if len(L) == 2: P.append(T["p2"].format(a=L[0][0], b=s.pc(L[0][1]), c=L[1][0], d=s.pc(L[1][1])))
        if D["top"]: P.append(T["p3"].format(a=s.top(1)[0][0], n=s.nb(D["top"][0][0])))
        m = [k for k, _ in D["mat"].most_common() if k != "Cours et fascicules"][:1]
        if m: P.append(T["p4"].format(n=s.nb(D["docs"]), m=s.mot(m[0]).lower() if not s.en else s.mot(m[0])))
        j = s.jours()
        if len(j) > 1:
            d, n = max(j, key=lambda x: x[1])
            P.append(T["p5"].format(j=s.jour(d), n=s.nb(n)))
        return P

    def carte(s, clair=False):
        iso, C = s.D["iso"], U.CARTE
        mx = max([iso[c] for c in C] or [1]) or 1
        off = ("#e4ebf0", "#fff") if clair else ("rgba(255,255,255,.09)", "rgba(255,255,255,.2)")
        return "".join(f'<path d="{d}" fill="{"#0f8f84" if clair and iso[c] else "#2fd3c0" if iso[c] else off[0]}" fill-opacity="{0.3 + 0.7 * (iso[c] / mx) ** 0.5 if iso[c] else 1:.2f}" stroke="{off[1]}" stroke-width="1"/>' for c, (d, _, _) in C.items())


# ---------- PDF ----------
def barres(v, L, coul="#0f8f84", tot=None, ech=None):
    m = max([n for _, n in ech or L] or [1]) or 1
    return "".join(f'<div class="b"><span>{e(t)}</span><em><b>{v.nb(n)}</b> {v.pc(n, tot)}{"%" if v.en else " %"}</em><u><s style="width:{100 * n / m:.1f}%;background:{coul}"></s></u></div>' for t, n in L)


def colonnes(v, vals, libs, h):
    m = max(vals or [1]) or 1
    return f'<div class="h" style="height:{h}mm">' + "".join(f'<div{" class=mx" if n == m else ""}><b>{v.nb(n) if len(vals) <= 31 else ""}</b><s style="height:{74 * n / m:.1f}%"></s><i>{l}</i></div>' for n, l in zip(vals, libs)) + "</div>"


def html_pdf(v):
    D, T = v.D, v.T
    j = v.jours()
    tel = v.pc(D["app"].get("Téléphone", 0))
    P = "%" if v.en else " %"
    kp = [(v.nb(D["pt"]), T["visites"] + " " + T["k_plat"]), (v.nb(D["docs"]), T["k_docs"]), (str(v.npays()), T["k_pays"]), (tel + P, T["k_tel"])]
    regs, inc = [], 0
    for c, L in D["regions"].items():
        if c in U.CARTE:
            for x in L:
                t = (x.get("name") or "").strip()
                t = D["region"](t)
                if t and "unknown" not in t.lower():
                    regs.append((f"{v.drap(c)} {t}", x["count"]))
                else:
                    inc += x["count"]
    regs = sorted(regs, key=lambda r: -r[1])[:7] + ([(T["inconnue"], inc)] if inc else [])
    pied = lambda n: f'<footer><span>Dr Ibrahima Diouf - {T["titre"]}, {v.mois(D["a"], D["m"])}</span><span>{n} / 3</span></footer>'
    return f'''<!DOCTYPE html><html lang="{T["code"]}"><head><meta charset="utf-8"><title>{T["titre"]} - {v.mois(D["a"], D["m"])} - Dr Ibrahima Diouf</title>{POLICE}<style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:400 10.3pt/1.45 Inter,sans-serif;color:#13263a;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
section{{width:210mm;height:297mm;padding:14mm 15mm 17mm;position:relative;overflow:hidden;page-break-after:always;display:flex;flex-direction:column;gap:7mm}}section:last-child{{page-break-after:auto}}
h2{{font:700 15pt/1.2 "Source Serif 4",serif;margin-bottom:3mm}}h3{{font:700 11.5pt/1.25 "Source Serif 4",serif;margin-bottom:2.5mm}}
.hero{{margin:-14mm -15mm 0;padding:15mm 15mm 12mm;color:#fff;position:relative;overflow:hidden;background:radial-gradient(55% 90% at 10% 15%,#12968a,transparent 72%),radial-gradient(45% 80% at 98% 0,#2f63ad,transparent 72%),#071a2c}}.hero svg{{position:absolute;right:4mm;top:-6mm;height:112%;opacity:.5}}
.pu{{display:inline-block;font-weight:600;font-size:9.5pt;border:.3mm solid rgba(255,255,255,.35);background:rgba(255,255,255,.1);border-radius:99px;padding:1mm 4mm}}.hero h1{{font:700 31pt/1.06 "Source Serif 4",serif;margin:5mm 0 1.5mm}}.hero p{{font-size:11pt;color:rgba(255,255,255,.88)}}
.au{{display:flex;align-items:center;gap:3.5mm;margin-top:6mm}}.au img{{width:13mm;height:13mm;border-radius:50%;object-fit:cover;border:.5mm solid #fff}}.au b{{display:block;font-size:11pt}}.au span{{font-size:9pt;color:rgba(255,255,255,.82)}}
.tot{{display:grid;grid-template-columns:auto 1fr;gap:9mm;align-items:center}}.tot>div:first-child b{{display:block;font:700 47pt/1 "Source Serif 4",serif;color:#0f8f84;letter-spacing:-1.5pt}}.k{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm}}.k div{{background:#f1f6f7;border-radius:3mm;padding:3.2mm 3.5mm}}.k b{{display:block;font-size:15pt;line-height:1.2}}.k span{{font-size:8.6pt;line-height:1.3;color:#4c6073;display:block}}
ul{{list-style:none;display:grid;gap:1.8mm}}li{{padding-left:5.5mm;position:relative}}li::before{{content:"";position:absolute;left:0;top:1.75mm;width:2.4mm;height:2.4mm;border-radius:1mm;background:#d99a2b}}
.b{{display:grid;grid-template-columns:1fr auto;gap:.6mm 3mm;margin-bottom:2.1mm;font-size:9.6pt;line-height:1.3}}.b em{{font-style:normal;color:#5b6f82;white-space:nowrap}}.b em b{{color:#13263a}}.b u{{grid-column:1/-1;height:1.9mm;border-radius:2mm;background:#e8eef2;display:block;text-decoration:none}}.b s{{display:block;height:100%;border-radius:2mm;min-width:.8mm}}
.h{{display:flex;align-items:flex-end;gap:1mm}}.h div{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;text-align:center;font-size:7pt;min-width:0;line-height:1.45}}.h s{{background:#0f8f84;border-radius:1mm 1mm 0 0;min-height:.3mm}}.h .mx s{{background:#d99a2b}}.h b{{font-weight:600;white-space:nowrap}}.h i{{font-style:normal;color:#5b6f82;border-top:.2mm solid #ccd7df}}.h.mxw div{{max-width:16mm}}
.g2{{display:grid;grid-template-columns:1fr 1fr;gap:10mm}}.g3{{display:grid;grid-template-columns:repeat(3,1fr);gap:8mm}}.map{{background:#f1f6f7;border-radius:4mm;padding:3mm}}.map svg{{width:100%;height:92mm;display:block}}
.n{{background:#f1f6f7;border-radius:4mm;padding:5mm 6mm}}.n li{{font-size:9.3pt;line-height:1.42}}.n li::before{{background:#0f8f84}}.ct{{display:flex;justify-content:space-between;gap:8mm;align-items:center;color:#fff;background:#071a2c;border-radius:4mm;padding:5mm 7mm}}.ct b{{font:700 13pt "Source Serif 4",serif}}
footer{{position:absolute;left:15mm;right:15mm;bottom:7mm;display:flex;justify-content:space-between;font-size:8.3pt;color:#5b6f82;border-top:.2mm solid #d6e0e6;padding-top:2mm}}</style></head><body>
<section><div class="hero"><svg viewBox="122 0 528 620">{v.carte()}</svg><span class="pu">{v.periode()}{" - " + T["prov"] if D["prov"] else ""}</span><h1>{T["titre"]}<br>{v.mois(D["a"], D["m"])}</h1><p>{T["sous"]}</p><div class="au"><img src="{AVATAR}"><div><b>Dr Ibrahima Diouf</b><span>{T["affil"]}</span></div></div></div>
<div class="tot"><div><b>{v.nb(D["tot"])}</b>{T["total"]}</div><div class="k">{"".join(f"<div><b>{a}</b><span>{e(b)}</span></div>" for a, b in kp)}</div></div>
<div><h2>{T["bref"]}</h2><ul>{"".join(f"<li>{e(p)}</li>" for p in v.points())}</ul></div>
{f'<div><h3>{T["jours"]}</h3>{colonnes(v, [n for _, n in j], [d.day for d, _ in j], 40).replace("class=" + chr(34) + "h" + chr(34), "class=" + chr(34) + "h mxw" + chr(34), 1)}</div>' if len(j) > 1 else ""}
<div><h3>{T["heures"]}</h3>{colonnes(v, [D["heures"][h] for h in range(24)], range(24), 40)}</div>{pied(1)}</section>
<section><h2 style="margin:0">{T["ou"]}</h2><div class="g2"><div class="map"><svg viewBox="122 0 528 620">{v.carte(True)}</svg></div><div>{barres(v, v.pays(10))}</div></div>
{f'<div><h3>{T["regions"]}</h3><div class="g2"><div>{barres(v, regs[:4], "#3a7bd5", ech=regs)}</div><div>{barres(v, regs[4:], "#3a7bd5", ech=regs) if regs[4:] else ""}</div></div></div>' if regs else ""}
<div><h2>{T["qui"]}</h2><div class="g3"><div><h3>{T["appareils"]}</h3>{barres(v, v.rangs(D["app"], 4), "#0f8f84")}</div><div><h3>{T["langues"]}</h3>{barres(v, v.rangs(D["lang"], 4), "#d99a2b")}</div><div><h3>{T["sources"]}</h3>{barres(v, v.rangs(D["src"], 5), "#8a6fd1")}</div></div></div>{pied(2)}</section>
<section><div class="g2"><div><h2>{T["plat"]}</h2>{barres(v, v.top(7))}</div><div><h2>{T["mat"]}</h2>{barres(v, v.rangs(D["mat"], 7), "#d99a2b", D["docs"])}</div></div>
<div><h2>{T["doc"]}</h2><div class="g2"><div>{barres(v, v.docs(8)[:4], "#3a7bd5", D["docs"], v.docs(8))}</div><div>{barres(v, v.docs(8)[4:], "#3a7bd5", D["docs"], v.docs(8))}</div></div></div>
<div class="n"><h3>{T["lire"]}</h3><ul>{"".join(f"<li>{e(n.format(j=v.jour(dt.datetime.now(UTC).date(), True)))}</li>" for n in T["notes"])}</ul></div>
<div class="ct"><div><b>{T["tout"]}</b><br>{T["page"]}</div><div style="text-align:right">ibrahima23.diouf@ucad.edu.sn</div></div>{pied(3)}</section></body></html>'''


# ---------- voix ----------
# Phrases enregistrées une fois pour toutes dans voix/ (une par situation). Le programme choisit celles qui
# correspondent aux chiffres du mois : aucune voix n'est fabriquée ici, et une phrase absente est simplement ignorée.
BANQUE = {l: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {} for l, f in (("fr", "voix/phrases.json"), ("en", "voix/phrases_en.json"))}


def commentaire(v):
    """Pour chaque scène de la vidéo, la liste des phrases vraies ce mois-ci."""
    VOIX = BANQUE[v.T["code"]]
    D, tot = v.D, v.D["tot"]
    pris = lambda *k: next(([x] for x in k if x in VOIX), [])      # première phrase disponible
    S = collections.defaultdict(list)
    S["titre"] = pris(f"mois_{D['m']:02d}") + ["outil"] + (["prov"] if D["prov"] else [])
    if D["avant"]:
        x = 100 * (tot - D["avant"][2]) / D["avant"][2]
        S["total"] += ["hausse" if x >= 5 else "baisse" if x <= -5 else "stable"]
    elif (D["a"], D["m"]) <= (2027, 1) and not D["prov"]:
        S["total"] += ["ref"]
    if D["pt"] / tot >= .6: S["total"].append("plat")
    if D["app"].get("Téléphone", 0) / tot > .5: S["total"].append("tel")
    elif D["app"].get("Ordinateur", 0) / tot > .5: S["total"].append("ordi")
    S["total"].append("pers")
    top = D["top"]
    if top:
        S["top"] = ["bac" if re.match(r"BAC\b", U.propre(top[0][1])) else "tete"]
        S["top"].append("top3" if sum(x[0] for x in top[:3]) / tot > .5 else "disperse")
    P = [(c, n) for c, n in D["iso"].most_common() if n and c in U.PAYS]
    if P:
        seul = len(P) < 2 or P[0][1] > P[1][1]
        S["pays"] = pris(f"pays_{P[0][0]}", "pays") if seul else ["pays"]
        if len(P) > 1 and (P[0][1] + P[1][1]) / tot > .5: S["pays"].append("duo")
        if sum(n for c, n in P if c in U.CARTE) / tot > .5: S["pays"].append("afrique")
        S["pays"].append("estime")
    j = v.jours()
    if len(j) > 2:
        mx = max(n for _, n in j)
        if sum(n == mx for _, n in j) == 1:
            S["quand"].append("jour_" + "lun mar mer jeu ven sam dim".split()[max(j, key=lambda x: x[1])[0].weekday()])
    H = {k: sum(D["heures"][h] for h in q) for k, q in (("h_nuit", range(0, 6)), ("h_matin", range(6, 12)), ("h_apresmidi", range(12, 18)), ("h_soir", range(18, 24)))}
    if sorted(H.values())[-1] > sorted(H.values())[-2]:
        S["quand"].append(max(H, key=H.get))
    M = [(k, n) for k, n in D["mat"].most_common() if k not in ("Cours et fascicules", "Autres documents")]
    if M:
        S["mat"] = pris("mat_" + M[0][0], "mat") if len(M) < 2 or M[0][1] > M[1][1] else ["mat"]
    S["fin"] = ["fin"]
    return {k: [f"voix/{VOIX[x][0]}" for x in L if x in VOIX and os.path.exists(f"voix/{VOIX[x][0]}")] for k, L in S.items()}


def duree(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True, check=True).stdout)


def placer(sc, com):
    """Allonge chaque scène selon la voix. Rend les scènes et la liste (instant, fichier)."""
    t, out, pistes = 0, [], []
    for nom, d, h in sc:
        u = .75
        for f in com.get(nom, []):
            pistes.append((t + u, f))
            u += duree(f) + .4
        d = max(d, round(u + .5, 2)) if com.get(nom) else d
        out.append((d, h)); t += d
    return out, pistes


def sonoriser(video, pistes, dur):
    if not pistes:
        return
    tmp = video[:-4] + ".son.mp4"
    ent = sum((["-i", f] for _, f in pistes), [])
    filt = ";".join(f"[{i}:a]aresample=48000,adelay={round(1000 * t)}:all=1[a{i}]" for i, (t, _) in enumerate(pistes, 1))
    filt += ";" + "".join(f"[a{i}]" for i in range(1, len(pistes) + 1)) + f"amix=inputs={len(pistes)}:normalize=0:duration=longest,alimiter=limit=0.84:level=0,apad=whole_dur={dur}[a]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, *ent, "-filter_complex", filt, "-map", "0:v", "-map", "[a]", "-t", str(dur), "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, video)


# ---------- vidéo ----------
def html_video(v):
    D, T = v.D, v.T
    P = "%" if v.en else " %"
    j = v.jours()
    jr = len(j) > 2
    vals = [n for _, n in j] if jr else [D["heures"][h] for h in range(24)]
    labs = [d.day for d, _ in j] if jr else list(range(24))
    m = max(vals) or 1
    def bv(L, coul, tot=None):
        x = max([n for _, n in L] or [1]) or 1
        return "".join(f'<div class="b" data-a="{.35 + .16 * i:.2f}"><span>{e(t)}</span><em>{v.nb(n)}</em><u><s data-w="{100 * n / x:.1f}" data-a="{.45 + .16 * i:.2f}" style="background:{coul}"></s></u></div>' for i, (t, n) in enumerate(L))
    pas = 1 if len(labs) <= 24 else 2
    pc = [("1", "#2fd3c0"), ("2", "#ffd479"), ("3", "#86b6ff")]
    halos = "".join(f'<g data-a="{.8 + .12 * i:.2f}"><circle class="ha" cx="{U.CARTE[c][1]}" cy="{U.CARTE[c][2]}" r="15" fill="#ffd479" opacity=".25"/><circle cx="{U.CARTE[c][1]}" cy="{U.CARTE[c][2]}" r="4.5" fill="#ffd479"/></g>' for i, c in enumerate([c for c, _ in D["iso"].most_common() if c in U.CARTE][:6]))
    sc = [
        ("titre", 3.8, f'<div class="mid"><div class="pu" data-a="0">{v.periode()}{" - " + T["prov"] if D["prov"] else ""}</div><h1 data-a=".2">{T["titre"]}</h1><h1 class="mo" data-a=".45">{v.mois(D["a"], D["m"])}</h1><p class="gp" data-a=".75">{T["sous"]}</p><div class="au" data-a="1.05"><img src="{AVATAR}"><b>Dr Ibrahima Diouf</b></div></div>'),
        ("total", 5.6, f'<div class="duo"><div><div class="gros" data-n="{D["tot"]}">0</div><p class="gp" data-a=".3">{T["total"]}</p></div><div class="k">' + "".join(f'<div data-a="{.7 + .2 * i:.1f}"><b>{a}</b><span>{e(b)}</span></div>' for i, (a, b) in enumerate([(v.nb(D["pt"]), T["visites"] + " " + T["k_plat"]), (v.nb(D["docs"]), T["k_docs"]), (v.npays(), T["k_pays"]), (v.pc(D["app"].get("Téléphone", 0)) + P, T["k_tel"])])) + "</div></div>"),
        ("top", 5.6, f'<h2 data-a="0">{T["top"]}</h2><div class="duo dt"><div>' + "".join(f'<div class="po" data-a="{.3 + .3 * i:.1f}" style="--c:{pc[i][1]}"><i>{pc[i][0]}</i><div><b>{e(t)}</b><span>{T["part"].format(n=v.pc(n))}</span></div><em>{v.nb(n)}</em></div>' for i, (t, n) in enumerate(v.top(3))) + f'</div><div>{bv(v.top(8)[3:], "#2fd3c0").replace("data-a=" + chr(34) + ".", "data-a=" + chr(34) + "1.")}</div></div>'),
        ("pays", 6.4, f'<div class="duo dc"><div><h2 data-a="0">{T["ou"]}</h2>{bv(v.pays(6), "#2fd3c0")}</div><svg class="ca" viewBox="122 20 528 580" data-a=".15">{v.carte()}{halos}</svg></div>'),
        ("quand", 5.4, f'<h2 data-a="0">{T["quand"] if jr else T["quandh"]}</h2><p class="gp" data-a=".15">{T["jours"] if jr else T["heures"]}</p><div class="h">' + "".join(f'<div{" class=mx" if n == m else ""}><b data-a="{.6 + .03 * i:.2f}">{v.nb(n) if n == m or len(vals) <= 12 else ""}</b><s data-h="{84 * n / m:.1f}" data-a="{.3 + .03 * i:.2f}"></s><i>{l if i % pas == 0 else "&nbsp;"}</i></div>' for i, (n, l) in enumerate(zip(vals, labs))) + "</div>"),
        ("mat", 5.6, f'<h2 data-a="0">{T["mat"]}</h2><div class="gd">{bv(v.rangs(D["mat"], 8, False), "#ffd479")}</div>') if D["mat"] else None,
        ("fin", 4.6, f'<div class="mid"><h1 data-a="0" style="font-size:88px">{T["merci"]}</h1><p class="gp" data-a=".4">{T["tout"]}</p><div class="li" data-a=".7">{T["page"]}</div><div class="au" data-a="1"><img src="{AVATAR}"><b>Dr Ibrahima Diouf</b></div></div>'),
    ]
    sc, pistes = placer([x for x in sc if x], commentaire(v))
    dur = sum(d for d, _ in sc)
    return dur, pistes, f'''<!DOCTYPE html><html><head><meta charset="utf-8">{POLICE}<style>*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1920px;height:1080px;overflow:hidden;background:#071a2c;color:#fff;font:500 34px/1.35 Inter,sans-serif;position:relative}}
#f{{position:absolute;inset:-20%;background:radial-gradient(40% 40% at 25% 22%,rgba(18,150,138,.8),transparent 70%),radial-gradient(34% 36% at 82% 20%,rgba(58,123,213,.55),transparent 70%),radial-gradient(38% 34% at 72% 88%,rgba(217,154,43,.4),transparent 70%)}}
.sc{{position:absolute;inset:0;padding:80px 110px 100px;visibility:hidden}}.mid{{height:100%;display:flex;flex-direction:column;justify-content:center}}h1{{font:700 112px/1.05 "Source Serif 4",serif;letter-spacing:-2.5px}}.mo{{color:#8ff0e2}}h2{{font:700 70px/1.1 "Source Serif 4",serif;letter-spacing:-1.5px;margin-bottom:44px}}.gp{{font-size:40px;color:rgba(255,255,255,.84);margin-top:26px}}
.pu{{align-self:flex-start;border:2px solid rgba(255,255,255,.35);background:rgba(255,255,255,.1);border-radius:99px;padding:14px 34px;font-size:33px;font-weight:600;margin-bottom:46px}}.au{{display:flex;align-items:center;gap:28px;margin-top:80px;font-size:42px}}.au img{{width:116px;height:116px;border-radius:50%;object-fit:cover;border:5px solid #fff}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:80px;align-items:center;height:100%}}.dt{{height:auto;grid-template-columns:1.15fr 1fr}}.dc{{grid-template-columns:1fr 1.05fr}}.dc h2{{margin-bottom:52px}}.gros{{font:700 330px/1 "Source Serif 4",serif;letter-spacing:-9px;color:#fff}}.k{{display:grid;grid-template-columns:1fr 1fr;gap:26px}}.k div{{background:rgba(255,255,255,.09);border:2px solid rgba(255,255,255,.17);border-radius:32px;padding:32px 36px;min-height:210px}}.k b{{display:block;font-size:72px;line-height:1.15}}.k span{{font-size:31px;line-height:1.3;color:rgba(255,255,255,.82);display:block}}
.po{{display:flex;align-items:center;gap:36px;background:rgba(255,255,255,.09);border-left:12px solid var(--c);border-radius:30px;padding:30px 38px;margin-bottom:24px}}.po i{{font:700 92px/1 "Source Serif 4",serif;color:var(--c);width:58px}}.po div{{flex:1}}.po b{{display:block;font-size:44px;line-height:1.2}}.po span{{font-size:31px;color:rgba(255,255,255,.78)}}.po em{{font:700 68px/1 Inter;}}
.b{{display:grid;grid-template-columns:1fr auto;gap:9px 24px;margin-bottom:24px;font-size:35px;line-height:1.25}}.b em{{font-style:normal;font-weight:700}}.b u{{grid-column:1/-1;height:16px;background:rgba(255,255,255,.12);border-radius:9px;display:block}}.b s{{display:block;height:100%;border-radius:9px}}.gd{{display:grid;grid-template-columns:1fr 1fr;gap:26px 90px;margin-top:30px}}.gd .b{{font-size:42px;margin-bottom:30px;align-content:start}}.gd .b u{{height:22px}}
.ca{{display:block;height:890px;max-width:100%;margin:0 auto}}.h{{display:flex;align-items:flex-end;gap:12px;height:660px;margin-top:36px}}.h div{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;text-align:center;min-width:0}}.h s{{background:linear-gradient(#2fd3c0,#137f77);border-radius:9px 9px 0 0;display:block}}.h .mx s{{background:linear-gradient(#ffd479,#b57f22)}}.h b{{font-size:38px;white-space:nowrap;display:flex;justify-content:center;color:#ffd479}}.h i{{font-style:normal;font-size:23px;margin-top:10px;color:rgba(255,255,255,.75)}}
.li{{font-size:43px;font-weight:700;background:#fff;color:#0a2036;border-radius:24px;padding:26px 36px;margin-top:48px;align-self:flex-start}}#p{{position:absolute;left:110px;right:110px;bottom:46px;height:6px;border-radius:6px;background:rgba(255,255,255,.16)}}#p i{{display:block;height:100%;border-radius:6px;background:#8ff0e2}}</style></head><body><div id="f"></div>
{"".join(f'<div class="sc" data-d="{d}">{h}</div>' for d, h in sc)}<div id="p"><i></i></div><script>
var S=[].slice.call(document.querySelectorAll('.sc')),t0=0;S.forEach(function(s){{s.t=t0;t0+=+s.dataset.d;s.A=[].slice.call(s.querySelectorAll('[data-a]'));s.N=s.querySelector('[data-n]')}});
function E(x){{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)}}
function rendu(t){{document.getElementById('f').style.transform='translate('+(Math.sin(t/7)*4)+'%,'+(Math.cos(t/6)*3)+'%)';document.querySelector('#p i').style.width=100*t/t0+'%';
S.forEach(function(s,k){{var u=t-s.t,d=+s.dataset.d,v=u>=0&&u<d;s.style.visibility=v?'visible':'hidden';if(!v)return;s.style.opacity=k===S.length-1?1:Math.min(1,(d-u)/.35);
s.A.forEach(function(e){{var q=E((u-e.dataset.a)/.7);if(e.dataset.w)e.style.width=e.dataset.w*E((u-e.dataset.a)/1.1)+'%';else if(e.dataset.h)e.style.height=e.dataset.h*E((u-e.dataset.a)/.9)+'%';else{{e.style.opacity=q;if(e.tagName!=='g')e.style.transform='translateY('+(36*(1-q))+'px)'}}}});
s.querySelectorAll('.ha').forEach(function(c){{var w=(u*.7)%1;c.setAttribute('r',10+26*w);c.setAttribute('opacity',.45*(1-w))}});
if(s.N)s.N.textContent=Math.round(s.N.dataset.n*E(u/1.7)).toLocaleString('{"en-US" if v.en else "fr-FR"}')}})}}</script></body></html>'''


def filmer(pg, html, dur, sortie, ips=30):
    pg.set_content(html, wait_until="load")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(500)
    tmp = sortie[:-4] + ".tmp.mp4"
    f = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(ips), "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(round(dur * ips)):
        pg.evaluate(f"rendu({i / ips})")
        f.stdin.write(pg.screenshot(type="jpeg", quality=92))
    f.stdin.close()
    if f.wait():
        sys.exit("ffmpeg a échoué")
    os.replace(tmp, sortie)


def principal():
    hier = dt.datetime.now(UTC).replace(day=1) - dt.timedelta(days=1)
    q = (sys.argv[1] if len(sys.argv) > 1 else "").strip() or f"{hier.year}-{hier.month:02d}"
    if not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", q):
        sys.exit("Mois attendu sous la forme 2026-12")
    a, m = map(int, q.split("-"))
    D = lire_mois(a, m)
    assert sum(D["iso"].values()) and D["tot"], "aucune visite ce mois-là"
    with sync_playwright() as p:
        b = p.chromium.launch()
        for T, nom in ((FR, "bilan"), (ANG, "report")):
            v = Vue(T, D)
            pg = b.new_page()
            pg.set_content(html_pdf(v), wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(500)
            pg.pdf(path=f"{nom}-{q}.pdf", format="A4", print_background=True, prefer_css_page_size=True)
            deb = pg.evaluate("[...document.querySelectorAll('section')].map(s=>s.scrollHeight-s.clientHeight)")
            print(nom, q, "débordement des pages :", deb)
            pg.close()
            if os.environ.get("SANS_VIDEO"):
                continue
            pg = b.new_page(viewport={"width": 1920, "height": 1080})
            dur, pistes, h = html_video(v)
            filmer(pg, h, dur, f"{nom}-{q}.mp4")
            sonoriser(f"{nom}-{q}.mp4", pistes, dur)
            pg.close()
            print(nom, q, "vidéo :", round(dur, 1), "s,", len(pistes), "phrases")
        b.close()


if __name__ == "__main__":
    principal()
