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
// 22/12/2026 (plan de 2 mois du référencement) : sécurité incendie à Toulon et dans le Var.
const SsiapToulonPage = lazy(() => import("./pages/seo/SsiapToulonPage"));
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
const GuidePage = lazy(() => import("./pages/seo/GuidePage"));
const TerritoirePage = lazy(() => import("./pages/seo/TerritoirePage"));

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
    "sameAs": [companyInfo.instagramUrl, companyInfo.googleProfileUrl],
    "hasMap": companyInfo.googleMapsUrl,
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
          <Route path="/securite-incendie-ssiap-toulon" element={<SsiapToulonPage />} />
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
          {/* Guides et pages métiers (n° 342, 22/12/2026) */}
          <Route path="/guide-choisir-societe-maitre-chien" element={<GuidePage slug="/guide-choisir-societe-maitre-chien" />} />
          <Route path="/reglementation-maitre-chien-securite-privee" element={<GuidePage slug="/reglementation-maitre-chien-securite-privee" />} />
          <Route path="/metiers-et-diplomes-securite-privee" element={<GuidePage slug="/metiers-et-diplomes-securite-privee" />} />
          <Route path="/devenir-maitre-chien-securite-privee" element={<GuidePage slug="/devenir-maitre-chien-securite-privee" />} />
          <Route path="/devenir-agent-de-securite" element={<GuidePage slug="/devenir-agent-de-securite" />} />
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
          <Route path="/securite-privee-region-auvergne-rhone-alpes" element={<TerritoirePage slug="/securite-privee-region-auvergne-rhone-alpes" />} />
          <Route path="/securite-privee-departement-ain" element={<TerritoirePage slug="/securite-privee-departement-ain" />} />
          <Route path="/securite-privee-departement-allier" element={<TerritoirePage slug="/securite-privee-departement-allier" />} />
          <Route path="/securite-privee-departement-ardeche" element={<TerritoirePage slug="/securite-privee-departement-ardeche" />} />
          <Route path="/securite-privee-departement-cantal" element={<TerritoirePage slug="/securite-privee-departement-cantal" />} />
          <Route path="/securite-privee-departement-drome" element={<TerritoirePage slug="/securite-privee-departement-drome" />} />
          <Route path="/securite-privee-departement-isere" element={<TerritoirePage slug="/securite-privee-departement-isere" />} />
          <Route path="/securite-privee-departement-loire" element={<TerritoirePage slug="/securite-privee-departement-loire" />} />
          <Route path="/securite-privee-departement-haute-loire" element={<TerritoirePage slug="/securite-privee-departement-haute-loire" />} />
          <Route path="/securite-privee-departement-puy-de-dome" element={<TerritoirePage slug="/securite-privee-departement-puy-de-dome" />} />
          <Route path="/securite-privee-departement-rhone" element={<TerritoirePage slug="/securite-privee-departement-rhone" />} />
          <Route path="/securite-privee-departement-savoie" element={<TerritoirePage slug="/securite-privee-departement-savoie" />} />
          <Route path="/securite-privee-departement-haute-savoie" element={<TerritoirePage slug="/securite-privee-departement-haute-savoie" />} />
          <Route path="/securite-privee-region-bourgogne-franche-comte" element={<TerritoirePage slug="/securite-privee-region-bourgogne-franche-comte" />} />
          <Route path="/securite-privee-departement-cote-d-or" element={<TerritoirePage slug="/securite-privee-departement-cote-d-or" />} />
          <Route path="/securite-privee-departement-doubs" element={<TerritoirePage slug="/securite-privee-departement-doubs" />} />
          <Route path="/securite-privee-departement-jura" element={<TerritoirePage slug="/securite-privee-departement-jura" />} />
          <Route path="/securite-privee-departement-nievre" element={<TerritoirePage slug="/securite-privee-departement-nievre" />} />
          <Route path="/securite-privee-departement-haute-saone" element={<TerritoirePage slug="/securite-privee-departement-haute-saone" />} />
          <Route path="/securite-privee-departement-saone-et-loire" element={<TerritoirePage slug="/securite-privee-departement-saone-et-loire" />} />
          <Route path="/securite-privee-departement-yonne" element={<TerritoirePage slug="/securite-privee-departement-yonne" />} />
          <Route path="/securite-privee-departement-territoire-de-belfort" element={<TerritoirePage slug="/securite-privee-departement-territoire-de-belfort" />} />
          <Route path="/securite-privee-region-bretagne" element={<TerritoirePage slug="/securite-privee-region-bretagne" />} />
          <Route path="/securite-privee-departement-cotes-d-armor" element={<TerritoirePage slug="/securite-privee-departement-cotes-d-armor" />} />
          <Route path="/securite-privee-departement-finistere" element={<TerritoirePage slug="/securite-privee-departement-finistere" />} />
          <Route path="/securite-privee-departement-ille-et-vilaine" element={<TerritoirePage slug="/securite-privee-departement-ille-et-vilaine" />} />
          <Route path="/securite-privee-departement-morbihan" element={<TerritoirePage slug="/securite-privee-departement-morbihan" />} />
          <Route path="/securite-privee-region-centre-val-de-loire" element={<TerritoirePage slug="/securite-privee-region-centre-val-de-loire" />} />
          <Route path="/securite-privee-departement-cher" element={<TerritoirePage slug="/securite-privee-departement-cher" />} />
          <Route path="/securite-privee-departement-eure-et-loir" element={<TerritoirePage slug="/securite-privee-departement-eure-et-loir" />} />
          <Route path="/securite-privee-departement-indre" element={<TerritoirePage slug="/securite-privee-departement-indre" />} />
          <Route path="/securite-privee-departement-indre-et-loire" element={<TerritoirePage slug="/securite-privee-departement-indre-et-loire" />} />
          <Route path="/securite-privee-departement-loir-et-cher" element={<TerritoirePage slug="/securite-privee-departement-loir-et-cher" />} />
          <Route path="/securite-privee-departement-loiret" element={<TerritoirePage slug="/securite-privee-departement-loiret" />} />
          <Route path="/securite-privee-region-corse" element={<TerritoirePage slug="/securite-privee-region-corse" />} />
          <Route path="/securite-privee-departement-corse-du-sud" element={<TerritoirePage slug="/securite-privee-departement-corse-du-sud" />} />
          <Route path="/securite-privee-departement-haute-corse" element={<TerritoirePage slug="/securite-privee-departement-haute-corse" />} />
          <Route path="/securite-privee-region-grand-est" element={<TerritoirePage slug="/securite-privee-region-grand-est" />} />
          <Route path="/securite-privee-departement-ardennes" element={<TerritoirePage slug="/securite-privee-departement-ardennes" />} />
          <Route path="/securite-privee-departement-aube" element={<TerritoirePage slug="/securite-privee-departement-aube" />} />
          <Route path="/securite-privee-departement-marne" element={<TerritoirePage slug="/securite-privee-departement-marne" />} />
          <Route path="/securite-privee-departement-haute-marne" element={<TerritoirePage slug="/securite-privee-departement-haute-marne" />} />
          <Route path="/securite-privee-departement-meurthe-et-moselle" element={<TerritoirePage slug="/securite-privee-departement-meurthe-et-moselle" />} />
          <Route path="/securite-privee-departement-meuse" element={<TerritoirePage slug="/securite-privee-departement-meuse" />} />
          <Route path="/securite-privee-departement-moselle" element={<TerritoirePage slug="/securite-privee-departement-moselle" />} />
          <Route path="/securite-privee-departement-bas-rhin" element={<TerritoirePage slug="/securite-privee-departement-bas-rhin" />} />
          <Route path="/securite-privee-departement-haut-rhin" element={<TerritoirePage slug="/securite-privee-departement-haut-rhin" />} />
          <Route path="/securite-privee-departement-vosges" element={<TerritoirePage slug="/securite-privee-departement-vosges" />} />
          <Route path="/securite-privee-strasbourg" element={<TerritoirePage slug="/securite-privee-strasbourg" />} />
          <Route path="/securite-privee-region-hauts-de-france" element={<TerritoirePage slug="/securite-privee-region-hauts-de-france" />} />
          <Route path="/securite-privee-departement-aisne" element={<TerritoirePage slug="/securite-privee-departement-aisne" />} />
          <Route path="/securite-privee-departement-nord" element={<TerritoirePage slug="/securite-privee-departement-nord" />} />
          <Route path="/securite-privee-departement-oise" element={<TerritoirePage slug="/securite-privee-departement-oise" />} />
          <Route path="/securite-privee-departement-pas-de-calais" element={<TerritoirePage slug="/securite-privee-departement-pas-de-calais" />} />
          <Route path="/securite-privee-departement-somme" element={<TerritoirePage slug="/securite-privee-departement-somme" />} />
          <Route path="/securite-privee-region-ile-de-france" element={<TerritoirePage slug="/securite-privee-region-ile-de-france" />} />
          <Route path="/securite-privee-departement-paris" element={<TerritoirePage slug="/securite-privee-departement-paris" />} />
          <Route path="/securite-privee-departement-seine-et-marne" element={<TerritoirePage slug="/securite-privee-departement-seine-et-marne" />} />
          <Route path="/securite-privee-departement-yvelines" element={<TerritoirePage slug="/securite-privee-departement-yvelines" />} />
          <Route path="/securite-privee-departement-essonne" element={<TerritoirePage slug="/securite-privee-departement-essonne" />} />
          <Route path="/securite-privee-departement-hauts-de-seine" element={<TerritoirePage slug="/securite-privee-departement-hauts-de-seine" />} />
          <Route path="/securite-privee-departement-seine-saint-denis" element={<TerritoirePage slug="/securite-privee-departement-seine-saint-denis" />} />
          <Route path="/securite-privee-departement-val-de-marne" element={<TerritoirePage slug="/securite-privee-departement-val-de-marne" />} />
          <Route path="/securite-privee-departement-val-d-oise" element={<TerritoirePage slug="/securite-privee-departement-val-d-oise" />} />
          <Route path="/securite-privee-region-normandie" element={<TerritoirePage slug="/securite-privee-region-normandie" />} />
          <Route path="/securite-privee-departement-calvados" element={<TerritoirePage slug="/securite-privee-departement-calvados" />} />
          <Route path="/securite-privee-departement-eure" element={<TerritoirePage slug="/securite-privee-departement-eure" />} />
          <Route path="/securite-privee-departement-manche" element={<TerritoirePage slug="/securite-privee-departement-manche" />} />
          <Route path="/securite-privee-departement-orne" element={<TerritoirePage slug="/securite-privee-departement-orne" />} />
          <Route path="/securite-privee-departement-seine-maritime" element={<TerritoirePage slug="/securite-privee-departement-seine-maritime" />} />
          <Route path="/securite-privee-region-nouvelle-aquitaine" element={<TerritoirePage slug="/securite-privee-region-nouvelle-aquitaine" />} />
          <Route path="/securite-privee-departement-charente" element={<TerritoirePage slug="/securite-privee-departement-charente" />} />
          <Route path="/securite-privee-departement-charente-maritime" element={<TerritoirePage slug="/securite-privee-departement-charente-maritime" />} />
          <Route path="/securite-privee-departement-correze" element={<TerritoirePage slug="/securite-privee-departement-correze" />} />
          <Route path="/securite-privee-departement-creuse" element={<TerritoirePage slug="/securite-privee-departement-creuse" />} />
          <Route path="/securite-privee-departement-dordogne" element={<TerritoirePage slug="/securite-privee-departement-dordogne" />} />
          <Route path="/securite-privee-departement-gironde" element={<TerritoirePage slug="/securite-privee-departement-gironde" />} />
          <Route path="/securite-privee-departement-landes" element={<TerritoirePage slug="/securite-privee-departement-landes" />} />
          <Route path="/securite-privee-departement-lot-et-garonne" element={<TerritoirePage slug="/securite-privee-departement-lot-et-garonne" />} />
          <Route path="/securite-privee-departement-pyrenees-atlantiques" element={<TerritoirePage slug="/securite-privee-departement-pyrenees-atlantiques" />} />
          <Route path="/securite-privee-departement-deux-sevres" element={<TerritoirePage slug="/securite-privee-departement-deux-sevres" />} />
          <Route path="/securite-privee-departement-vienne" element={<TerritoirePage slug="/securite-privee-departement-vienne" />} />
          <Route path="/securite-privee-departement-haute-vienne" element={<TerritoirePage slug="/securite-privee-departement-haute-vienne" />} />
          <Route path="/securite-privee-region-occitanie" element={<TerritoirePage slug="/securite-privee-region-occitanie" />} />
          <Route path="/securite-privee-departement-ariege" element={<TerritoirePage slug="/securite-privee-departement-ariege" />} />
          <Route path="/securite-privee-departement-aude" element={<TerritoirePage slug="/securite-privee-departement-aude" />} />
          <Route path="/securite-privee-departement-aveyron" element={<TerritoirePage slug="/securite-privee-departement-aveyron" />} />
          <Route path="/securite-privee-departement-gard" element={<TerritoirePage slug="/securite-privee-departement-gard" />} />
          <Route path="/securite-privee-departement-haute-garonne" element={<TerritoirePage slug="/securite-privee-departement-haute-garonne" />} />
          <Route path="/securite-privee-departement-gers" element={<TerritoirePage slug="/securite-privee-departement-gers" />} />
          <Route path="/securite-privee-departement-herault" element={<TerritoirePage slug="/securite-privee-departement-herault" />} />
          <Route path="/securite-privee-departement-lot" element={<TerritoirePage slug="/securite-privee-departement-lot" />} />
          <Route path="/securite-privee-departement-lozere" element={<TerritoirePage slug="/securite-privee-departement-lozere" />} />
          <Route path="/securite-privee-departement-hautes-pyrenees" element={<TerritoirePage slug="/securite-privee-departement-hautes-pyrenees" />} />
          <Route path="/securite-privee-departement-pyrenees-orientales" element={<TerritoirePage slug="/securite-privee-departement-pyrenees-orientales" />} />
          <Route path="/securite-privee-departement-tarn" element={<TerritoirePage slug="/securite-privee-departement-tarn" />} />
          <Route path="/securite-privee-departement-tarn-et-garonne" element={<TerritoirePage slug="/securite-privee-departement-tarn-et-garonne" />} />
          <Route path="/securite-privee-region-pays-de-la-loire" element={<TerritoirePage slug="/securite-privee-region-pays-de-la-loire" />} />
          <Route path="/securite-privee-departement-loire-atlantique" element={<TerritoirePage slug="/securite-privee-departement-loire-atlantique" />} />
          <Route path="/securite-privee-departement-maine-et-loire" element={<TerritoirePage slug="/securite-privee-departement-maine-et-loire" />} />
          <Route path="/securite-privee-departement-mayenne" element={<TerritoirePage slug="/securite-privee-departement-mayenne" />} />
          <Route path="/securite-privee-departement-sarthe" element={<TerritoirePage slug="/securite-privee-departement-sarthe" />} />
          <Route path="/securite-privee-departement-vendee" element={<TerritoirePage slug="/securite-privee-departement-vendee" />} />
          <Route path="/securite-privee-nantes" element={<TerritoirePage slug="/securite-privee-nantes" />} />
          <Route path="/securite-privee-region-provence-alpes-cote-d-azur" element={<TerritoirePage slug="/securite-privee-region-provence-alpes-cote-d-azur" />} />
          <Route path="/securite-privee-departement-alpes-de-haute-provence" element={<TerritoirePage slug="/securite-privee-departement-alpes-de-haute-provence" />} />
          <Route path="/securite-privee-departement-hautes-alpes" element={<TerritoirePage slug="/securite-privee-departement-hautes-alpes" />} />
          <Route path="/securite-privee-departement-alpes-maritimes" element={<TerritoirePage slug="/securite-privee-departement-alpes-maritimes" />} />
          <Route path="/securite-privee-departement-bouches-du-rhone" element={<TerritoirePage slug="/securite-privee-departement-bouches-du-rhone" />} />
          <Route path="/securite-privee-departement-vaucluse" element={<TerritoirePage slug="/securite-privee-departement-vaucluse" />} />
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
