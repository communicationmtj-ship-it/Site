import React from 'react';
import SeoPageLayout from './SeoPageLayout';
import { ZONE_DESSERVIE } from '../../data/perimetre';
import { companyInfo } from '../../data/mock';

// 15/11/2026 (règle de Théo, 05:56 : « soit tu met pas soit tu laisse ce qui etait ») : texte du site en
// ligne (04/11/2026), sauf les décisions de Théo : secteur « de Bordeaux à Nice jusqu'à Annecy » à la place
// de « sud de la France » (13/11/2026, « Site perimetre: A partout ») ; aucun chiffre non prouvé
// (13/11/2026, « Site chiffres: B aucun ») ; aucune implantation hors du siège de Toulon ; CYNODEX =
// diplôme du maître-chien de détection d'explosifs (15/11/2026), jamais une « unité » ni une « équipe ».
// Relecture adverse du 15/11/2026 : une phrase qui portait un chiffre est retirée (avec celle qui en dépend),
// jamais réécrite ; dans la question sur la zone, seul le secteur remplace « sud de la France ».
const data = {
  slug: '/securite-cynophile-maitre-chien',
  themeColor: '#AC8631',
  metaTitle: 'Sécurité cynophile pour sites et événements | MTJ Sécurité Privée',
  metaDescription: 'Sécurité cynophile : agents maître-chien pour vos sites et événements, de Bordeaux à Nice jusqu\'à Annecy et partout en France. Devis gratuit.',
  breadcrumbCurrent: 'Sécurité cynophile',
  areaServed: ZONE_DESSERVIE,

  h1: 'Sécurité Cynophile et Maître-Chien d\'Intervention',
  introduction: `MTJ Sécurité Privée dispose d'une unité cynophile d'élite spécialisée dans la surveillance renforcée et l'intervention rapide. Nos binômes maître-chien sont formés aux techniques les plus avancées de détection, de dissuasion et d'intervention.\n\nLa présence d'un chien de sécurité multiplie l'efficacité dissuasive d'un agent seul. C'est une solution de sécurité éprouvée, particulièrement adaptée aux sites étendus, aux rondes de nuit et aux environnements à haut risque.\n\nIntervention rapide ; permanence joignable 24 h/24 au ${companyInfo.phone}.`,

  sections: [
    {
      h2: 'Nos prestations de sécurité cynophile',
      intro: 'L\'unité cynophile de MTJ Sécurité Privée intervient dans des configurations variées, de la surveillance de routine à l\'intervention d\'urgence.',
      subsections: [
        {
          h3: 'Cyno d\'intervention : surveillance et patrouilles',
          content: 'Nos binômes cyno d\'intervention assurent des rondes et des patrouilles sur vos sites sensibles. Le chien d\'intervention, grâce à ses capacités olfactives et auditives supérieures, détecte toute présence suspecte bien avant un agent humain seul. Ce dispositif est particulièrement efficace pour la surveillance nocturne de zones étendues : parkings, entrepôts, chantiers et zones industrielles.',
          list: ['Patrouilles cynophiles diurnes et nocturnes', 'Surveillance de sites étendus', 'Intervention rapide sur alerte', 'Effet dissuasif renforcé']
        },
        {
          h3: 'Sécurité cynophile événementielle',
          content: 'Lors de vos événements (concerts, festivals, manifestations sportives), nos équipes cynophiles assurent un contrôle périmétrique efficace. Les chiens d\'intervention permettent de sécuriser les zones de rassemblement, de filtrer les accès et de réagir instantanément en cas d\'incident. Leur présence est un gage de sérénité pour les organisateurs et les participants.'
        }
      ]
    },
    {
      h2: 'Formation et certification de nos équipes cynophiles',
      intro: 'La qualité de notre unité cynophile repose sur une formation rigoureuse des maîtres-chiens et de leurs partenaires canins.',
      subsections: [
        {
          h3: 'Certification agent cynophile et carte professionnelle',
          content: 'Nos maîtres-chiens sont titulaires du TFP Agent de Sécurité Cynophile et de la carte professionnelle délivrée par le CNAPS. Cette certification garantit leur compétence dans le dressage, le maniement du chien en mission de sécurité, les techniques de contention et les premiers secours. Chaque binôme homme-chien est évalué régulièrement pour maintenir un niveau opérationnel optimal.'
        },
        {
          h3: 'Sélection et entraînement des chiens',
          content: 'Nos chiens d\'intervention sont sélectionnés pour leurs aptitudes physiques, leur tempérament équilibré et leur capacité d\'obéissance. Ils sont entraînés quotidiennement dans des conditions réalistes pour maintenir leur réactivité et leur fiabilité en situation opérationnelle. Bergers allemands, bergers belges malinois et autres races de travail composent notre effectif canin.'
        },
        {
          h3: 'Suivi vétérinaire et bien-être animal',
          content: 'MTJ Sécurité Privée accorde une importance capitale au bien-être de ses chiens. Un suivi vétérinaire régulier est assuré, avec des bilans de santé complets, un programme de vaccination à jour et une alimentation adaptée à l\'effort physique intense de chaque animal. Le respect de l\'animal fait partie intégrante de notre éthique professionnelle.'
        }
      ]
    },
    {
      h2: 'Avantages de la sécurité cynophile',
      subsections: [
        {
          h3: 'Dissuasion maximale et détection précoce',
          content: 'La présence d\'un chien d\'intervention constitue le niveau de dissuasion le plus élevé en sécurité privée. De plus, l\'odorat du chien détecte une présence humaine à plusieurs centaines de mètres, même dans l\'obscurité totale, offrant une capacité de détection inégalée.'
        },
        {
          h3: 'Rapport coût-efficacité optimal',
          content: 'C\'est une solution particulièrement adaptée aux sites étendus ou aux missions nocturnes.'
        }
      ]
    },
    // 22/12/2026 (n° 342, recherche « sécurité cynophile ») : partie ajoutée, chaque règle lue ce jour sur une source
    // officielle (relevé du 22/12/2026), listée dans « Sources officielles » ; le texte au-dessus est inchangé.
    {
      h2: 'Sécurité cynophile : le cadre à connaître',
      intro: 'La sécurité cynophile est une activité réglementée, contrôlée par le Conseil national des activités privées de sécurité (CNAPS).',
      subsections: [
        {
          h3: 'Une carte propre au maître-chien',
          content: 'Pour le CNAPS, le travail avec un chien est une activité à part : l\'agent détient la carte « surveillance humaine ou gardiennage avec l\'usage d\'un chien », qui porte le numéro d\'identification de chacun des chiens qu\'il peut employer. Une carte de surveillance seule ne suffit pas.'
        },
        {
          h3: 'L\'usage du chien',
          content: 'Le chien reste en présence immédiate et continue de son maître, et il est tenu en laisse dans les lieux publics ou ouverts au public. Les chiens de première catégorie sont exclus de ce métier. L\'accord de branche du 26 septembre 2016 décrit l\'usage du chien comme préventif et dissuasif.'
        },
        {
          h3: 'Vérifier une société avant de signer',
          content: 'Le portail public de consultation des titres du CNAPS, ouvert sans compte, permet de vérifier l\'autorisation d\'une entreprise et la carte d\'un agent. Notre guide pour choisir une société de maître-chien détaille les points à contrôler, et notre page sur la réglementation réunit les textes.'
        }
      ]
    }
  ],
  verifie: '22/12/2026',
  sources: [
    { titre: 'CNAPS : exercer le métier d\'agent de sécurité privée', url: 'https://cnaps.interieur.gouv.fr/Demarches-en-ligne/Vous-etes-un-particulier/Exercer-le-metier-d-agent-de-securite-privee' },
    { titre: 'CNAPS : référentiel de contrôle « Agent cynophile » (juillet 2024)', url: 'https://www.cnaps.interieur.gouv.fr/content/download/5418/44615/file/R%C3%A9f%C3%A9rentiel%20de%20contr%C3%B4le%20-%20Agent%20cynophile.pdf' },
    { titre: 'CNAPS : portail public de consultation des titres', url: 'https://espace-consultation.cnaps.interieur.gouv.fr/annuaire/app/annuaire-public' },
  ],

  faq: [
    {
      question: 'Quelles races de chiens sont utilisées pour la sécurité cynophile ?',
      answer: 'MTJ Sécurité Privée utilise principalement des bergers belges malinois et des bergers allemands, reconnus pour leurs qualités d\'obéissance, leur flair exceptionnel et leur endurance physique. Ces races sont les standards internationaux en matière de sécurité cynophile et de détection.'
    },
    {
      question: 'La sécurité cynophile est-elle adaptée aux événements publics ?',
      answer: 'Absolument. Nos chiens sont sociabilisés et entraînés pour travailler dans des environnements bruyants et très fréquentés. Ils assurent des missions de sécurité événementielle lors de concerts, festivals, salons et compétitions sportives de Bordeaux à Nice jusqu\'à Annecy.'
    },
    {
      question: 'Quelle zone géographique couvrez-vous pour les prestations cynophiles ?',
      answer: 'Notre unité cynophile est basée à Toulon et intervient de Bordeaux à Nice jusqu\'à Annecy : PACA (Marseille, Nice, Monaco, Cannes), Occitanie (Toulouse) et le grand sud. Nous proposons également des missions en grand déplacement sur demande partout en France.'
    }
  ],

  conclusion: `La sécurité cynophile est une solution de protection à haute valeur ajoutée. Les binômes maître-chien de MTJ Sécurité Privée apportent un niveau de dissuasion, de détection et de réactivité inégalé dans le secteur de la sécurité privée.\n\nQue ce soit pour la surveillance de vos sites, la sécurisation de vos événements ou des interventions ponctuelles, notre unité cynophile est à votre service. Demandez votre devis gratuit dès maintenant.`,

  relatedLinks: [
    { href: '/detection-explosifs-cynodex', label: 'Détection d\'explosifs CYNODEX' },
    { href: '/agent-securite-prevention', label: 'Agent de prévention et sécurité' },
    { href: '/securite-evenementielle', label: 'Sécurité événementielle' },
    { href: '/securite-privee-toulon', label: 'Sécurité privée à Toulon' },
    { href: '/securite-privee-nice-monaco', label: 'Sécurité privée Nice & Monaco' },
    { href: '/surveillance-chantier-site', label: 'Surveillance de chantiers' },
    { href: '/securite-privee-monaco', label: 'Sécurité cynophile à Monaco et alentours' },
    { href: '/securite-privee-cannes', label: 'Sécurité cynophile à Cannes' },
    { href: '/securite-privee-saint-tropez', label: 'Sécurité cynophile à Saint-Tropez' },
  ]
};

export default function CynophilePage() {
  return <SeoPageLayout data={data} />;
}
