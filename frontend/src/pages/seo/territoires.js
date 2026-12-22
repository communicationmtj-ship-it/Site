// Pages « sécurité privée » par région, par département et pour quelques grandes villes (référencement, n° 311,
// 21/12/2026). Théo, appel du 21/12/2026 vers 12:10 (relayé par le pilote) : « une page par région, une page par
// département pour toutes les catégories de ce qu'on peut proposer […] cyno, France entière […] on doit être les boss
// du SEO […] en sécurité cyno, on doit être indétrônable. » GO de Théo vers 13:10 (« go pour tes recos ») : chaque page
// a un vrai texte local, les métiers réunis sur la page (pas de pages presque identiques par métier et par département).
// Données : data/territoires/<région>.json (une région, ses départements, ses grandes villes). Aucun client cité :
// « a déjà travaillé à » ne nomme que des villes, d'après les sites du logiciel.
import { companyInfo, cnapsCompanies } from '../../data/mock';
import auvergneRhoneAlpes from '../../data/territoires/auvergne-rhone-alpes.json';
import bourgogneFrancheComte from '../../data/territoires/bourgogne-franche-comte.json';
import bretagne from '../../data/territoires/bretagne.json';
import centreValDeLoire from '../../data/territoires/centre-val-de-loire.json';
import corse from '../../data/territoires/corse.json';
import grandEst from '../../data/territoires/grand-est.json';
import hautsDeFrance from '../../data/territoires/hauts-de-france.json';
import ileDeFrance from '../../data/territoires/ile-de-france.json';
import normandie from '../../data/territoires/normandie.json';
import nouvelleAquitaine from '../../data/territoires/nouvelle-aquitaine.json';
import occitanie from '../../data/territoires/occitanie.json';
import paysDeLaLoire from '../../data/territoires/pays-de-la-loire.json';
import provenceAlpesCoteDAzur from '../../data/territoires/provence-alpes-cote-d-azur.json';

// Imports explicites (le pré-rendu ne lit pas les chargements de dossier de webpack) : un fichier par région.
const DONNEES = [
  auvergneRhoneAlpes, bourgogneFrancheComte, bretagne, centreValDeLoire, corse, grandEst, hautsDeFrance,
  ileDeFrance, normandie, nouvelleAquitaine, occitanie, paysDeLaLoire, provenceAlpesCoteDAzur,
];

export const REGIONS_T = DONNEES.map((d) => d.region);
const PAGES = [];
DONNEES.forEach((d) => {
  PAGES.push({ ...d.region, role: 'region' });
  (d.departements || []).forEach((p) => PAGES.push({ ...p, role: 'departement', regionSlug: d.region.slug }));
  (d.villes || []).forEach((p) => PAGES.push({ ...p, role: 'ville', regionSlug: d.region.slug }));
});
const PAR_SLUG = Object.fromEntries(PAGES.map((p) => [p.slug, p]));
export const PAGES_TERRITOIRES = PAGES.map((p) => p.slug);

const METIERS = {
  cyno: { nom: 'Sécurité cynophile (maître-chien)', href: '/securite-cynophile-maitre-chien' },
  cynodex: { nom: "Détection d'explosifs CYNODEX", href: '/detection-explosifs-cynodex' },
  securite: { nom: 'Agents de prévention et de sécurité', href: '/agent-securite-prevention' },
  ssiap: { nom: 'SSIAP, sécurité incendie', href: '/ssiap-securite-incendie' },
  evenementiel: { nom: 'Sécurité événementielle', href: '/securite-evenementielle' },
  chantier: { nom: 'Surveillance de chantiers', href: '/surveillance-chantier-site' },
  industrie: { nom: 'Sites industriels et commerciaux', href: '/securite-sites-industriels-commerciaux' },
  residence: { nom: 'Résidences et villas', href: '/securite-residentielle' },
  erp: { nom: 'Établissements recevant du public', href: '/securite-erp-etablissements-public' },
};

const aLaVille = (c) => (c.startsWith('Le ') ? `au ${c.slice(3)}` : c.startsWith('Les ') ? `aux ${c.slice(4)}` : `à ${c}`);
const liste = (items) => (items.length > 1 ? `${items.slice(0, -1).join(', ')} et ${items[items.length - 1]}` : items[0]);

function dejaTravaille(p) {
  if (p.role !== 'region') return p.deja || [];
  const d = DONNEES.find((x) => x.region.slug === p.slug);
  const toutes = [...(p.deja || []), ...(d.departements || []).flatMap((x) => x.deja || []), ...(d.villes || []).flatMap((x) => x.deja || [])];
  return [...new Set(toutes)].slice(0, 8);
}

function introduction(p) {
  const deja = dejaTravaille(p);
  const phrase = deja.length
    ? `MTJ Sécurité Privée intervient ${p.dans} et y a déjà travaillé, notamment ${liste(deja.map(aLaVille))}.`
    : `MTJ Sécurité Privée intervient ${p.dans}.`;
  return [...p.intro, phrase].join('\n\n');
}

const sectionSites = (p) => ({
  h2: `Ce que nous protégeons ${p.dans}`,
  intro: p.sitesIntro || 'Les sites qui demandent le plus de vigilance :',
  subsections: p.sites.map(([h3, content]) => ({ h3, content })),
});

function sectionMetiers(p) {
  const cles = Object.keys(p.metiers);
  const autres = Object.keys(METIERS).filter((k) => !cles.includes(k)).map((k) => METIERS[k].nom);
  return {
    h2: `Nos métiers ${p.dans}`,
    intro: 'Un seul interlocuteur pour tous vos besoins de sécurité :',
    subsections: [
      ...cles.map((k) => ({ h3: METIERS[k].nom, content: p.metiers[k] })),
      ...(autres.length ? [{ h3: 'Et aussi', list: autres }] : []),
    ],
  };
}

