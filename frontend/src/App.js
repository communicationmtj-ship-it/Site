import React, { useEffect, lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, useLocation } from "react-router-dom";
import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import About from "./components/About";
import Services from "./components/Services";
import Domains from "./components/Domains";
import Quote from "./components/Quote";
import Engagement from "./components/Engagement";
import Footer from "./components/Footer";
import HomeFaq from "./components/HomeFaq";
import FloatingCTA from "./components/FloatingCTA";
import TrackVisit from "./components/TrackVisit";
import CookieBanner from "./components/CookieBanner";
import { Toaster } from "./components/ui/sonner";
import "./App.css";
import { safeJsonLd } from "./utils/safeJsonLd";
import SeoHead from "./components/SeoHead";
import { companyInfo, postalAddressSchema } from "./data/mock";
import { PAGES_LOCALES, REGIONS } from "./data/perimetre";

// Pages chargées à la demande : le code de chaque page (et celui du tableau
// d'administration) n'est plus dans le JavaScript de l'accueil.
const Recrutement = lazy(() => import("./components/Recrutement"));
const ContactPage = lazy(() => import("./components/ContactPage"));
const Dashboard = lazy(() => import("./pages/Dashboard"));
const NotFoundPage = lazy(() => import("./pages/NotFoundPage"));
const MentionsLegalesPage = lazy(() => import("./pages/MentionsLegalesPage"));
const ConfidentialitePage = lazy(() => import("./pages/ConfidentialitePage"));
const AgentSecuritePage = lazy(() => import("./pages/seo/AgentSecuritePage"));
const CynophilePage = lazy(() => import("./pages/seo/CynophilePage"));
const CynodexPage = lazy(() => import("./pages/seo/CynodexPage"));
const SsiapPage = lazy(() => import("./pages/seo/SsiapPage"));
const EvenementielPage = lazy(() => import("./pages/seo/EvenementielPage"));
const SurveillanceChantierPage = lazy(() => import("./pages/seo/SurveillanceChantierPage"));
const ToulonPage = lazy(() => import("./pages/seo/ToulonPage"));
const ToulousePage = lazy(() => import("./pages/seo/ToulousePage"));
const NiceMonacoPage = lazy(() => import("./pages/seo/NiceMonacoPage"));
const SudFrancePage = lazy(() => import("./pages/seo/SudFrancePage"));
const SitesIndustrielsPage = lazy(() => import("./pages/seo/SitesIndustrielsPage"));
const ResidentielPage = lazy(() => import("./pages/seo/ResidentielPage"));
const ErpPage = lazy(() => import("./pages/seo/ErpPage"));
const ProtectionRapprocheePage = lazy(() => import("./pages/seo/ProtectionRapprocheePage"));
const GrandDeplacementPage = lazy(() => import("./pages/seo/GrandDeplacementPage"));
const BordeauxPage = lazy(() => import("./pages/seo/BordeauxPage"));
// Pages locales d'intervention (choix de Théo du 13/11/2026 : tout le secteur, sans adresse locale).
const MontpellierPage = lazy(() => import("./pages/seo/MontpellierPage"));
const NimesPage = lazy(() => import("./pages/seo/NimesPage"));
const PerpignanPage = lazy(() => import("./pages/seo/PerpignanPage"));
const MarseillePage = lazy(() => import("./pages/seo/MarseillePage"));
const AvignonPage = lazy(() => import("./pages/seo/AvignonPage"));
const LyonPage = lazy(() => import("./pages/seo/LyonPage"));
const GrenoblePage = lazy(() => import("./pages/seo/GrenoblePage"));
const AnnecyPage = lazy(() => import("./pages/seo/AnnecyPage"));
// Pages locales des secteurs Monaco, Cannes et Saint-Tropez (lot 1 du référencement, 21/12/2026).
const SecteurLocalPage = lazy(() => import("./pages/seo/SecteurLocalPage"));
// Pages « maître-chien » : nationale, par type de mission et par ville (lot 2 du référencement, 21/12/2026).
const MaitreChienPage = lazy(() => import("./pages/seo/MaitreChienPage"));

