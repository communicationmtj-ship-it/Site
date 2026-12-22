import React from 'react';
import SeoPageLayout from './SeoPageLayout';
import NotFoundPage from '../NotFoundPage';
import { donneesPageGuide } from './guides';

// Une page « guide » ou « métier » (données : data/guides/guides.json ; n° 342, 22/12/2026).
export default function GuidePage({ slug }) {
  const data = donneesPageGuide(slug);
  if (!data) return <NotFoundPage />;
  return <SeoPageLayout data={data} />;
}
