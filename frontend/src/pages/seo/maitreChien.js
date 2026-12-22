// Pages « maître-chien » : page nationale, pages par type de mission, pages par ville (lot 2 du référencement,
// 21/12/2026). Théo, appel du 21/12/2026 vers 01:20 (GO relayé par le pilote) : « laisser les pages qu'on a et
// d'en recréer des nouvelles pour la partie maître chien. Ça nous fera encore plus de pages… il faut du volume…
// il faut qu'on soit partout. Faut qu'on ressorte dans toutes les premières pages dans la France entière. Si tu
// veux, on peut négliger un peu le Nord ».
//
// Règles de contenu (garde : backend/tests/test_site_maitre_chien_21_12.py) :
// - les pages existantes ne changent pas de titre ; ces pages-ci s'ajoutent et se relient à elles ;
// - chaque page a son propre texte (contexte de la ville, sites, missions, questions), jamais une page où seul
//   le nom de la ville change ; on reprend des sujets de pages concurrentes, jamais leur texte ;
// - rien d'inventé sur MTJ : aucun avis, aucun client nommé, aucun chiffre ni délai chiffré, aucune agence hors
//   du siège de Toulon ; seuls les faits déjà validés par Théo ou déjà en ligne : siège à Toulon (83000),
//   autorisation du CNAPS, TFP Agent de Sécurité Cynophile, CYNODEX, grand déplacement, références (Grand Prix
//   de Monaco, gala de l'amfAR pendant le Festival de Cannes, 24 Heures du Mans), « intervention rapide »,
//   permanence joignable 24 h/24 au numéro du site ; les missions sont des missions types, jamais des clients.
import national from '../../data/maitre-chien/national.json';
import missions from '../../data/maitre-chien/missions.json';
import sud from '../../data/maitre-chien/villes-sud.json';
import centre from '../../data/maitre-chien/villes-centre.json';
import ouest from '../../data/maitre-chien/villes-ouest.json';
import est from '../../data/maitre-chien/villes-est.json';
import nord from '../../data/maitre-chien/villes-nord.json';
import { companyInfo, cnapsCompanies } from '../../data/mock';
import confirmees from '../../data/interventions-confirmees.json';
import { phrasesConfirmees } from './pageLocale';

export const REGIONS = [
  { cle: 'sud', titre: 'Provence, Côte d\'Azur et Occitanie', pages: sud.pages },
  { cle: 'centre', titre: 'Rhône, Alpes, Auvergne et Centre', pages: centre.pages },
  { cle: 'ouest', titre: 'Façade atlantique et Ouest', pages: ouest.pages },
  { cle: 'est', titre: 'Grand Est, Bourgogne et Franche-Comté', pages: est.pages },
  { cle: 'nord', titre: 'Paris, Normandie et Nord', pages: nord.pages },
];

const VILLES = REGIONS.flatMap((r) => r.pages);
export const PAGES_MAITRE_CHIEN = [...national.pages, ...missions.pages, ...VILLES];

const PAR_SLUG = Object.fromEntries(PAGES_MAITRE_CHIEN.map((p) => [p.slug, p]));
const NATIONALE = national.pages[0];

export const pageMaitreChien = (slug) => PAR_SLUG[slug];

const lien = (p) => ({ href: p.slug, label: p.fil });

const PAGES_EXISTANTES = {
  cynophile: { href: '/securite-cynophile-maitre-chien', label: 'Sécurité cynophile et maître-chien' },
  cynodex: { href: '/detection-explosifs-cynodex', label: 'Détection d\'explosifs CYNODEX' },
  grandDeplacement: { href: '/grand-deplacement-securite-france', label: 'Grand déplacement partout en France' },
};

