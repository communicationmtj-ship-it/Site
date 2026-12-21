import React from 'react';
import SeoPageLayout from './SeoPageLayout';
import NotFoundPage from '../NotFoundPage';
import { donneesPageTerritoire } from './territoires';

// Une page « sécurité privée » de région, de département ou de grande ville (données : data/territoires/*.json).
export default function TerritoirePage({ slug }) {
  const data = donneesPageTerritoire(slug);
  if (!data) return <NotFoundPage />;
  return <SeoPageLayout data={data} />;
}
