// Liens des pages existantes vers les guides et les pages métiers (n° 342, 22/12/2026).
// Les pages existantes gardent leur titre et leur texte : elles reçoivent seulement ces liens, ajoutés à leurs
// « Pages associées » par SeoPageLayout. Fichier léger (aucune donnée de page importée) : chargé par toutes les pages.

const LIBELLES = {
  '/guide-choisir-societe-maitre-chien': 'Guide : choisir une société de maître-chien',
  '/reglementation-maitre-chien-securite-privee': 'La réglementation du maître-chien',
  '/metiers-et-diplomes-securite-privee': 'Métiers et diplômes de la sécurité privée',
  '/devenir-maitre-chien-securite-privee': 'Devenir maître-chien en sécurité privée',
  '/devenir-agent-de-securite': 'Devenir agent de sécurité',
};

const GUIDES = ['/guide-choisir-societe-maitre-chien', '/reglementation-maitre-chien-securite-privee'];

const LIENS = {
  '/maitre-chien-france': [...GUIDES, '/devenir-maitre-chien-securite-privee'],
  '/securite-cynophile-maitre-chien': [...GUIDES, '/devenir-maitre-chien-securite-privee'],
  '/detection-explosifs-cynodex': ['/reglementation-maitre-chien-securite-privee', '/devenir-maitre-chien-securite-privee'],
  '/maitre-chien-detection-explosifs': ['/reglementation-maitre-chien-securite-privee', '/guide-choisir-societe-maitre-chien'],
  '/agent-securite-prevention': ['/devenir-agent-de-securite', '/metiers-et-diplomes-securite-privee'],
  '/ssiap-securite-incendie': ['/metiers-et-diplomes-securite-privee'],
  '/protection-rapprochee': ['/metiers-et-diplomes-securite-privee'],
  '/grand-deplacement-securite-france': ['/guide-choisir-societe-maitre-chien'],
};

// Les autres pages maître-chien (missions, villes) et les pages territoires mènent au guide du client.
const PAR_DEFAUT = ['/guide-choisir-societe-maitre-chien'];

export function liensGuides(slug) {
  if (!slug) return [];
  let cibles = LIENS[slug];
  if (!cibles && (slug.startsWith('/maitre-chien-') || slug.startsWith('/securite-privee-'))) cibles = PAR_DEFAUT;
  return (cibles || []).map((href) => ({ href, label: LIBELLES[href] }));
}

export const LIBELLES_GUIDES = LIBELLES;
export const LIENS_GUIDES = LIENS;
