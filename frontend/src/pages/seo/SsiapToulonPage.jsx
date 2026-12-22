import React from 'react';
import SeoPageLayout from './SeoPageLayout';

// 22/12/2026 (plan de 2 mois du référencement, demande du pilote : « pages manquantes pour la sécurité
// incendie ») : sur « société sécurité incendie SSIAP Toulon », MTJ est absente des 10 premiers résultats de
// Google (relevé du 22/12/2026), alors que des sociétés concurrentes ont une page Toulon consacrée au SSIAP.
// Une seule page, celle du siège ; pas de page par ville. Règles : chaque règle vient d'une source officielle
// lue le 22/12/2026 (relevé releve_officiel_metiers_securite_22_12.md), citée dans « Sources officielles » ;
// aucun client, aucun chiffre d'effectif, aucun délai, aucune promesse ; seul numéro : celui de la permanence
// (affiché par la mise en page) ; MTJ n'est pas un organisme de formation.
const data = {
  slug: '/securite-incendie-ssiap-toulon',
  themeColor: '#B00B0B',
  metaTitle: 'Sécurité incendie SSIAP à Toulon (Var) | MTJ Sécurité Privée',
  metaDescription: 'Agents de sécurité incendie SSIAP 1, 2 et 3 à Toulon et dans tout le Var : établissements recevant du public, immeubles de grande hauteur, événements. Devis gratuit.',
  breadcrumbParent: { label: 'SSIAP — Sécurité incendie', href: '/ssiap-securite-incendie' },
  breadcrumbCurrent: 'Toulon et Var',
  areaServed: 'Toulon et le Var (83)',

  h1: 'Sécurité incendie SSIAP à Toulon et dans le Var',
  introduction: `Vous exploitez à Toulon ou dans le Var un établissement recevant du public, un immeuble de grande hauteur ou un lieu qui accueille un événement, et vous devez tenir un service de sécurité incendie ? MTJ Sécurité Privée, dont le siège est au 31 rue Chevalier Paul à Toulon, met à votre disposition des agents de sécurité incendie et d'assistance à personnes (SSIAP) de niveau 1, 2 ou 3, selon ce qu'impose votre établissement.\n\nCette page résume ce que dit la réglementation, ce que nous vous demandons pour bâtir un devis, et la manière dont la sécurité incendie s'articule avec le gardiennage sur un même site.`,

  sections: [
    {
      h2: 'Ce que fait un service de sécurité incendie',
      intro: 'Le service de sécurité incendie d\'un établissement recevant du public ou d\'un immeuble de grande hauteur est défini par l\'arrêté du 2 mai 2005, qui fixe ses missions, son emploi et la qualification de son personnel.',
      subsections: [
        {
          h3: 'Trois niveaux, trois rôles',
          content: 'L\'agent SSIAP 1 assure la prévention et la première intervention ; le chef d\'équipe SSIAP 2 encadre les agents ; le chef de service SSIAP 3 dirige le service de sécurité incendie. Le niveau demandé, et le nombre de personnes présentes, dépendent du type et de la catégorie de votre établissement.'
        },
        {
          h3: 'Des qualifications délivrées au nom de l\'État',
          content: 'Les qualifications SSIAP 1, 2 et 3 sont délivrées au nom du ministère de l\'Intérieur. À partir du 1er janvier 2027, elles sont enregistrées au répertoire spécifique de France compétences sous de nouveaux numéros : RS7845 pour le SSIAP 1, RS7847 pour le SSIAP 2 et RS7850 pour le SSIAP 3. Chaque agent suit un recyclage en sécurité incendie tous les trois ans, et met à jour son secourisme tous les deux ans.',
          list: ['SSIAP 1 : agent de sécurité incendie', 'SSIAP 2 : chef d\'équipe de sécurité incendie', 'SSIAP 3 : chef de service de sécurité incendie']
        }
      ]
    },
    {
      h2: 'Sécurité incendie et gardiennage : deux postes distincts',
      intro: 'Beaucoup d\'établissements du Var ont besoin des deux à la fois : un service de sécurité incendie et une surveillance contre l\'intrusion ou la malveillance.',
      subsections: [
        {
          h3: 'Ce que rappelle le CNAPS',
          content: 'Pour le Conseil national des activités privées de sécurité (CNAPS), les activités des services de sécurité incendie et d\'assistance à personne (SSIAP) ne sont pas des activités de surveillance humaine ou de gardiennage, sans être pour autant incompatibles avec elles. Il précise aussi que l\'effectif de sécurité incendie imposé dans certains établissements ne peut pas remplacer, au poste de sécurité, l\'agent autorisé à exercer la surveillance.'
        },
        {
          h3: 'Un seul interlocuteur à Toulon',
          content: 'MTJ Sécurité Privée est titulaire d\'une autorisation d\'exercer délivrée par le CNAPS. Nous pouvons donc vous proposer, sur un même site et dans un même planning, des agents SSIAP pour la sécurité incendie et des agents de sécurité pour le gardiennage, avec des maîtres-chiens si votre site s\'y prête, chacun à son poste et avec la qualification qui lui revient.'
        }
      ]
    },
    {
      h2: 'Où nous intervenons dans le Var',
      intro: 'Depuis notre siège de Toulon, nous intervenons dans toute l\'aire toulonnaise et dans l\'ensemble du département.',
      subsections: [
        {
          h3: 'Les lieux concernés',
          content: 'Établissements recevant du public (commerces, hôtels, salles de spectacle, lieux de culte, établissements de santé), immeubles de grande hauteur, et manifestations temporaires qui demandent un dispositif de sécurité incendie le temps de l\'événement, notamment pendant la saison estivale sur le littoral varois.',
          list: ['Toulon, La Seyne-sur-Mer, Six-Fours-les-Plages, La Valette-du-Var', 'Hyères et la presqu\'île de Giens', 'Fréjus, Saint-Raphaël et le golfe de Saint-Tropez', 'Draguignan, Brignoles et le centre Var']
        },
        {
          h3: 'Ce qu\'il nous faut pour vous répondre',
          content: 'Le type et la catégorie de votre établissement, les horaires d\'ouverture au public, le dernier procès-verbal de la commission de sécurité si vous l\'avez, et, pour un événement, la jauge attendue et le plan des lieux. Avec ces éléments, nous vous adressons un devis gratuit et détaillé, poste par poste.'
        }
      ]
    }
  ],

  verifie: '22/12/2026',
  sources: [
    { titre: 'France compétences : SSIAP 1, fiche RS7845 (active à partir du 1er janvier 2027)', url: 'https://www.francecompetences.fr/recherche/rs/7845/' },
    { titre: 'France compétences : SSIAP 2, fiche RS7847', url: 'https://www.francecompetences.fr/recherche/rs/7847/' },
    { titre: 'France compétences : SSIAP 3, fiche RS7850', url: 'https://www.francecompetences.fr/recherche/rs/7850/' },
    { titre: 'CNAPS : référentiel de contrôle « Surveillance humaine et gardiennage » (15/09/2026)', url: 'https://cnaps.interieur.gouv.fr/contenu/telechargement/6263/50804/file/R%C3%A9f%C3%A9rentiel%20de%20contr%C3%B4le%20-%20Surveillance%20humaine%20et%20gardiennage.pdf' },
  ],

  faq: [
    {
      question: 'Mon établissement de Toulon doit-il avoir un service de sécurité incendie ?',
      answer: 'Cela dépend du type et de la catégorie de l\'établissement, tels que les fixe le règlement de sécurité qui s\'y applique. L\'arrêté du 2 mai 2005 définit ensuite les missions et la qualification du personnel. Donnez-nous le type et la catégorie de votre établissement : nous vous indiquons les postes à tenir et vous adressons un devis.'
    },
    {
      question: 'Un agent SSIAP peut-il aussi faire le gardiennage du site ?',
      answer: 'Ce sont deux activités différentes. Le CNAPS rappelle que l\'effectif de sécurité incendie imposé dans certains établissements ne remplace pas, au poste de sécurité, l\'agent autorisé à exercer la surveillance. Nous organisons les deux postes séparément, chacun avec la qualification qui lui revient.'
    },
    {
      question: 'Que change le 1er janvier 2027 pour les qualifications SSIAP ?',
      answer: 'Les qualifications SSIAP 1, 2 et 3 sont enregistrées sous de nouveaux numéros au répertoire spécifique de France compétences : RS7845, RS7847 et RS7850, qui remplacent RS5641, RS5642 et RS5643. Le recyclage en sécurité incendie reste triennal.'
    },
    {
      question: 'Intervenez-vous en dehors de Toulon ?',
      answer: 'Oui, dans tout le Var et en Provence-Alpes-Côte d\'Azur, et partout en France pour la sécurité des événements. Pour un dispositif ponctuel, prévenez-nous le plus tôt possible afin que nous puissions planifier les agents qualifiés.'
    }
  ],

  conclusion: `Pour un établissement ou un événement à Toulon et dans le Var, MTJ Sécurité Privée vous propose des agents SSIAP du niveau qu'impose votre réglementation, et peut y associer le gardiennage et la sécurité cynophile sur le même site. Contactez-nous pour un devis gratuit.`,

  relatedLinks: [
    { href: '/ssiap-securite-incendie', label: 'SSIAP — Sécurité incendie' },
    { href: '/securite-privee-toulon', label: 'Sécurité privée à Toulon' },
    { href: '/securite-privee-var', label: 'Sécurité privée dans le Var' },
    { href: '/securite-erp-etablissements-public', label: 'Sécurité des établissements recevant du public' },
    { href: '/securite-evenementielle', label: 'Sécurité événementielle' },
    { href: '/agent-securite-prevention', label: 'Agent de prévention et sécurité' },
    { href: '/maitre-chien-toulon', label: 'Maître-chien à Toulon' },
    { href: '/metiers-et-diplomes-securite-privee', label: 'Métiers et diplômes de la sécurité privée' },
  ]
};

export default function SsiapToulonPage() {
  return <SeoPageLayout data={data} />;
}