const homeSchema = [
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": "https://mtj-securite-privee.fr/#organization",
    "name": "MTJ Sécurité Privée",
    "url": "https://mtj-securite-privee.fr",
    "logo": "https://mtj-securite-privee.fr/images/logo-mtj.png",
    "description": "Entreprise de sécurité privée spécialisée en agents de sécurité, cynophile, CYNODEX et SSIAP, de Bordeaux à Nice jusqu'à Annecy ; protection rapprochée par MTJ Sécurité Rapprochée, société du groupe.",
    "telephone": companyInfo.phoneIntl,
    "email": companyInfo.email,
    "address": postalAddressSchema,
    // 13/11/2026 : le secteur du logiciel (data/perimetre.js), villes des pages locales et régions.
    "areaServed": [
      ...PAGES_LOCALES.flatMap((p) => p.ville.split(" et ").map((v) => ({ "@type": "City", "name": v }))),
      ...REGIONS.map((r) => ({ "@type": "AdministrativeArea", "name": r })),
      { "@type": "Country", "name": "France" }
    ],
    "sameAs": [companyInfo.instagramUrl],
    "hasOfferCatalog": {
      "@type": "OfferCatalog",
      "name": "Services de sécurité privée",
      "itemListElement": [
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Agent de prévention et sécurité", "url": "https://mtj-securite-privee.fr/agent-securite-prevention" }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Sécurité cynophile et maître-chien", "url": "https://mtj-securite-privee.fr/securite-cynophile-maitre-chien" }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "CYNODEX - Détection d'explosifs", "url": "https://mtj-securite-privee.fr/detection-explosifs-cynodex" }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "SSIAP - Sécurité incendie", "url": "https://mtj-securite-privee.fr/ssiap-securite-incendie" }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Protection rapprochée", "url": "https://mtj-securite-privee.fr/protection-rapprochee", "provider": { "@type": "Organization", "name": "MTJ Sécurité Rapprochée" } }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Sécurité événementielle", "url": "https://mtj-securite-privee.fr/securite-evenementielle" }},
        { "@type": "Offer", "itemOffered": { "@type": "Service", "name": "Surveillance de chantiers", "url": "https://mtj-securite-privee.fr/surveillance-chantier-site" }}
      ]
    }
  },
  {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    "@id": "https://mtj-securite-privee.fr/#localbusiness",
    "name": "MTJ Sécurité Privée",
    "image": "https://mtj-securite-privee.fr/images/logo-mtj.png",
    "telephone": companyInfo.phoneIntl,
    "email": companyInfo.email,
    "url": "https://mtj-securite-privee.fr",
    "address": postalAddressSchema,
    "geo": { "@type": "GeoCoordinates", "latitude": 43.1242, "longitude": 5.9280 },
    "priceRange": "$$",
    "openingHoursSpecification": { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59" }
  }
];

const HomePage = () => {
  return (
    <>
      <SeoHead
        // 15/11/2026 (Théo, formulaire 3/4 : titre de l'accueil non choisi) : le titre du site en ligne, tel quel.
        // Description : celle du site en ligne (Monaco compris : « Monaco delais: Garder les deux », Théo,
        // 15/11/2026) ; seule l'attribution de la protection rapprochée à MTJ Sécurité Rapprochée diffère.
        title="MTJ Sécurité Privée | Gardiennage et cynophile en France"
        description="MTJ Sécurité Privée : agents de sécurité, cynophile, CYNODEX, SSIAP ; protection rapprochée par MTJ Sécurité Rapprochée, société du groupe. Interventions à Toulon, Nice, Monaco, Toulouse et sur tout le territoire national. Devis gratuit."
        path="/"
      />
      <Navbar />
      <main id="contenu" tabIndex={-1}>
        <Hero />
        <About />
        <Services />
        <Domains />
        <Quote />
        <Engagement />
        <HomeFaq />
      </main>
      <Footer />
      <FloatingCTA />
      {homeSchema.map((schema, i) => (
        <script key={`schema-${schema['@type']}`} type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd(schema) }} />
      ))}
    </>
  );
};