function sectionTerritoire(p) {
  if (p.role === 'region') {
    const d = DONNEES.find((x) => x.region.slug === p.slug);
    return {
      h2: `Les départements ${p.dansRegion || p.dans}`,
      intro: 'Chaque département a sa page, avec ses sites et ses métiers :',
      subsections: [{ h3: 'Départements', list: (d.departements || []).map((x) => x.nom) }],
    };
  }
  return {
    h2: p.role === 'ville' ? `Les quartiers et communes voisines` : `Les villes ${p.dansVilles || p.dans}`,
    intro: 'Nous intervenons partout, des centres-villes aux zones isolées, notamment :',
    subsections: [{ h3: p.role === 'ville' ? 'Secteurs' : 'Villes', list: p.villes }],
  };
}

const sectionIntervention = (p) => ({
  h2: `Comment nous intervenons ${p.dans}`,
  intro: 'Le même sérieux, près de notre siège comme à l\'autre bout de la France :',
  subsections: [
    {
      h3: 'Une société autorisée',
      content: `MTJ Sécurité Privée, dont le siège est à Toulon, est titulaire d'une autorisation d'exercer délivrée par le CNAPS, numéro ${cnapsCompanies.privee.authorization}. Nos agents ont leur carte professionnelle ; nos maîtres-chiens sont titulaires du TFP Agent de Sécurité Cynophile.`,
    },
    {
      h3: 'Dans notre secteur ou en grand déplacement',
      content: "De Bordeaux à Nice jusqu'à Annecy, nos équipes interviennent régulièrement. Ailleurs en France, elles partent en grand déplacement, avec leur équipement et, pour les maîtres-chiens, leur chien ; transport et hébergement sont organisés par nos soins.",
    },
    {
      h3: 'Une permanence qui répond',
      content: `Intervention rapide ; permanence joignable 24 h/24 au ${companyInfo.phone}.`,
    },
  ],
});

const faqCommune = (p) => [
  {
    question: `Vos agents sont-ils autorisés à intervenir ${p.dans} ?`,
    answer: `Oui. MTJ Sécurité Privée est titulaire d'une autorisation d'exercer délivrée par le CNAPS, numéro ${cnapsCompanies.privee.authorization}, valable sur tout le territoire ; nos agents ont leur carte professionnelle et nos maîtres-chiens le TFP Agent de Sécurité Cynophile.`,
  },
  {
    question: 'Comment obtenir un devis pour une mission de sécurité ?',
    answer: `Pour obtenir un devis gratuit et personnalisé, vous pouvez nous contacter par téléphone au ${companyInfo.phone} (permanence joignable 24 h/24), par email à ${companyInfo.email}, ou via notre formulaire de devis en ligne. Nous vous répondons sous 24h et établissons une proposition adaptée à vos besoins.`,
  },
];

const libelle = (p) => (p.role === 'region' ? `Sécurité privée ${p.dans}` : p.role === 'ville' ? `Sécurité privée ${p.dans}` : `Sécurité privée ${p.dans} (${p.code})`);
const lien = (p) => p && { href: p.slug, label: libelle(p) };
const sansDoublon = (liens) => liens.filter(Boolean).filter((l, i, tous) => tous.findIndex((m) => m.href === l.href) === i);

function liensAssocies(p) {
  const metiers = Object.keys(p.metiers).map((k) => ({ href: METIERS[k].href, label: METIERS[k].nom }));
  const existantes = (p.liens || []).map(([href, label]) => ({ href, label }));
  const national = { href: '/maitre-chien-france', label: 'Maître-chien en France' };
  if (p.role === 'region') {
    const d = DONNEES.find((x) => x.region.slug === p.slug);
    return sansDoublon([...(d.departements || []).map(lien), ...(d.villes || []).map(lien), ...existantes, national, ...metiers]);
  }
  const d = DONNEES.find((x) => x.region.slug === p.regionSlug);
  const voisins = (d.departements || []).filter((x) => x.slug !== p.slug).slice(0, 4).map(lien);
  return sansDoublon([lien(PAR_SLUG[p.regionSlug]), ...existantes, ...voisins, national, ...metiers]);
}

const zone = (p) => (p.role === 'ville' ? [{ '@type': 'City', name: p.nom }] : [{ '@type': 'AdministrativeArea', name: p.nom }]);

export function titrePage(p) {
  if (p.titre) return p.titre;
  return p.role === 'region' ? `Sécurité privée ${p.dans} | MTJ Sécurité Privée` : `Sécurité privée ${p.dans} (${p.code}) | MTJ Sécurité Privée`;
}

/** Données d'une page de territoire pour SeoPageLayout. */
export function donneesPageTerritoire(slug) {
  const p = PAR_SLUG[slug];
  if (!p) return null;
  const parent = p.role === 'region' ? undefined : PAR_SLUG[p.regionSlug];
  return {
    slug: p.slug,
    metaTitle: titrePage(p),
    metaDescription: p.description,
    breadcrumbParent: parent ? { href: parent.slug, label: libelle(parent) } : undefined,
    breadcrumbCurrent: libelle(p),
    areaServed: zone(p),
    h1: `Sécurité privée et maître-chien ${p.dans}`,
    introduction: introduction(p),
    sections: [sectionSites(p), sectionMetiers(p), sectionTerritoire(p), sectionIntervention(p)],
    faq: [...p.faq.map(([question, answer]) => ({ question, answer })), ...faqCommune(p)],
    conclusion: `Pour une mission de sécurité ${p.dans}, demandez votre devis gratuit : nous étudions votre site et vous proposons le dispositif adapté.`,
    relatedLinks: liensAssocies(p),
  };
}
