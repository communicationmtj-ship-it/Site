// Liens des pages déjà en ligne (et de celles du lot 1) vers les pages « maître-chien » du lot 2
// (21/12/2026). Les pages existantes gardent leur titre et leur texte : elles reçoivent seulement
// ces liens, ajoutés à leurs « Pages associées » par SeoPageLayout.
// Fichier volontairement léger (pas d'import des données des pages) : il est chargé par toutes les pages.

const LIBELLES = {
  '/maitre-chien-france': 'Maître-chien en France',
  '/maitre-chien-chantier': 'Maître-chien pour chantier',
  '/maitre-chien-evenementiel': 'Maître-chien pour événement',
  '/maitre-chien-site-industriel': 'Maître-chien pour site industriel',
  '/maitre-chien-entrepot-logistique': 'Maître-chien pour entrepôt',
  '/maitre-chien-villa-residence': 'Maître-chien pour villa',
  '/maitre-chien-detection-explosifs': "Maître-chien détection d'explosifs",
  '/maitre-chien-toulon': 'Maître-chien à Toulon',
  '/maitre-chien-hyeres': 'Maître-chien à Hyères',
  '/maitre-chien-la-seyne-sur-mer': 'Maître-chien à La Seyne-sur-Mer',
  '/maitre-chien-draguignan': 'Maître-chien à Draguignan',
  '/maitre-chien-brignoles': 'Maître-chien à Brignoles',
  '/maitre-chien-marseille': 'Maître-chien à Marseille',
  '/maitre-chien-lyon': 'Maître-chien à Lyon',
  '/maitre-chien-bordeaux': 'Maître-chien à Bordeaux',
  '/maitre-chien-toulouse': 'Maître-chien à Toulouse',
  '/maitre-chien-montpellier': 'Maître-chien à Montpellier',
  '/maitre-chien-nimes': 'Maître-chien à Nîmes',
  '/maitre-chien-perpignan': 'Maître-chien à Perpignan',
  '/maitre-chien-avignon': 'Maître-chien à Avignon',
  '/maitre-chien-grenoble': 'Maître-chien à Grenoble',
  '/maitre-chien-annecy': 'Maître-chien à Annecy',
  '/maitre-chien-paris': 'Maître-chien à Paris',
  '/maitre-chien-nantes': 'Maître-chien à Nantes',
  '/maitre-chien-metz': 'Maître-chien à Metz et Amnéville',
  '/maitre-chien-amiens': 'Maître-chien à Amiens',
  '/maitre-chien-dijon': 'Maître-chien à Dijon',
  '/maitre-chien-le-mans': 'Maître-chien au Mans',
  '/maitre-chien-poitiers': 'Maître-chien à Poitiers',
};