// Le binôme : uniquement ce que le site en ligne dit déjà (page cynophile, page CYNODEX) et l'autorisation lue
// sur la décision du CNAPS du 23/05/2024.
const sectionBinome = (p) => ({
  h2: `Le binôme maître-chien de MTJ Sécurité Privée ${p.dans}`,
  intro: `Le maître-chien que nous envoyons ${p.dans} répond à des exigences précises :`,
  subsections: [
    {
      h3: 'Un agent qualifié et autorisé',
      content: `Nos maîtres-chiens sont titulaires du TFP Agent de Sécurité Cynophile et de la carte professionnelle délivrée par le CNAPS. MTJ Sécurité Privée, dont le siège est à Toulon, est titulaire d'une autorisation d'exercer délivrée par le CNAPS, numéro ${cnapsCompanies.privee.authorization}.`,
    },
    {
      h3: 'Des chiens de travail suivis',
      content: 'Bergers allemands, bergers belges malinois et autres races de travail : nos chiens sont sélectionnés pour leur équilibre et leur obéissance, entraînés régulièrement et suivis par un vétérinaire.',
    },
    {
      h3: 'Une permanence qui répond',
      content: `Intervention rapide ; permanence joignable 24 h/24 au ${companyInfo.phone}.`,
    },
  ],
});

const PREPARATION = [
  'Un premier échange sur le site, ses accès, ses horaires et ses points faibles',
  'Une proposition écrite et un devis gratuit',
  'Des consignes écrites remises au maître-chien avant sa première ronde',
  'Des rondes complètes du site, chien en laisse',
  'Une main courante qui garde la trace de chaque passage et de chaque événement',
];

const sectionPreparation = (p) => ({
  h2: 'Comment se prépare une mission de maître-chien',
  intro: `Avant la première ronde ${p.dans}, tout est écrit et partagé avec vous :`,
  subsections: [{ h3: 'Les étapes', list: PREPARATION }],
});

const faqCommune = (p) => [
  {
    question: `Vos maîtres-chiens sont-ils qualifiés pour intervenir ${p.dans} ?`,
    answer: `Oui. Nos maîtres-chiens sont titulaires du TFP Agent de Sécurité Cynophile et de la carte professionnelle délivrée par le CNAPS. MTJ Sécurité Privée est elle-même titulaire d'une autorisation d'exercer délivrée par le CNAPS, numéro ${cnapsCompanies.privee.authorization}, pour l'activité de ${cnapsCompanies.privee.activity}.`,
  },
  {
    question: 'Comment obtenir un devis pour une mission de sécurité ?',
    answer: `Pour obtenir un devis gratuit et personnalisé, vous pouvez nous contacter par téléphone au ${companyInfo.phone} (permanence joignable 24 h/24), par email à ${companyInfo.email}, ou via notre formulaire de devis en ligne. Nous vous répondons sous 24h et établissons une proposition adaptée à vos besoins.`,
  },
];

const blocs = (liste) => (liste || []).map((i) => ({ h3: i.h3, content: i.texte, list: i.liste }));

const sansDoublon = (liens) => liens.filter(Boolean).filter((l, i, tous) => tous.findIndex((m) => m.href === l.href) === i);

// Pages Nîmes (pilote, 22/12/2026) : villes et types de sites donnés par Théo, même source que la page
// « Sécurité privée à Nîmes » ; rien ne s'affiche tant que sa réponse datée n'y est pas. Une ville déjà nommée
// par la page (la ville elle-même, communes tirées du logiciel) n'est pas répétée.
const CONFIRMES_PAR_SLUG = { '/maitre-chien-nimes': confirmees.nimes };

function faitsConfirmes(p) {
  const c = CONFIRMES_PAR_SLUG[p.slug];
  if (!c) return '';
  const dejaNommees = [p.nom, ...(p.communes || [])];
  return phrasesConfirmees({ ...c, villes: (c.villes || []).filter((v) => !dejaNommees.includes(v)) });
}

function sectionsVille(p) {
  return [
    { h2: p.sites.h2, intro: p.sites.intro, subsections: blocs(p.sites.items) },
    { h2: p.missions.h2, intro: p.missions.texte, subsections: [{ h3: 'Missions types', list: p.missions.liste }] },
    sectionBinome(p),
    sectionPreparation(p),
  ];
}

function sectionsMission(p) {
  return [
    ...p.parties.map((s) => ({ h2: s.h2, intro: s.intro, subsections: blocs(s.items) })),
    sectionBinome(p),
    sectionPreparation(p),
  ];
}