// Le site se construit après le chargement : un lien vers /devis ou vers une ancre
// (#quote…) doit attendre que la section existe avant d'y descendre.
const ScrollToHash = () => {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    const target = pathname === "/devis" ? "quote" : decodeURIComponent(hash.replace("#", ""));
    if (!target) return undefined;
    let tries = 0;
    const timer = setInterval(() => {
      const el = document.getElementById(target);
      tries += 1;
      if (el) {
        el.scrollIntoView({ behavior: "smooth", block: "start" });
        clearInterval(timer);
      } else if (tries >= 50) {
        clearInterval(timer);
      }
    }, 100);
    return () => clearInterval(timer);
  }, [pathname, hash]);
  return null;
};

// Lien d'évitement : premier élément atteint au clavier, il mène au contenu principal.
const SkipLink = () => {
  const goToContent = (e) => {
    const main = document.querySelector("main");
    if (!main) return;
    e.preventDefault();
    if (!main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");
    main.focus();
    main.scrollIntoView({ block: "start" });
  };
  return (
    <a
      href="#contenu"
      onClick={goToContent}
      className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-[100] focus:bg-amber-400 focus:text-black focus:font-bold focus:px-4 focus:py-2"
    >
      Aller au contenu
    </a>
  );
};

const PageLoading = () => (
  <div className="min-h-screen bg-black" role="status" aria-label="Chargement de la page" />
);

// Contenu de l'application, sans son routeur (pré-rendu du 15/11/2026, choix de Théo « pré-rendu
// Google ») : le navigateur le place dans BrowserRouter (App, ci-dessous) ; la construction de l'image
// le rend dans StaticRouter, à l'adresse de chaque page publique (scripts/prerender.js). Même arbre,
// même HTML : React reprend la page pré-rendue sans la refaire.
export function AppContenu() {
  return (
    <>
        <SkipLink />
        <TrackVisit />
        <ScrollToHash />
        <Suspense fallback={<PageLoading />}>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/devis" element={<HomePage />} />
          <Route path="/recrutement" element={<Recrutement />} />
          <Route path="/contact" element={<ContactPage />} />
          <Route path="/mentions-legales" element={<MentionsLegalesPage />} />
          <Route path="/politique-de-confidentialite" element={<ConfidentialitePage />} />
          <Route path="/dashboard" element={<Dashboard />} />
          {/* SEO - Métiers */}
          <Route path="/agent-securite-prevention" element={<AgentSecuritePage />} />
          <Route path="/securite-cynophile-maitre-chien" element={<CynophilePage />} />
          <Route path="/detection-explosifs-cynodex" element={<CynodexPage />} />
          <Route path="/ssiap-securite-incendie" element={<SsiapPage />} />
          <Route path="/securite-evenementielle" element={<EvenementielPage />} />
          <Route path="/surveillance-chantier-site" element={<SurveillanceChantierPage />} />
          <Route path="/securite-sites-industriels-commerciaux" element={<SitesIndustrielsPage />} />
          <Route path="/securite-residentielle" element={<ResidentielPage />} />
          <Route path="/securite-erp-etablissements-public" element={<ErpPage />} />
          <Route path="/protection-rapprochee" element={<ProtectionRapprocheePage />} />
          <Route path="/grand-deplacement-securite-france" element={<GrandDeplacementPage />} />
          {/* SEO - Localisation (pages locales du secteur, data/perimetre.js) */}
          <Route path="/securite-privee-bordeaux" element={<BordeauxPage />} />
          <Route path="/securite-privee-toulon" element={<ToulonPage />} />
          <Route path="/securite-privee-toulouse" element={<ToulousePage />} />
          <Route path="/securite-privee-nice-monaco" element={<NiceMonacoPage />} />
          <Route path="/securite-privee-sud-france" element={<SudFrancePage />} />
          <Route path="/securite-privee-montpellier" element={<MontpellierPage />} />
          <Route path="/securite-privee-nimes" element={<NimesPage />} />
          <Route path="/securite-privee-perpignan" element={<PerpignanPage />} />
          <Route path="/securite-privee-marseille" element={<MarseillePage />} />
          <Route path="/securite-privee-avignon" element={<AvignonPage />} />
          <Route path="/securite-privee-lyon" element={<LyonPage />} />
          <Route path="/securite-privee-grenoble" element={<GrenoblePage />} />
          <Route path="/securite-privee-annecy" element={<AnnecyPage />} />
          {/* SEO - Secteurs Monaco, Cannes, Saint-Tropez (data/secteurs/*.json, pages/seo/secteurLocal.js) */}
          <Route path="/securite-privee-monaco" element={<SecteurLocalPage slug="/securite-privee-monaco" />} />
          <Route path="/securite-privee-menton" element={<SecteurLocalPage slug="/securite-privee-menton" />} />
          <Route path="/securite-privee-roquebrune-cap-martin" element={<SecteurLocalPage slug="/securite-privee-roquebrune-cap-martin" />} />
          <Route path="/securite-privee-beausoleil" element={<SecteurLocalPage slug="/securite-privee-beausoleil" />} />
          <Route path="/securite-privee-cap-d-ail" element={<SecteurLocalPage slug="/securite-privee-cap-d-ail" />} />
          <Route path="/securite-privee-eze" element={<SecteurLocalPage slug="/securite-privee-eze" />} />
          <Route path="/securite-privee-la-turbie" element={<SecteurLocalPage slug="/securite-privee-la-turbie" />} />
          <Route path="/securite-privee-beaulieu-sur-mer" element={<SecteurLocalPage slug="/securite-privee-beaulieu-sur-mer" />} />
          <Route path="/securite-privee-villefranche-sur-mer" element={<SecteurLocalPage slug="/securite-privee-villefranche-sur-mer" />} />
          <Route path="/securite-privee-saint-jean-cap-ferrat" element={<SecteurLocalPage slug="/securite-privee-saint-jean-cap-ferrat" />} />
          <Route path="/securite-privee-nice" element={<SecteurLocalPage slug="/securite-privee-nice" />} />
          <Route path="/securite-privee-carros" element={<SecteurLocalPage slug="/securite-privee-carros" />} />
          <Route path="/securite-privee-haut-pays-mentonnais" element={<SecteurLocalPage slug="/securite-privee-haut-pays-mentonnais" />} />
          <Route path="/securite-privee-vallee-des-paillons" element={<SecteurLocalPage slug="/securite-privee-vallee-des-paillons" />} />
          <Route path="/securite-privee-collines-nicoises" element={<SecteurLocalPage slug="/securite-privee-collines-nicoises" />} />
          <Route path="/securite-privee-cannes" element={<SecteurLocalPage slug="/securite-privee-cannes" />} />
          <Route path="/securite-privee-le-cannet" element={<SecteurLocalPage slug="/securite-privee-le-cannet" />} />
          <Route path="/securite-privee-vallauris-golfe-juan" element={<SecteurLocalPage slug="/securite-privee-vallauris-golfe-juan" />} />
          <Route path="/securite-privee-mougins" element={<SecteurLocalPage slug="/securite-privee-mougins" />} />
          <Route path="/securite-privee-mandelieu-la-napoule" element={<SecteurLocalPage slug="/securite-privee-mandelieu-la-napoule" />} />
          <Route path="/securite-privee-antibes-juan-les-pins" element={<SecteurLocalPage slug="/securite-privee-antibes-juan-les-pins" />} />
          <Route path="/securite-privee-valbonne-sophia-antipolis" element={<SecteurLocalPage slug="/securite-privee-valbonne-sophia-antipolis" />} />
          <Route path="/securite-privee-biot" element={<SecteurLocalPage slug="/securite-privee-biot" />} />
          <Route path="/securite-privee-villeneuve-loubet" element={<SecteurLocalPage slug="/securite-privee-villeneuve-loubet" />} />
          <Route path="/securite-privee-cagnes-sur-mer" element={<SecteurLocalPage slug="/securite-privee-cagnes-sur-mer" />} />
          <Route path="/securite-privee-grasse" element={<SecteurLocalPage slug="/securite-privee-grasse" />} />
          <Route path="/securite-privee-saint-laurent-du-var" element={<SecteurLocalPage slug="/securite-privee-saint-laurent-du-var" />} />
          <Route path="/securite-privee-esterel-siagne" element={<SecteurLocalPage slug="/securite-privee-esterel-siagne" />} />
          <Route path="/securite-privee-pays-de-grasse" element={<SecteurLocalPage slug="/securite-privee-pays-de-grasse" />} />
          <Route path="/securite-privee-pays-de-vence-vallee-du-loup" element={<SecteurLocalPage slug="/securite-privee-pays-de-vence-vallee-du-loup" />} />
          <Route path="/securite-privee-saint-tropez" element={<SecteurLocalPage slug="/securite-privee-saint-tropez" />} />
          <Route path="/securite-privee-sainte-maxime" element={<SecteurLocalPage slug="/securite-privee-sainte-maxime" />} />
          <Route path="/securite-privee-cogolin" element={<SecteurLocalPage slug="/securite-privee-cogolin" />} />
          <Route path="/securite-privee-grimaud-port-grimaud" element={<SecteurLocalPage slug="/securite-privee-grimaud-port-grimaud" />} />
          <Route path="/securite-privee-ramatuelle" element={<SecteurLocalPage slug="/securite-privee-ramatuelle" />} />
          <Route path="/securite-privee-la-croix-valmer" element={<SecteurLocalPage slug="/securite-privee-la-croix-valmer" />} />
          <Route path="/securite-privee-cavalaire-sur-mer" element={<SecteurLocalPage slug="/securite-privee-cavalaire-sur-mer" />} />
          <Route path="/securite-privee-roquebrune-sur-argens" element={<SecteurLocalPage slug="/securite-privee-roquebrune-sur-argens" />} />
          <Route path="/securite-privee-golfe-de-saint-tropez-arriere-pays" element={<SecteurLocalPage slug="/securite-privee-golfe-de-saint-tropez-arriere-pays" />} />
          <Route path="/securite-privee-frejus-saint-raphael" element={<SecteurLocalPage slug="/securite-privee-frejus-saint-raphael" />} />
          <Route path="/securite-privee-var" element={<SecteurLocalPage slug="/securite-privee-var" />} />
          <Route path="/maitre-chien-france" element={<MaitreChienPage slug="/maitre-chien-france" />} />
          <Route path="/maitre-chien-chantier" element={<MaitreChienPage slug="/maitre-chien-chantier" />} />
          <Route path="/maitre-chien-evenementiel" element={<MaitreChienPage slug="/maitre-chien-evenementiel" />} />
          <Route path="/maitre-chien-site-industriel" element={<MaitreChienPage slug="/maitre-chien-site-industriel" />} />
          <Route path="/maitre-chien-entrepot-logistique" element={<MaitreChienPage slug="/maitre-chien-entrepot-logistique" />} />
          <Route path="/maitre-chien-villa-residence" element={<MaitreChienPage slug="/maitre-chien-villa-residence" />} />
          <Route path="/maitre-chien-detection-explosifs" element={<MaitreChienPage slug="/maitre-chien-detection-explosifs" />} />
          <Route path="/maitre-chien-toulon" element={<MaitreChienPage slug="/maitre-chien-toulon" />} />
          <Route path="/maitre-chien-hyeres" element={<MaitreChienPage slug="/maitre-chien-hyeres" />} />
          <Route path="/maitre-chien-la-seyne-sur-mer" element={<MaitreChienPage slug="/maitre-chien-la-seyne-sur-mer" />} />
          <Route path="/maitre-chien-draguignan" element={<MaitreChienPage slug="/maitre-chien-draguignan" />} />
          <Route path="/maitre-chien-brignoles" element={<MaitreChienPage slug="/maitre-chien-brignoles" />} />
          <Route path="/maitre-chien-marseille" element={<MaitreChienPage slug="/maitre-chien-marseille" />} />
          <Route path="/maitre-chien-aix-en-provence" element={<MaitreChienPage slug="/maitre-chien-aix-en-provence" />} />
          <Route path="/maitre-chien-martigues-fos" element={<MaitreChienPage slug="/maitre-chien-martigues-fos" />} />
          <Route path="/maitre-chien-avignon" element={<MaitreChienPage slug="/maitre-chien-avignon" />} />
          <Route path="/maitre-chien-nimes" element={<MaitreChienPage slug="/maitre-chien-nimes" />} />
          <Route path="/maitre-chien-montpellier" element={<MaitreChienPage slug="/maitre-chien-montpellier" />} />
          <Route path="/maitre-chien-beziers" element={<MaitreChienPage slug="/maitre-chien-beziers" />} />
          <Route path="/maitre-chien-perpignan" element={<MaitreChienPage slug="/maitre-chien-perpignan" />} />
          <Route path="/maitre-chien-narbonne" element={<MaitreChienPage slug="/maitre-chien-narbonne" />} />
          <Route path="/maitre-chien-toulouse" element={<MaitreChienPage slug="/maitre-chien-toulouse" />} />
          <Route path="/maitre-chien-lyon" element={<MaitreChienPage slug="/maitre-chien-lyon" />} />
          <Route path="/maitre-chien-grenoble" element={<MaitreChienPage slug="/maitre-chien-grenoble" />} />
          <Route path="/maitre-chien-annecy" element={<MaitreChienPage slug="/maitre-chien-annecy" />} />
          <Route path="/maitre-chien-chambery" element={<MaitreChienPage slug="/maitre-chien-chambery" />} />
          <Route path="/maitre-chien-saint-etienne" element={<MaitreChienPage slug="/maitre-chien-saint-etienne" />} />
          <Route path="/maitre-chien-valence" element={<MaitreChienPage slug="/maitre-chien-valence" />} />
          <Route path="/maitre-chien-clermont-ferrand" element={<MaitreChienPage slug="/maitre-chien-clermont-ferrand" />} />
          <Route path="/maitre-chien-orleans" element={<MaitreChienPage slug="/maitre-chien-orleans" />} />
          <Route path="/maitre-chien-tours" element={<MaitreChienPage slug="/maitre-chien-tours" />} />
          <Route path="/maitre-chien-limoges" element={<MaitreChienPage slug="/maitre-chien-limoges" />} />
          <Route path="/maitre-chien-bordeaux" element={<MaitreChienPage slug="/maitre-chien-bordeaux" />} />
          <Route path="/maitre-chien-bayonne-biarritz" element={<MaitreChienPage slug="/maitre-chien-bayonne-biarritz" />} />
          <Route path="/maitre-chien-pau" element={<MaitreChienPage slug="/maitre-chien-pau" />} />
          <Route path="/maitre-chien-la-rochelle" element={<MaitreChienPage slug="/maitre-chien-la-rochelle" />} />
          <Route path="/maitre-chien-poitiers" element={<MaitreChienPage slug="/maitre-chien-poitiers" />} />
          <Route path="/maitre-chien-nantes" element={<MaitreChienPage slug="/maitre-chien-nantes" />} />
          <Route path="/maitre-chien-angers" element={<MaitreChienPage slug="/maitre-chien-angers" />} />
          <Route path="/maitre-chien-rennes" element={<MaitreChienPage slug="/maitre-chien-rennes" />} />
          <Route path="/maitre-chien-brest" element={<MaitreChienPage slug="/maitre-chien-brest" />} />
          <Route path="/maitre-chien-le-mans" element={<MaitreChienPage slug="/maitre-chien-le-mans" />} />
          <Route path="/maitre-chien-strasbourg" element={<MaitreChienPage slug="/maitre-chien-strasbourg" />} />
          <Route path="/maitre-chien-metz" element={<MaitreChienPage slug="/maitre-chien-metz" />} />
          <Route path="/maitre-chien-nancy" element={<MaitreChienPage slug="/maitre-chien-nancy" />} />
          <Route path="/maitre-chien-mulhouse" element={<MaitreChienPage slug="/maitre-chien-mulhouse" />} />
          <Route path="/maitre-chien-reims" element={<MaitreChienPage slug="/maitre-chien-reims" />} />
          <Route path="/maitre-chien-dijon" element={<MaitreChienPage slug="/maitre-chien-dijon" />} />
          <Route path="/maitre-chien-besancon" element={<MaitreChienPage slug="/maitre-chien-besancon" />} />
          <Route path="/maitre-chien-paris" element={<MaitreChienPage slug="/maitre-chien-paris" />} />
          <Route path="/maitre-chien-lille" element={<MaitreChienPage slug="/maitre-chien-lille" />} />
          <Route path="/maitre-chien-rouen" element={<MaitreChienPage slug="/maitre-chien-rouen" />} />
          <Route path="/maitre-chien-le-havre" element={<MaitreChienPage slug="/maitre-chien-le-havre" />} />
          <Route path="/maitre-chien-amiens" element={<MaitreChienPage slug="/maitre-chien-amiens" />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
        </Suspense>
        <CookieBanner />
        <Toaster />
    </>
  );
}

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <AppContenu />
      </BrowserRouter>
    </div>
  );
}

export default App;