const LIENS = {
  // Pages de ville en ligne → la page maître-chien de la même ville
  // 22/12/2026 soir (n° 334) : plus les deux pages maître-chien voisines de Toulon, peu reliées jusqu'ici.
  '/securite-privee-toulon': ['/maitre-chien-toulon', '/maitre-chien-france', '/maitre-chien-la-seyne-sur-mer', '/maitre-chien-hyeres'],
  '/securite-privee-marseille': ['/maitre-chien-marseille', '/maitre-chien-france'],
  '/securite-privee-lyon': ['/maitre-chien-lyon', '/maitre-chien-france'],
  '/securite-privee-bordeaux': ['/maitre-chien-bordeaux', '/maitre-chien-france'],
  '/securite-privee-toulouse': ['/maitre-chien-toulouse', '/maitre-chien-france'],
  '/securite-privee-montpellier': ['/maitre-chien-montpellier', '/maitre-chien-france'],
  '/securite-privee-nimes': ['/maitre-chien-nimes', '/maitre-chien-france'],
  '/securite-privee-perpignan': ['/maitre-chien-perpignan', '/maitre-chien-france'],
  '/securite-privee-avignon': ['/maitre-chien-avignon', '/maitre-chien-france'],
  '/securite-privee-grenoble': ['/maitre-chien-grenoble', '/maitre-chien-france'],
  '/securite-privee-annecy': ['/maitre-chien-annecy', '/maitre-chien-france'],
  // Pages de secteur → la page nationale
  '/securite-privee-nice-monaco': ['/maitre-chien-france', '/maitre-chien-villa-residence'],
  '/securite-privee-sud-france': ['/maitre-chien-france', '/maitre-chien-marseille', '/maitre-chien-toulouse'],
  '/grand-deplacement-securite-france': ['/maitre-chien-france', '/maitre-chien-paris', '/maitre-chien-nantes', '/maitre-chien-metz', '/maitre-chien-amiens', '/maitre-chien-dijon', '/maitre-chien-le-mans', '/maitre-chien-poitiers'],
  '/securite-privee-monaco': ['/maitre-chien-france', '/maitre-chien-evenementiel'],
  '/securite-privee-cannes': ['/maitre-chien-france', '/maitre-chien-evenementiel'],
  '/securite-privee-saint-tropez': ['/maitre-chien-france', '/maitre-chien-villa-residence', '/maitre-chien-hyeres', '/maitre-chien-draguignan'],
  '/securite-privee-var': ['/maitre-chien-france', '/maitre-chien-toulon', '/maitre-chien-hyeres', '/maitre-chien-la-seyne-sur-mer', '/maitre-chien-draguignan', '/maitre-chien-brignoles'],
  // Pages de service → la page maître-chien du même type de mission
  // 22/12/2026 (plan de 2 mois) : plus les pages maître-chien des villes visées en premier (Toulon, Nîmes,
  // Marseille, Montpellier), où la page cynophile nationale n'envoyait pas encore.
  '/securite-cynophile-maitre-chien': ['/maitre-chien-france', '/maitre-chien-chantier', '/maitre-chien-evenementiel', '/maitre-chien-site-industriel', '/maitre-chien-entrepot-logistique', '/maitre-chien-villa-residence', '/maitre-chien-detection-explosifs', '/maitre-chien-toulon', '/maitre-chien-nimes', '/maitre-chien-marseille', '/maitre-chien-montpellier'],
  '/detection-explosifs-cynodex': ['/maitre-chien-detection-explosifs', '/maitre-chien-france'],
  '/surveillance-chantier-site': ['/maitre-chien-chantier'],
  '/securite-evenementielle': ['/maitre-chien-evenementiel'],
  '/securite-sites-industriels-commerciaux': ['/maitre-chien-site-industriel', '/maitre-chien-entrepot-logistique'],
  '/securite-residentielle': ['/maitre-chien-villa-residence'],
};

// Pages du secteur de Saint-Tropez (Var, lot 1) → la page nationale et les pages maître-chien du Var qui
// couvrent ce secteur, Hyères et Draguignan (22/12/2026 soir, n° 334). Aucune page maître-chien n'existe dans
// les Alpes-Maritimes : leurs pages gardent la page nationale.
const PAGES_VAR_LOT1 = [
  '/securite-privee-saint-tropez',
  '/securite-privee-sainte-maxime',
  '/securite-privee-cogolin',
  '/securite-privee-grimaud-port-grimaud',
  '/securite-privee-ramatuelle',
  '/securite-privee-la-croix-valmer',
  '/securite-privee-cavalaire-sur-mer',
  '/securite-privee-roquebrune-sur-argens',
  '/securite-privee-golfe-de-saint-tropez-arriere-pays',
  '/securite-privee-frejus-saint-raphael',
];
const LIENS_VAR = ['/maitre-chien-france', '/maitre-chien-hyeres', '/maitre-chien-draguignan'];

// Les autres pages de commune du lot 1 mènent à la page nationale.
const PAR_DEFAUT_COMMUNES = ['/maitre-chien-france'];

export function liensMaitreChien(slug) {
  if (!slug) return [];
  let cibles = LIENS[slug];
  if (!cibles && PAGES_VAR_LOT1.includes(slug)) cibles = LIENS_VAR;
  if (!cibles && slug.startsWith('/securite-privee-')) cibles = PAR_DEFAUT_COMMUNES;
  return (cibles || []).map((href) => ({ href, label: LIBELLES[href] }));
}

export const LIBELLES_MAITRE_CHIEN = LIBELLES;
