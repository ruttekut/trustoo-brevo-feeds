#!/usr/bin/env python3
"""
Reactivatiemail (d90) voor Trustlocal.be: feeds/be-nl/reactivation-be/<slug>.json.

Belgische variant van feeds/nl/reactivation/ (47 velden, zelfde schema), voor de BE-inactieve flow
(Brevo #224, stappen 3, 10, 21 en 22). Brevo-datafeed: "Reactivation feed BE", alias reactivation_feed_be.

- Diensten = de 50 BE-diensten van feeds/be-nl/cross-sell-be/ (begrafenisondernemer bewust niet).
- Herobeeld en de drie dienstkaarten komen uit de BE cross-sellfeed van dezelfde dienst (kaart 1-3),
  met eigen UTM's (utm_campaign=be_reactivatie_<slug>_mail1).
- u-vorm, "professionals" (niet vakmensen), "reviews" (niet beoordelingen), "opdracht" (niet klus).

Gebruik: python scripts/build-reactivation-be.py && npm run validate
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'feeds', 'be-nl', 'cross-sell-be')
OUT = os.path.join(ROOT, 'feeds', 'be-nl', 'reactivation-be')
BE = 'https://trustlocal.be'

# Onderwerpregel per dienst (u-vorm, rond 35 tekens). Gebaseerd op de NL-reactivatiemail waar die dienst bestaat.
SUBJECTS = {
    'aannemer': 'Hoe staat het met uw verbouwing?',
    'advocaat': 'Hoe kunnen we u verder helpen?',
    'airco-installateur': 'Hoe staat het met uw airco?',
    'architect': 'Hoe staat het met uw bouwplan?',
    'badkamer-renovatie': 'Hoe staat het met uw nieuwe badkamer?',
    'belastingadviseur': 'Hoe staat het met uw belastingen?',
    'bemiddelaar': 'Hoe kunnen we u verder helpen?',
    'beveiliging': 'Is uw woning al goed beveiligd?',
    'boekhouder': 'Hoe staat het met uw administratie?',
    'chauffagist': 'Hoe staat het met uw verwarming?',
    'coaching': 'Hoe kunnen we u verder helpen?',
    'dakdekker': 'Hoe staat het met uw dak?',
    'dj': 'Wat moet u nog regelen voor uw feest?',
    'elektricien': 'Wat is de volgende opdracht in huis?',
    'epc-keuring': 'Hoe staat het met uw EPC?',
    'financieel-adviseur': 'Hoe staat het met uw financiën?',
    'fotograaf': 'Wat staat er nog op uw lijst?',
    'gevelrenovatie': 'Hoe staat het met uw gevel?',
    'glashandel': 'Hoe staat het met uw nieuwe glas?',
    'glazenwasser': 'Zijn uw ramen al weer schoon?',
    'hypotheekadvies': 'Hoe staat het met uw hypotheek?',
    'isolatie': 'Hoe maakt u uw huis nog comfortabeler?',
    'keukenbouwer': 'Hoe staat het met uw nieuwe keuken?',
    'klusjesman': 'Wat staat er nu op uw lijst?',
    'laadpalen': 'Hoe staat het met uw laadpaal?',
    'loodgieter': 'Wat staat er nog op uw lijst?',
    'personal-trainer': 'Hoe gaat het met uw doelen?',
    'psycholoog': 'Hoe kunnen we u verder helpen?',
    'ramen-en-deuren': 'Hoe staat het met uw ramen en deuren?',
    'reisbureau': 'Hoe staat het met uw reisplannen?',
    'relatietherapeut': 'Hoe kunnen we u verder helpen?',
    'rijschool': 'Hoe staat het met uw rijlessen?',
    'schilder': 'Wat is de volgende stap voor uw huis?',
    'schoonmaakbedrijf': 'Wat wilt u nog geregeld hebben?',
    'schrijnwerker': 'Hoe staat het met uw schrijnwerk?',
    'stukadoor': 'Wat is de volgende stap voor uw muren?',
    'thuisbatterij': 'Hoe staat het met uw thuisbatterij?',
    'traiteur': 'Wat moet u nog regelen voor uw feest?',
    'trouwfotograaf': 'Wat staat er nog op uw huwelijkslijst?',
    'tuinaanleg-en-tuinonderhoud': 'Hoe staat het met uw tuin?',
    'vastgoedmakelaar': 'Hoe staat het met uw woning?',
    'verhuisfirma': 'Hoe staat het met uw verhuizing?',
    'videograaf': 'Wat maakt uw feest compleet?',
    'vloerder': 'Hoe staat het met uw nieuwe vloer?',
    'vloerverwarming': 'Hoe staat het met uw vloerverwarming?',
    'vochtbestrijding': 'Is uw huis al droog?',
    'warmtepomp-installateur': 'Hoe staat het met uw warmtepomp?',
    'webdesign': 'Hoe staat het met uw website?',
    'zonnepanelen': 'Hoe staat het met uw zonnepanelen?',
    'zonwering': 'Hoe staat het met uw zonwering?',
}

# Naam op de aanvraagkaart (enkelvoud) en meervoud ("Voeg extra ... toe").
REQUEST = {
    'aannemer': ('Aannemer', 'aannemers'), 'advocaat': ('Advocaat', 'advocaten'),
    'airco-installateur': ('Airco-installateur', 'airco-installateurs'), 'architect': ('Architect', 'architecten'),
    'badkamer-renovatie': ('Badkamerinstallateur', 'badkamerinstallateurs'),
    'belastingadviseur': ('Belastingadviseur', 'belastingadviseurs'), 'bemiddelaar': ('Bemiddelaar', 'bemiddelaars'),
    'beveiliging': ('Beveiligingsbedrijf', 'beveiligingsbedrijven'), 'boekhouder': ('Boekhouder', 'boekhouders'),
    'chauffagist': ('Chauffagist', 'chauffagisten'), 'coaching': ('Coach', 'coaches'),
    'dakdekker': ('Dakwerker', 'dakwerkers'), 'dj': ('Dj', "dj's"), 'elektricien': ('Elektricien', 'elektriciens'),
    'epc-keuring': ('EPC-keurder', 'EPC-keurders'), 'financieel-adviseur': ('Financieel adviseur', 'financieel adviseurs'),
    'fotograaf': ('Fotograaf', 'fotografen'), 'gevelrenovatie': ('Gevelspecialist', 'gevelspecialisten'),
    'glashandel': ('Glashandel', 'glashandels'), 'glazenwasser': ('Glazenwasser', 'glazenwassers'),
    'hypotheekadvies': ('Hypotheekadviseur', 'hypotheekadviseurs'), 'isolatie': ('Isolatiebedrijf', 'isolatiebedrijven'),
    'keukenbouwer': ('Keukenbouwer', 'keukenbouwers'), 'klusjesman': ('Klusjesman', 'klusjesmannen'),
    'laadpalen': ('Laadpaalinstallateur', 'laadpaalinstallateurs'), 'loodgieter': ('Loodgieter', 'loodgieters'),
    'personal-trainer': ('Personal trainer', 'personal trainers'), 'psycholoog': ('Psycholoog', 'psychologen'),
    'ramen-en-deuren': ('Ramen- en deurenspecialist', 'ramen- en deurenspecialisten'),
    'reisbureau': ('Reisbureau', 'reisbureaus'), 'relatietherapeut': ('Relatietherapeut', 'relatietherapeuten'),
    'rijschool': ('Rijschool', 'rijscholen'), 'schilder': ('Schilder', 'schilders'),
    'schoonmaakbedrijf': ('Schoonmaakbedrijf', 'schoonmaakbedrijven'), 'schrijnwerker': ('Schrijnwerker', 'schrijnwerkers'),
    'stukadoor': ('Stukadoor', 'stukadoors'), 'thuisbatterij': ('Thuisbatterij-installateur', 'thuisbatterij-installateurs'),
    'traiteur': ('Traiteur', 'traiteurs'), 'trouwfotograaf': ('Huwelijksfotograaf', 'huwelijksfotografen'),
    'tuinaanleg-en-tuinonderhoud': ('Tuinonderhoudbedrijf', 'tuinonderhoudbedrijven'),
    'vastgoedmakelaar': ('Vastgoedmakelaar', 'vastgoedmakelaars'), 'verhuisfirma': ('Verhuisfirma', "verhuisfirma's"),
    'videograaf': ('Videograaf', 'videografen'), 'vloerder': ('Vloerder', 'vloerders'),
    'vloerverwarming': ('Vloerverwarmingsinstallateur', 'vloerverwarmingsinstallateurs'),
    'vochtbestrijding': ('Vochtbestrijder', 'vochtbestrijders'),
    'warmtepomp-installateur': ('Warmtepompinstallateur', 'warmtepompinstallateurs'),
    'webdesign': ('Webdesigner', 'webdesigners'),
    'zonnepanelen': ('Zonnepaneleninstallateur', 'zonnepaneleninstallateurs'),
    'zonwering': ('Zonweringsspecialist', 'zonweringsspecialisten'),
}
# Herokop: (pre, accent). Standaard "Uw aanvraag voor een" + <naam>.
HERO = {
    'beveiliging': ('Uw aanvraag voor een', 'alarmsysteem'),
    'laadpalen': ('Uw aanvraag voor een', 'laadpaal'),
    'thuisbatterij': ('Uw aanvraag voor een', 'thuisbatterij'),
    'zonnepanelen': ('Uw aanvraag voor', 'zonnepanelen'),
    'zonwering': ('Uw aanvraag voor', 'zonwering'),
    'vloerverwarming': ('Uw aanvraag voor', 'vloerverwarming'),
    'badkamer-renovatie': ('Uw aanvraag voor een', 'nieuwe badkamer'),
    'epc-keuring': ('Uw aanvraag voor een', 'EPC-keuring'),
}
# Diensten waarvan de kaartkeuze uit de cross-sellfeed niet past: andere bron-dienst voor de kaarten.
CARD_SOURCE = {'reisbureau': ['fotograaf', 'personal-trainer', 'schoonmaakbedrijf']}


def clean(t):
    t = t.replace('vakmensen', 'professionals').replace('vakman', 'professional').replace('Vakman', 'Professional')
    t = t.replace('beoordelingen', 'reviews').replace('beoordeling', 'review')
    t = re.sub(r'€\s+(\d)', r'€\1', t).replace(',-', '')
    # BE: "werken" / "klusjes" in plaats van "klus"
    t = t.replace('na de klus ', 'na de werken ').replace('grotere klussen', 'grotere werken').replace('kleine klussen', 'kleine klusjes')
    return t


def low(name):
    return name if len(name) > 1 and name[1].isupper() else name[0].lower() + name[1:]


def utm(slug, content):
    return f'utm_source=brevo&utm_campaign=be_reactivatie_{slug}_mail1&utm_medium=email&utm_content={content}'


def cards_for(slug, src):
    """Drie kaarten: kaart 1-3 uit de BE cross-sellfeed (of een gekozen andere bron)."""
    if slug in CARD_SOURCE:
        out = []
        for t in CARD_SOURCE[slug]:
            # beeld en tekst van de doeldienst: zoek een cross-sellfeed die deze dienst als kaart heeft
            for f in sorted(os.listdir(SRC)):
                j = json.load(open(os.path.join(SRC, f), encoding='utf-8'))
                hit = next((i for i in range(1, 5) if f'/belgie/{t}/' in j.get(f'card{i}_url', '')), None)
                if hit:
                    out.append({k: j[f'card{hit}_{k}'] for k in ('url', 'image_url', 'image_alt', 'name', 'text')})
                    break
        return out
    return [{k: src[f'card{i}_{k}'] for k in ('url', 'image_url', 'image_alt', 'name', 'text')} for i in (1, 2, 3)]


def build(slug):
    src = json.load(open(os.path.join(SRC, slug + '.json'), encoding='utf-8'))
    name, plural = REQUEST[slug]
    phrase = src['hero_eyebrow'].replace('Na uw aanvraag voor ', '')  # bv. "een aannemer"
    pre, acc = HERO.get(slug, ('Uw aanvraag voor een', low(name)))
    cards = cards_for(slug, src)
    names = [low(c['name']) for c in cards]
    doing = 'geregeld' if slug in ('beveiliging', 'laadpalen', 'thuisbatterij', 'zonnepanelen', 'zonwering',
                                   'vloerverwarming', 'badkamer-renovatie', 'epc-keuring', 'isolatie') else 'gevonden'
    short = {'beveiliging': 'Alarmsysteem', 'laadpalen': 'Laadpaal', 'thuisbatterij': 'Thuisbatterij',
             'zonnepanelen': 'Zonnepanelen', 'zonwering': 'Zonwering', 'vloerverwarming': 'Vloerverwarming',
             'badkamer-renovatie': 'Badkamer', 'epc-keuring': 'EPC', 'isolatie': 'Isolatie'}.get(slug, name)
    d = {
        'title': f'Uw aanvraag voor {phrase} staat nog open',
        'subject_line': SUBJECTS[slug],
        'preheader': f'{short} al {doing}? Vind ook {names[0]}, {names[1]} en {names[2]} bij u in de buurt.',
        'hero_link_url': f'{BE}/belgie/{slug}/?{utm(slug, "heroimage")}',
        'hero_image_url': src['hero_image_url'],
        'hero_image_alt': clean(src['hero_image_alt'] or f'{name} aan het werk'),
        'hero_title_pre': pre,
        'hero_title_accent': acc,
        'hero_title_post': 'staat nog open',
        'hero_subtitle': f'Een paar maanden geleden zocht u via Trustlocal {phrase}. Nog niemand gevonden? '
                         f'Voeg extra {plural} toe en ontvang nieuwe offertes om te vergelijken.',
        'hero_cta_label': 'Ontvang nieuwe offertes',
        'campaign_key': f'be_reactivatie_{slug}_mail1',
        'request_label': 'Uw openstaande aanvraag',
        'request_service': name,
        'request_meta': 'Een paar maanden geleden aangevraagd via Trustlocal',
        'request_status': 'Nog open',
        'cta_label': 'Aanvraag sluiten',
        'cta_note': '',
        'services_heading_pre': 'Nog meer',
        'services_heading_accent': 'professionals',
        'services_heading_post': 'nodig?',
        'services_intro': f'Via Trustlocal vindt u ook andere professionals die handig kunnen zijn naast {phrase}. '
                          'Vergelijk reviews van anderen en vraag gratis offertes aan.',
    }
    for i, c in enumerate(cards, 1):
        target = c['url'].split('/belgie/')[1].split('/')[0]
        d[f'service{i}_name'] = c['name']
        d[f'service{i}_text'] = clean(c['text'])
        d[f'service{i}_url'] = f'{BE}/belgie/{target}/?{utm(slug, target + "card")}'
        d[f'service{i}_link_label'] = f'Bekijk {low(c["name"])}'
        d[f'service{i}_image_url'] = c['image_url']
        d[f'service{i}_image_alt'] = clean(c['image_alt'])
    d.update({
        'closing_heading_pre': 'Al geregeld of liever',
        'closing_heading_accent': 'opnieuw beginnen?',
        'closing_heading_post': '',
        'closing_intro': 'Heeft u gevonden wat u zocht? Rond uw aanvraag af, zodat bedrijven niet meer hoeven te reageren. '
                         'Liever opnieuw beginnen? Start een nieuwe aanvraag.',
        'done_link_label': 'Aanvraag afronden',
        'new_request_url': f'{BE}/belgie/{slug}/?{utm(slug, "nieuweaanvraagcta")}',
        'new_request_label': 'Nieuwe aanvraag doen',
    })
    d['hero_image_alt'] = d['hero_image_alt'][0].upper() + d['hero_image_alt'][1:]
    return d


def main():
    order = json.load(open(os.path.join(ROOT, 'feeds', 'nl', 'reactivation', 'aannemer.json'), encoding='utf-8')).keys()
    os.makedirs(OUT, exist_ok=True)
    slugs = sorted(f[:-5] for f in os.listdir(SRC) if f.endswith('.json'))
    for s in slugs:
        d = build(s)
        d = {k: d[k] for k in order}
        with open(os.path.join(OUT, s + '.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.write('\n')
    print(f'{len(slugs)} feeds geschreven naar {OUT}')


if __name__ == '__main__':
    main()
