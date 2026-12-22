import React, { useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ChevronRight, Phone, Mail, MapPin } from 'lucide-react';
import Navbar from '../../components/Navbar';
import Footer from '../../components/Footer';
import SeoHead from '../../components/SeoHead';
import FloatingCTA from '../../components/FloatingCTA';
import { safeJsonLd } from '../../utils/safeJsonLd';
import { companyInfo, cnapsCompanies } from '../../data/mock';
import { ZONE_DESSERVIE } from '../../data/perimetre';
import { liensMaitreChien } from './liensMaitreChien';
import { liensGuides } from './liensGuides';

const DEFAULT = '#AC8631';

// Société qui signe la page dans les données lues par Google (invisible à l'écran) : par défaut MTJ
// Sécurité Privée (siège à Toulon) ; une page peut fournir data.societe pour une autre société du groupe.
// 15/11/2026 (règle de Théo : « soit tu met pas soit tu laisse ce qui etait ») : l'encadré « Demandez votre
// devis gratuit » affiche le texte du site en ligne, avec l'adresse contact@ (13/11/2026, « Site email: A
// contact OVH ») ; l'encadré n'ajoute aucune mention CNAPS (comme en ligne).
const SOCIETE_DEFAUT = {
  nom: 'MTJ Sécurité Privée',
  mention: null,
  autorisation: cnapsCompanies.privee.authorization,
  activite: cnapsCompanies.privee.activity,
  ville: companyInfo.city,
  adresse: companyInfo.address,
};

