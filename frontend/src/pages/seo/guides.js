// Pages « guide » (choisir une société de maître-chien, ce que dit la loi) et pages « métiers » (devenir
// maître-chien, agent de sécurité, agent SSIAP ; titres et diplômes) : n° 342, appel de Théo du 22/12/2026,
// relayé par le pilote : « faire des pages […] qui expliquent comment on se forme en tant que maître chien,
// comment on devient maître chien en sécurité privée, comment on devient agent de sécurité […] comment on
// passe tel diplôme. Ça aide aussi au référencement. »
//
// Règles de contenu (garde : backend/tests/test_site_guides_metiers_22_12.py) :
// - chaque règle, durée, diplôme ou démarche vient d'une source officielle lue le jour de la vérification
//   (Légifrance, CNAPS, ministère de l'Intérieur, France compétences, Service-Public), citée en bas de page avec
//   la date ; ce qui n'est pas confirmé n'est pas écrit ;
// - MTJ Sécurité Privée n'est pas présentée comme un organisme de formation ; aucune promesse d'embauche : les
//   pages métiers mènent à la page recrutement existante ;
// - aucun client, aucun nom d'agent, aucune certification annoncée, aucun avis ni étoile.
import donnees from '../../data/guides/guides.json';

export const PAGES_GUIDES = donnees.pages;

const PAR_SLUG = Object.fromEntries(PAGES_GUIDES.map((p) => [p.slug, p]));

const CTA_RECRUTEMENT = {
  titre: 'Travailler dans la sécurité privée',
  texte: 'Les postes ouverts chez MTJ Sécurité Privée sont publiés sur notre page recrutement. Pour une mission de sécurité, demandez un devis.',
  bouton: 'Voir la page recrutement',
  href: '/recrutement',
};

const blocs = (liste) => (liste || []).map((i) => ({ h3: i.h3, content: i.texte, list: i.liste }));

/** Données d'une page « guide » ou « métier » pour SeoPageLayout. */
export function donneesPageGuide(slug) {
  const p = PAR_SLUG[slug];
  if (!p) return null;
  const parent = p.parent ? PAR_SLUG[p.parent] || donnees.parents[p.parent] : null;
  return {
    slug: p.slug,
    metaTitle: p.titre,
    metaDescription: p.description,
    breadcrumbParent: parent ? { href: p.parent, label: parent.fil } : undefined,
    breadcrumbCurrent: p.fil,
    h1: p.h1,
    introduction: p.intro.join('\n\n'),
    sections: p.parties.map((s) => ({ h2: s.h2, intro: s.intro, subsections: blocs(s.items) })),
    faq: p.faq.map((f) => ({ question: f.q, answer: f.r })),
    conclusion: p.conclusion,
    relatedLinks: p.liens,
    sources: p.sources,
    verifie: donnees.verifie,
    article: { datePublished: donnees.publie, dateModified: donnees.modifie },
    cta: p.role === 'metier' ? CTA_RECRUTEMENT : undefined,
  };
}
