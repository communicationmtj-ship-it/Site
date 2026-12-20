import React from 'react';
import SeoPageLayout from './SeoPageLayout';
import NotFoundPage from '../NotFoundPage';
import { donneesPageSecteur } from './secteurLocal';

// Une page locale des secteurs de Monaco, Cannes et Saint-Tropez (données : data/secteurs/*.json).
export default function SecteurLocalPage({ slug }) {
  const data = donneesPageSecteur(slug);
  if (!data) return <NotFoundPage />;
  return <SeoPageLayout data={data} />;
}
