import React from 'react';
import SeoPageLayout from './SeoPageLayout';
import NotFoundPage from '../NotFoundPage';
import { donneesPageMaitreChien } from './maitreChien';

// Une page « maître-chien » : nationale, par type de mission ou par ville (données : data/maitre-chien/*.json).
export default function MaitreChienPage({ slug }) {
  const data = donneesPageMaitreChien(slug);
  if (!data) return <NotFoundPage />;
  return <SeoPageLayout data={data} />;
}