function sectionsNationale(p) {
  return [
    ...p.parties.map((s) => ({ h2: s.h2, intro: s.intro, subsections: blocs(s.items) })),
    sectionBinome(p),
    {
      h2: 'Nos pages maître-chien, région par région',
      intro: 'Chaque ville a sa page, avec ses sites, ses missions types et ses questions :',
      subsections: REGIONS.map((r) => ({ h3: r.titre, list: r.pages.map((v) => v.nom) })),
    },
    {
      h2: 'Nos pages maître-chien par type de mission',
      subsections: [{ h3: 'Missions', list: missions.pages.map((m) => m.fil) }],
    },
  ];
}

const zoneServie = (p) => {
  if (p.role !== 'ville') return [{ '@type': 'Country', name: 'France' }];
  return (p.zone && p.zone.length ? p.zone : [p.nom]).map((nom) => ({ '@type': 'City', name: nom }));
};

function liensAssocies(p) {
  if (p.role === 'nationale') {
    return sansDoublon([...missions.pages.map(lien), ...VILLES.map(lien), PAGES_EXISTANTES.cynophile, PAGES_EXISTANTES.cynodex, PAGES_EXISTANTES.grandDeplacement]);
  }
  if (p.role === 'mission') {
    return sansDoublon([
      lien(NATIONALE),
      ...(p.existantes || []),
      ...missions.pages.filter((m) => m.slug !== p.slug).map(lien),
      ...(p.villes || []).map((s) => PAR_SLUG[s]).filter(Boolean).map(lien),
      PAGES_EXISTANTES.cynophile,
    ]);
  }
  return sansDoublon([
    lien(NATIONALE),
    ...(p.existantes || []),
    ...(p.proches || []).map((s) => PAR_SLUG[s]).filter(Boolean).map(lien),
    ...(p.missionsLiees || []).map((s) => PAR_SLUG[s]).filter(Boolean).map(lien),
    PAGES_EXISTANTES.cynophile,
    PAGES_EXISTANTES.cynodex,
  ]);
}

// Consigne de Théo (21/12/2026, relayée par le pilote) : chaque page de ville dit « MTJ intervient à … ».
// Villes et communes tirées des sites du logiciel (ville et code postal seulement, jamais le client) : « dejaTravaille »
// et « communes » dans les données ; une petite commune est rattachée à la page de la grande ville voisine.
const aLaCommune = (c) => (c.startsWith('Le ') ? `au ${c.slice(3)}` : c.startsWith('Les ') ? `aux ${c.slice(4)}` : `à ${c}`);

function listeCommunes(communes) {
  const items = communes.map(aLaCommune);
  return items.length > 1 ? `${items.slice(0, -1).join(', ')} et ${items[items.length - 1]}` : items[0];
}

function introduction(p) {
  const paragraphes = [...p.intro];
  if (p.role === 'ville') {
    const phrases = [];
    if (!paragraphes.some((x) => x.includes('MTJ Sécurité Privée intervient'))) {
      phrases.push(`MTJ Sécurité Privée intervient ${p.dans}${p.dejaTravaille ? ', où elle a déjà travaillé' : ''}.`);
    }
    if (p.communes && p.communes.length) {
      phrases.push(`Aux alentours, MTJ Sécurité Privée a aussi déjà travaillé ${listeCommunes(p.communes)}.`);
    }
    const faits = faitsConfirmes(p);
    if (faits) phrases.push(faits);
    if (phrases.length) paragraphes.push(phrases.join(' '));
  }
  return paragraphes.join('\n\n');
}

/** Données d'une page « maître-chien » pour SeoPageLayout. */
export function donneesPageMaitreChien(slug) {
  const p = PAR_SLUG[slug];
  if (!p) return null;
  const sections = p.role === 'ville' ? sectionsVille(p) : p.role === 'mission' ? sectionsMission(p) : sectionsNationale(p);
  return {
    slug: p.slug,
    metaTitle: p.titre,
    metaDescription: p.description,
    breadcrumbParent: p.role === 'nationale' ? undefined : { href: NATIONALE.slug, label: NATIONALE.fil },
    breadcrumbCurrent: p.fil,
    areaServed: zoneServie(p),
    h1: p.h1,
    introduction: introduction(p),
    sections,
    faq: [...p.faq.map((f) => ({ question: f.q, answer: f.r })), ...faqCommune(p)],
    conclusion: p.conclusion,
    relatedLinks: liensAssocies(p),
  };
}
