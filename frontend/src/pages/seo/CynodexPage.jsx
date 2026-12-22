import React from 'react';
import SeoPageLayout from './SeoPageLayout';

// 15/11/2026 (règle de Théo, 05:56 : « soit tu met pas soit tu laisse ce qui etait ») : texte du site en
// ligne (04/11/2026), sauf les décisions de Théo : secteur « de Bordeaux à Nice jusqu'à Annecy » à la place
// de « sud de la France » (13/11/2026, « Site perimetre: A partout ») ; aucun chiffre non prouvé
// (13/11/2026, « Site chiffres: B aucun ») ; aucune implantation hors du siège de Toulon ; CYNODEX =
// diplôme du maître-chien de détection d'explosifs (15/11/2026), jamais une « unité » ni une « équipe ».
// Relecture adverse du 15/11/2026 : une phrase qui portait un chiffre est retirée, jamais réécrite (pas de
// « plusieurs » à la place du nombre).
const data = {
  slug: '/detection-explosifs-cynodex',
  themeColor: '#AC8631',
  metaTitle: 'Détection d\'explosifs par chien : CYNODEX | MTJ Sécurité Privée',
  metaDescription: 'Maîtres-chiens diplômés CYNODEX, spécialisés en détection d\'explosifs avec chiens entraînés. MTJ Sécurité Privée intervient de Bordeaux à Nice jusqu\'à Annecy pour sécuriser événements et sites sensibles.',
  breadcrumbCurrent: 'CYNODEX - Détection d\'explosifs',
  areaServed: 'France entière',

  // Théo, 15/11/2026 : le CYNODEX est le diplôme du maître-chien, jamais une équipe (seuls ces mots changent).
  h1: 'CYNODEX — Détection d\'Explosifs par Maître-Chien',
  introduction: `Les maîtres-chiens diplômés CYNODEX de MTJ Sécurité Privée sont spécialisés dans la détection d'explosifs à l'aide de chiens hautement entraînés. Face à la menace terroriste et aux risques liés aux engins explosifs improvisés, ils apportent une capacité de détection inégalée par les technologies conventionnelles.\n\nDiplômés et habilités, nos maîtres-chiens CYNODEX interviennent pour sécuriser les événements de grande envergure, les sites sensibles et les lieux accueillant du public sur l'ensemble du territoire national.`,

  sections: [
    {
      h2: 'Missions de nos maîtres-chiens CYNODEX',
      intro: 'L\'expertise CYNODEX de MTJ Sécurité Privée couvre l\'ensemble des besoins en détection d\'explosifs, de la prévention à l\'intervention d\'urgence.',
      subsections: [
        {
          h3: 'Levée de doute et inspection de sites',
          content: 'Nos maîtres-chiens CYNODEX effectuent des levées de doute sur les colis ou objets suspects identifiés dans vos locaux ou sur vos sites. Le chien de détection d\'explosifs, grâce à son flair exceptionnel, est capable d\'identifier des traces infimes de matières explosives, même dissimulées. Cette prestation est essentielle pour les sièges d\'entreprises, les administrations, les ambassades et les lieux de pouvoir.',
          list: ['Levée de doute sur colis suspects', 'Inspection de véhicules', 'Vérification de locaux avant occupation', 'Recherche de matières explosives']
        },
        {
          h3: 'Sécurisation pré-événementielle',
          content: 'Avant chaque événement majeur (concert, match sportif, congrès, sommet diplomatique), nos maîtres-chiens CYNODEX procèdent à une inspection complète des lieux. Le chien détecteur balaye l\'ensemble de l\'enceinte, des coulisses, des zones techniques et des parkings pour garantir l\'absence de toute menace explosive. Cette prestation s\'inscrit dans une démarche globale de sûreté événementielle.'
        }
      ]
    },
    {
      h2: 'Compétences et habilitations CYNODEX',
      intro: 'La détection d\'explosifs exige un niveau de certification et d\'entraînement supérieur aux missions de sécurité cynophile classiques.',
      subsections: [
        {
          h3: 'Certification spécialisée détection d\'explosifs',
          content: 'Nos maîtres-chiens CYNODEX sont titulaires de certifications spécifiques en détection d\'explosifs, en complément de leur carte professionnelle CNAPS. Cette qualification atteste de leur capacité à identifier l\'ensemble des familles d\'explosifs (militaires, commerciaux, artisanaux) et à opérer selon des protocoles stricts de sécurité.'
        },
        {
          h3: 'Chiens détecteurs : entraînement spécialisé',
          content: 'Les chiens de nos maîtres-chiens CYNODEX suivent un programme d\'entraînement intensif et continu à la détection de matières explosives. Leur entraînement est supervisé par des spécialistes et fait l\'objet d\'évaluations régulières pour garantir un taux de détection optimal.'
        },
        {
          h3: 'Coordination avec les forces de l\'ordre',
          content: 'En cas de détection positive, nos maîtres-chiens CYNODEX appliquent des protocoles d\'alerte stricts et assurent la liaison avec les forces de sécurité intérieure (police, gendarmerie, démineurs). Notre professionnalisme et notre rigueur en font un partenaire de confiance des autorités dans la chaîne de sécurité nationale.'
        }
      ]
    },
    {
      h2: 'Applications et secteurs d\'intervention',
      subsections: [
        {
          h3: 'Événements de grande envergure',
          content: 'Festivals, concerts, compétitions internationales, sommets politiques : nos maîtres-chiens CYNODEX sécurisent les événements accueillant des milliers de personnes. Nous intervenons en amont de l\'événement pour l\'inspection des lieux et pendant la manifestation pour assurer une veille permanente.',
          list: ['Festivals et concerts', 'Événements sportifs internationaux', 'Congrès et salons professionnels', 'Cérémonies officielles']
        },
        {
          h3: 'Sites sensibles et infrastructures critiques',
          content: 'Nos maîtres-chiens CYNODEX protègent les infrastructures critiques : centres commerciaux, gares, aéroports, sites militaires, installations nucléaires et bâtiments gouvernementaux. La détection canine offre une couche de sécurité complémentaire aux dispositifs technologiques existants (portiques, scanners, caméras).'
        }
      ]
    },
    // 22/12/2026 (plan de 2 mois, recherche « détection d'explosifs ») : partie ajoutée, chaque règle lue sur une
    // source officielle (relevé du 22/12/2026), listée dans « Sources officielles » ; le texte au-dessus est
    // inchangé. CYNODEX reste la certification du maître-chien et de son chien, jamais une « unité ».
    {
      h2: 'Détection d\'explosifs par chien : le cadre à connaître',
      intro: 'La cyno-détection d\'explosifs par une entreprise privée est prévue par l\'article L. 613-7-1 A du code de la sécurité intérieure, issu de la loi du 25 mai 2021, et contrôlée par le Conseil national des activités privées de sécurité (CNAPS).',
      subsections: [
        {
          h3: 'Une certification renouvelée chaque année',
          content: 'La certification CYNODEX est délivrée par le centre national de certification CYNODEX du ministère de l\'Intérieur, et non par le CNAPS. Elle vaut un an et se renouvelle. Elle est exigée depuis le 1er janvier 2023 dans les transports et depuis le 1er avril 2024 dans les autres domaines ; depuis cette date, la carte professionnelle du maître-chien porte deux mentions : surveillance humaine et cyno-détection d\'explosifs.'
        },
        {
          h3: 'Une mission déclarée et bornée',
          content: 'Chaque mission se déroule dans un lieu et pour une durée déterminés, après une déclaration préalable de l\'entreprise au préfet. La détection ne s\'exerce jamais sur des personnes : le chien ne recherche que des explosifs, sans palpation ni fouille de bagages menée en même temps. Un chien n\'a qu\'un seul maître, et un maître conduit deux chiens au plus.'
        },
        {
          h3: 'Un entraînement suivi et contrôlé',
          content: 'Le maître-chien et son chien suivent un entraînement régulier de 4 heures par mois, consigné dans un carnet. Le ministre de l\'Intérieur peut suspendre ou retirer la certification. Avant de signer, demandez la carte professionnelle et la certification en cours de validité du maître-chien affecté à votre mission : notre guide pour choisir une société de maître-chien détaille ces vérifications.'
        }
      ]
    }
  ],
  verifie: '22/12/2026',
  sources: [
    { titre: 'CNAPS : fiche pratique « Activité de cyno-détection d\'explosifs »', url: "https://cnaps.interieur.gouv.fr/content/download/5233/43468/file/Fiche%20pratique%20-%20Activit%C3%A9%20de%20cyno-d%C3%A9tection%20d'explosifs.pdf" },
    { titre: 'Ministère de l\'Intérieur : le dispositif CYNODEX', url: 'https://masecurite.interieur.gouv.fr/media/1209/download/Dispositif%20Cynodex.pdf' },
    { titre: 'CNAPS : référentiel de contrôle « Agent cynophile » (juillet 2024)', url: 'https://www.cnaps.interieur.gouv.fr/content/download/5418/44615/file/R%C3%A9f%C3%A9rentiel%20de%20contr%C3%B4le%20-%20Agent%20cynophile.pdf' },
  ],

  faq: [
    {
      question: 'Qu\'est-ce que le CYNODEX exactement ?',
      answer: 'CYNODEX signifie "Cynophile Détection d\'Explosifs". C\'est le diplôme du maître-chien de détection de matières explosives à l\'aide de chiens spécialement entraînés. Les maîtres-chiens diplômés CYNODEX interviennent pour sécuriser des sites et des événements en identifiant la présence potentielle d\'engins explosifs.'
    },
    {
      question: 'Le chien peut-il détecter tous les types d\'explosifs ?',
      answer: 'Leur entraînement est continuellement mis à jour pour intégrer les nouvelles menaces identifiées.'
    },
    {
      question: 'Dans quels délais pouvez-vous intervenir ?',
      answer: 'MTJ Sécurité Privée peut mobiliser ses maîtres-chiens CYNODEX sous 24 à 48 heures pour les missions planifiées. En cas d\'urgence ou de levée de doute immédiate, nous disposons d\'une capacité d\'intervention rapide de Bordeaux à Nice jusqu\'à Annecy. Contactez-nous au 07 60 73 82 06 pour évaluer votre besoin.'
    }
  ],

  conclusion: `La détection d'explosifs par unité cynophile représente l'un des moyens les plus fiables et les plus efficaces pour sécuriser vos sites et vos événements face à la menace terroriste. MTJ Sécurité Privée vous offre cette expertise de pointe, soutenue par des maîtres-chiens diplômés CYNODEX et des chiens entraînés aux standards les plus élevés.\n\nProtégez vos collaborateurs, vos clients et votre public avec une solution de détection éprouvée. Contactez MTJ Sécurité Privée pour un devis adapté à votre situation.`,

  relatedLinks: [
    { href: '/securite-cynophile-maitre-chien', label: 'Sécurité cynophile et maître-chien' },
    { href: '/securite-evenementielle', label: 'Sécurité événementielle' },
    { href: '/agent-securite-prevention', label: 'Agent de prévention et sécurité' },
    { href: '/securite-privee-toulon', label: 'Sécurité privée à Toulon' },
    { href: '/securite-privee-nice-monaco', label: 'Sécurité privée Nice & Monaco' },
    { href: '/securite-privee-toulouse', label: 'Sécurité privée à Toulouse' },
    // 22/12/2026 : la page du Var sort 1re sur « société cynophile détection explosifs Var » (relevé du jour).
    { href: '/securite-privee-var', label: 'Sécurité privée dans le Var' },
    { href: '/guide-choisir-societe-maitre-chien', label: 'Guide : choisir une société de maître-chien' },
  ]
};

export default function CynodexPage() {
  return <SeoPageLayout data={data} />;
}