const SeoPageLayout = ({ data }) => {
  const navigate = useNavigate();
  const c = data.themeColor || DEFAULT;
  const societe = { ...SOCIETE_DEFAUT, ...(data.societe || {}) };
  const estSocieteDefaut = !data.societe;
  // Pages associées propres à la page, puis liens vers les pages maître-chien (lot 2, 21/12/2026), sans doublon.
  // Puis liens vers les guides et les pages métiers (n° 342, 22/12/2026).
  const liensAssocies = [...(data.relatedLinks || []), ...liensMaitreChien(data.slug), ...liensGuides(data.slug)]
    .filter((lien, i, tous) => tous.findIndex((l) => l.href === lien.href) === i);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [data]);

  return (
    <>
      <SeoHead title={data.metaTitle} description={data.metaDescription} path={data.slug} />
      <Navbar />
      <main id="contenu" tabIndex={-1} className="bg-black min-h-screen pt-20">
        {/* Breadcrumb */}
        <nav className="container mx-auto px-4 lg:px-8 py-4" aria-label="Fil d'Ariane" data-testid="seo-breadcrumb">
          <ol className="flex items-center text-sm text-gray-500 flex-wrap gap-1">
            <li><Link to="/" className="hover:text-amber-400 transition-colors">Accueil</Link></li>
            <li><ChevronRight size={14} /></li>
            {data.breadcrumbParent && (
              <>
                <li><Link to={data.breadcrumbParent.href} className="hover:text-amber-400 transition-colors">{data.breadcrumbParent.label}</Link></li>
                <li><ChevronRight size={14} /></li>
              </>
            )}
            <li style={{ color: c }}>{data.breadcrumbCurrent}</li>
          </ol>
        </nav>

        {/* Hero / H1 + Introduction */}
        <header className="container mx-auto px-4 lg:px-8 py-8 lg:py-14">
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-wider uppercase leading-tight" style={{ color: c }} data-testid="seo-h1">
            {data.h1}
          </h1>
          <div className="w-20 h-1 mt-4 mb-6" style={{ backgroundColor: c }}></div>
          <p className="text-gray-300 text-base lg:text-lg max-w-4xl leading-relaxed whitespace-pre-line">
            {data.introduction}
          </p>
        </header>

        {/* Content Sections */}
        <div className="container mx-auto px-4 lg:px-8 space-y-12 pb-8">
          {data.sections.map((section, i) => (
            <section key={`section-${section.h2.substring(0, 20)}`} className="bg-neutral-900 border p-6 lg:p-10" style={{ borderColor: `${c}1a` }}>
              <h2 className="text-xl md:text-2xl font-bold uppercase tracking-wide mb-6" style={{ color: c }} data-testid={`seo-h2-${i}`}>
                {section.h2}
              </h2>
              {section.intro && (
                <p className="text-gray-300 leading-relaxed mb-6">{section.intro}</p>
              )}
              <div className="space-y-6">
                {section.subsections.map((sub, j) => (
                  <div key={j} className="pl-4 border-l-2" style={{ borderColor: `${c}44` }}>
                    <h3 className="text-lg font-semibold text-white mb-2">{sub.h3}</h3>
                    {/* Une sous-partie dont toutes les phrases ont été retirées (15/11/2026 : « soit tu met pas soit
                        tu laisse ce qui etait ») garde son titre et sa liste, sans paragraphe vide. */}
                    {sub.content && <p className="text-gray-400 leading-relaxed">{sub.content}</p>}
                    {sub.list && (
                      <ul className="mt-3 space-y-1">
                        {sub.list.map((item, k) => (
                          <li key={k} className="text-gray-400 text-sm flex items-start gap-2">
                            <span className="mt-0.5" style={{ color: c }}>&#10003;</span>
                            <span>{item}</span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                ))}
              </div>
            </section>
          ))}

          {/* FAQ Section */}
          {data.faq && (
            <section className="bg-neutral-900 border p-6 lg:p-10" style={{ borderColor: `${c}1a` }} data-testid="seo-faq">
              <h2 className="text-xl md:text-2xl font-bold uppercase tracking-wide mb-6" style={{ color: c }}>
                Questions fréquentes
              </h2>
              <div className="space-y-6">
                {data.faq.map((item, i) => (
                  <div key={`faq-${item.question.substring(0, 20)}`} className="pl-4 border-l-2" style={{ borderColor: `${c}44` }}>
                    <h3 className="text-lg font-semibold text-white mb-2">{item.question}</h3>
                    <p className="text-gray-400 leading-relaxed">{item.answer}</p>
                  </div>
                ))}
              </div>
              <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd({
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": data.faq.map(item => ({
                  "@type": "Question",
                  "name": item.question,
                  "acceptedAnswer": { "@type": "Answer", "text": item.answer }
                }))
              })}} />
            </section>
          )}

          {/* Conclusion */}
          <section className="bg-neutral-900 border p-6 lg:p-10" style={{ borderColor: `${c}1a` }}>
            <p className="text-gray-300 leading-relaxed text-base lg:text-lg whitespace-pre-line">{data.conclusion}</p>
          </section>

          {/* Sources officielles (pages guides et métiers, n° 342, 22/12/2026) : chaque règle citée a été lue
              sur un texte officiel, à la date indiquée. */}
          {data.sources && data.sources.length > 0 && (
            <section className="bg-neutral-900 border p-6 lg:p-10" style={{ borderColor: `${c}1a` }} data-testid="seo-sources">
              <h2 className="text-xl md:text-2xl font-bold uppercase tracking-wide mb-4" style={{ color: c }}>
                Sources officielles
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">
                Les règles citées sur cette page ont été lues dans les textes ci-dessous, vérifiés le {data.verifie}. Ces textes peuvent changer : seule leur version en vigueur fait foi.
              </p>
              <ul className="space-y-2">
                {data.sources.map((src) => (
                  <li key={src.url} className="text-sm">
                    <a href={src.url} target="_blank" rel="noopener noreferrer" className="underline underline-offset-4 hover:opacity-80" style={{ color: c }}>
                      {src.titre}
                    </a>
                  </li>
                ))}
              </ul>
            </section>
          )}

          {/* CTA : le devis par défaut ; une page métier mène à la page recrutement (data.cta). */}
          <div className="bg-black border-2 p-8 text-center" style={{ borderColor: `${c}44` }}>
            <h2 className="text-2xl font-black uppercase tracking-wider mb-4" style={{ color: c }}>
              {data.cta ? data.cta.titre : 'Demandez votre devis gratuit'}
            </h2>
            <p className="text-gray-400 mb-6 max-w-2xl mx-auto">
              {data.cta ? data.cta.texte : 'Contactez MTJ Sécurité Privée pour obtenir un devis personnalisé adapté à vos besoins en sécurité.'}
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <button
                onClick={() => navigate(data.cta ? data.cta.href : '/devis')}
                className="text-black font-bold px-8 py-3 uppercase tracking-wider transition-opacity hover:opacity-90"
                style={{ backgroundColor: c }}
                data-testid={data.cta ? 'seo-cta-page' : 'seo-cta-devis'}
              >
                {data.cta ? data.cta.bouton : 'Demander un devis'}
              </button>
              <a href="tel:0760738206" className="flex items-center gap-2 font-semibold transition-opacity hover:opacity-80" style={{ color: c }}>
                <Phone size={18} /> 07 60 73 82 06
              </a>
            </div>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mt-4 text-gray-500 text-sm">
              <span className="flex items-center gap-1"><Mail size={14} /> {companyInfo.email}</span>
              <span className="flex items-center gap-1"><MapPin size={14} /> {companyInfo.address}</span>
            </div>
            {/* Avis Google réels (fiche de Toulon) : liens seulement, jamais de note ni d'étoiles écrites ici. */}
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mt-6 text-sm">
              <a href={companyInfo.googleProfileUrl} target="_blank" rel="noopener noreferrer" className="font-semibold underline underline-offset-4 hover:opacity-80" style={{ color: c }} data-testid="seo-avis-google-lire">
                Lire nos avis Google
              </a>
              <a href={companyInfo.googleReviewUrl} target="_blank" rel="noopener noreferrer" className="font-semibold underline underline-offset-4 text-gray-300 hover:opacity-80" data-testid="seo-avis-google-laisser">
                Laisser un avis
              </a>
            </div>
          </div>

          {/* Internal Links */}
          {liensAssocies.length > 0 && (
            <nav className="py-6" aria-label="Pages associées">
              <h2 className="text-lg font-bold text-white mb-4">Pages associées</h2>
              <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3">
                {liensAssocies.map((link) => (
                  <Link key={`rel-${link.href}`} to={link.href} className="bg-neutral-900 border p-4 transition-all group" style={{ borderColor: '#AC86311a' }}
                    onMouseEnter={(e) => { e.currentTarget.style.borderColor = '#AC863166'; }}
                    onMouseLeave={(e) => { e.currentTarget.style.borderColor = '#AC86311a'; }}
                  >
                    <span className="font-semibold text-sm" style={{ color: '#AC8631' }}>{link.label}</span>
                  </Link>
                ))}
              </div>
            </nav>
          )}
        </div>

        {/* BreadcrumbList Schema */}
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd({
          "@context": "https://schema.org",
          "@type": "BreadcrumbList",
          "itemListElement": [
            { "@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://mtj-securite-privee.fr/" },
            ...(data.breadcrumbParent ? [{ "@type": "ListItem", "position": 2, "name": data.breadcrumbParent.label, "item": `https://mtj-securite-privee.fr${data.breadcrumbParent.href}` }] : []),
            { "@type": "ListItem", "position": data.breadcrumbParent ? 3 : 2, "name": data.breadcrumbCurrent, "item": `https://mtj-securite-privee.fr${data.slug}` }
          ]
        })}} />
        {/* LocalBusiness Schema.org : seulement pour une société du groupe.
            22/12/2026 (référencement, plan de 2 mois) : pour MTJ Sécurité Privée, l'établissement est déjà décrit
            une seule fois, à Toulon, dans index.html (présent sur toutes les pages). Le second bloc, qui portait le
            même identifiant avec la description de la page (« MTJ Sécurité Privée à Nîmes… »), a fait écrire à
            l'IA de Google « basée à Nîmes » (relevé du 22/12/2026). La zone desservie reste dans le bloc Service. */}
        {!estSocieteDefaut ? (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd({
          "@context": "https://schema.org",
          "@type": "LocalBusiness",
          "name": societe.nom,
          "description": data.metaDescription,
          "url": `https://mtj-securite-privee.fr${data.slug}`,
          "telephone": companyInfo.phoneIntl,
          "email": companyInfo.email,
          "address":
            // 15/11/2026 (relecture, site-17) : aucune ville déclarée à Google pour une société du groupe
            // tant que son Kbis n'est pas lu ; le pays seul.
            (societe.ville
              ? { "@type": "PostalAddress", "addressLocality": societe.ville, "addressCountry": "FR" }
              : { "@type": "PostalAddress", "addressCountry": "FR" }),
          "areaServed": data.areaServed || ZONE_DESSERVIE,
          "priceRange": "$$",
          "openingHoursSpecification": { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], "opens": "00:00", "closes": "23:59" }
        })}} />
        ) : null}
        {/* Une page guide est un article (auteur et éditeur : MTJ Sécurité Privée), pas une prestation. */}
        {data.article ? (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd({
          "@context": "https://schema.org",
          "@type": "Article",
          "@id": `https://mtj-securite-privee.fr${data.slug}#article`,
          "headline": data.h1,
          "description": data.metaDescription,
          "inLanguage": "fr-FR",
          "url": `https://mtj-securite-privee.fr${data.slug}`,
          "mainEntityOfPage": `https://mtj-securite-privee.fr${data.slug}`,
          "datePublished": data.article.datePublished,
          "dateModified": data.article.dateModified,
          "author": { "@type": "Organization", "@id": "https://mtj-securite-privee.fr/#organization", "name": "MTJ Sécurité Privée", "url": "https://mtj-securite-privee.fr" },
          "publisher": { "@type": "Organization", "@id": "https://mtj-securite-privee.fr/#organization", "name": "MTJ Sécurité Privée", "url": "https://mtj-securite-privee.fr" },
          "citation": (data.sources || []).map((src) => src.url)
        })}} />
        ) : (
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: safeJsonLd({
          "@context": "https://schema.org",
          "@type": "Service",
          "@id": `https://mtj-securite-privee.fr${data.slug}#service`,
          "name": data.h1,
          "description": data.metaDescription,
          "url": `https://mtj-securite-privee.fr${data.slug}`,
          "provider": { "@type": "Organization", ...(estSocieteDefaut ? { "@id": "https://mtj-securite-privee.fr/#organization" } : {}), "name": societe.nom, "url": "https://mtj-securite-privee.fr", "telephone": companyInfo.phoneIntl },
          "areaServed": data.areaServed || ZONE_DESSERVIE,
          "serviceType": data.breadcrumbCurrent
        })}} />
        )}
      </main>
      <Footer />
      <FloatingCTA />
    </>
  );
};

export default SeoPageLayout;
