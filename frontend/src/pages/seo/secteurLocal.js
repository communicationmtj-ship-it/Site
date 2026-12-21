// Pages locales des secteurs de Monaco, Cannes et Saint-Tropez, et page du Var (lot 1 du référencement, 21/12/2026).
// Décision de Théo du 19/12/2026 vers 23:10 (n° 245) : « Je veux que tu mettes le paquet en référencement que
// ce soit sur Monaco, Cannes, Saint-Tropez et toutes les villes dans un secteur de 20 kilomètres autour de ces
// villes. » Communes retenues : 20 km ou moins à vol d'oiseau du centre de Monaco, de Cannes ou de Saint-Tropez
// (France et Monaco, pas l'Italie), calcul du 21/12/2026 (données geo.api.gouv.fr et Wikidata).
//
// Règles de contenu (garde : backend/tests/test_site_referencement_21_12.py) :
// - chaque page a son propre texte local, vrai et public (lieux, événements, quartiers), sans copier-coller ;
//   les toutes petites communes sont regroupées dans une page de secteur ;
// - rien sur MTJ qui ne soit déjà prouvé : aucune mission passée, aucun client, aucun chiffre, aucun délai,
//   aucune agence locale (seul le siège de Toulon) ;
// - Monaco est un autre État : aucune phrase sur le droit d'y exercer ni sur des références là-bas ; les phrases
//   proposées attendent Théo dans le champ « aValider » des données, jamais affiché ;
// - l'autorisation d'exercer citée est celle lue sur la décision du CNAPS du 23/05/2024 (numéro et activité
//   identiques à data/mock.js, lecture de la pièce le 21/12/2026).
import monaco from '../../data/secteurs/secteur-monaco.json';
import cannes from '../../data/secteurs/secteur-cannes.json';
import saintTropez from '../../data/secteurs/secteur-saint-tropez.json';
import varDepartement from '../../data/secteurs/secteur-var.json';
import { companyInfo, cnapsCompanies } from '../../data/mock';

export const PAGES_SECTEURS = [...monaco.pages, ...cannes.pages, ...saintTropez.pages, ...varDepartement.pages];

const PAR_SLUG = Object.fromEntries(PAGES_SECTEURS.map((p) => [p.slug, p]));
const PAGE_DU_SECTEUR = Object.fromEntries(
  PAGES_SECTEURS.filter((p) => p.role === 'secteur').map((p) => [p.secteur, p])
);

export const pageSecteur = (slug) => PAR_SLUG[slug];

const LIENS_METIERS = [
  { href: '/securite-cynophile-maitre-chien', label: 'Sécurité cynophile et maître-chien' },
  { href: '/detection-explosifs-cynodex', label: 'Détection d\'explosifs CYNODEX' },
  { href: '/securite-evenementielle', label: 'Sécurité événementielle' },
  { href: '/agent-securite-prevention', label: 'Agent de prévention et sécurité' },
];

// Les métiers de MTJ Sécurité Privée, tels que le site en ligne les nomme.
const PRESTATIONS = [
  'Agents de prévention et de sécurité, rondes et contrôle d\'accès',
  'Maîtres-chiens : patrouilles cynophiles de jour comme de nuit',
  'Détection d\'explosifs par un maître-chien diplômé CYNODEX',
  'Agents SSIAP 1, 2 et 3 pour la sécurité incendie',
  'Sécurité événementielle : accueil, filtrage, contrôle périmétrique',
  'Surveillance de chantiers et de sites',
  // Théo, appels du 21/12/2026 (relayés par le pilote) : vers 01:25 « intervention rapide » ; vers 01:27 « Joignable
  // 24-24 avec le numéro permanence qui est joignable » ; vers 01:28, le numéro du site est celui de la permanence : « Oui, c'est lui ».
  `Intervention rapide ; permanence joignable 24 h/24 au ${companyInfo.phone}`,
];

const lien = (p) => ({ href: p.slug, label: p.fil });

// Questions communes à toutes les pages locales : réponses du site en ligne (page cynophile et questions
// fréquentes des pages de villes), plus le numéro d'autorisation lu sur la pièce.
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

const zoneServie = (p) =>
  (p.zone && p.zone.length ? p.zone : [p.nom]).map((nom) => ({ '@type': 'City', name: nom }));

/** Données d'une page locale de secteur pour SeoPageLayout. */
export function donneesPageSecteur(slug) {
  const p = PAR_SLUG[slug];
  if (!p) return null;
  const secteur = PAGE_DU_SECTEUR[p.secteur];
  const sections = [
    {
      h2: p.lieux.h2,
      intro: p.lieux.intro,
      subsections: p.lieux.items.map((i) => ({ h3: i.h3, content: i.texte, list: i.liste })),
    },
    {
      h2: p.cyno.h2,
      intro: p.cyno.texte,
      subsections: (p.cyno.items || []).map((i) => ({ h3: i.h3, content: i.texte, list: i.liste })),
    },
  ];
  if (p.communes && p.communes.length) {
    sections.push({
      h2: p.communesTitre,
      intro: p.communesIntro,
      subsections: p.communes.map((c) => ({ h3: c.nom, content: c.texte })),
    });
  }
  sections.push({
    h2: `Nos prestations de sécurité ${p.dans}`,
    intro: `MTJ Sécurité Privée, dont le siège est à Toulon, intervient ${p.dans} avec l'ensemble de ses métiers :`,
    subsections: [{ h3: 'Ce que nous assurons sur place', list: PRESTATIONS }],
  });

  const voisines = (p.voisines || []).map((s) => PAR_SLUG[s]).filter(Boolean).map(lien);
  const pagesDuSecteur =
    p.role === 'secteur'
      ? PAGES_SECTEURS.filter((x) => x.secteur === p.secteur && x.slug !== p.slug).map(lien)
      : [];
  const autresSecteurs = PAGES_SECTEURS.filter((x) => x.role === 'secteur' && x.slug !== (secteur && secteur.slug)).map(lien);
  const relatedLinks = [
    ...(p.role !== 'secteur' && secteur ? [lien(secteur)] : []),
    ...pagesDuSecteur,
    ...voisines,
    ...(p.role === 'secteur' ? autresSecteurs : []),
    ...(p.departement === 'Alpes-Maritimes' ? [{ href: '/securite-privee-nice-monaco', label: 'Sécurité privée Nice & Monaco' }] : []),
    ...(p.departement === 'Var' ? [{ href: '/securite-privee-toulon', label: 'Sécurité privée à Toulon' }] : []),
    ...LIENS_METIERS,
  ].filter((l, i, tous) => tous.findIndex((m) => m.href === l.href) === i);

  return {
    slug: p.slug,
    metaTitle: p.titre,
    metaDescription: p.description,
    breadcrumbParent: p.role !== 'secteur' && secteur ? { href: secteur.slug, label: secteur.fil } : undefined,
    breadcrumbCurrent: p.fil,
    areaServed: zoneServie(p),
    h1: p.h1,
    introduction: p.intro.join('\n\n'),
    sections,
    faq: [...p.faq.map((f) => ({ question: f.q, answer: f.r })), ...faqCommune(p)],
    conclusion: p.conclusion,
    relatedLinks,
  };
}
