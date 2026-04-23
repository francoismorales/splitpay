import { Routes, Route } from 'react-router-dom'
import { RequireAuth, RedirectIfAuth } from '@/utils/auth-guard'
import { AppLayout } from '@/components/layout/AppLayout'
import { LoginPage } from '@/pages/LoginPage'
import { RegisterPage } from '@/pages/RegisterPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { TransferPage } from '@/pages/TransferPage'
import { SplitsPage } from '@/pages/SplitsPage'
import { SplitDetailPage } from '@/pages/SplitDetailPage'
import { CreateSplitPage } from '@/pages/CreateSplitPage'

function App() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <RedirectIfAuth>
            <LoginPage />
          </RedirectIfAuth>
        }
      />
      <Route
        path="/register"
        element={
          <RedirectIfAuth>
            <RegisterPage />
          </RedirectIfAuth>
        }
      />
      <Route
        element={
          <RequireAuth>
            <AppLayout />
          </RequireAuth>
        }
      >
        <Route path="/" element={<DashboardPage />} />
        <Route path="/transfer" element={<TransferPage />} />
        <Route path="/splits" element={<SplitsPage />} />
        <Route path="/splits/new" element={<CreateSplitPage />} />
        <Route path="/splits/:id" element={<SplitDetailPage />} />
      </Route>
    </Routes>
  )
}

export default App