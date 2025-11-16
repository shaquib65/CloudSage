import { createBrowserRouter } from 'react-router-dom';
import { AppLayout } from './components/layout/AppLayout';
import { QuickTestPage } from './pages/QuickTestPage';
import { DashboardPage } from './pages/DashboardPage';
import { InsightsPage } from './pages/InsightsPage';

export const router = createBrowserRouter([
  {
    path: '/',
    element: (
      <AppLayout>
        <QuickTestPage />
      </AppLayout>
    ),
  },
  {
    path: '/dashboard',
    element: (
      <AppLayout>
        <DashboardPage />
      </AppLayout>
    ),
  },
  {
    path: '/insights',
    element: (
      <AppLayout>
        <InsightsPage />
      </AppLayout>
    ),
  },
]);

