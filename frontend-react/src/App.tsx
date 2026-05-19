import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import './index.css'
import Header from './components/layout/Header'
import Footer from './components/layout/Footer'
import UploadZone from './components/lossrun/UploadZone'
import ResultsDisplay from './components/lossrun/ResultsDisplay'
import MvrSummarizationView from './components/mvr/MvrSummarizationView'
import { useLossRun } from './hooks/useLossRun'

function App() {
  const { status, data, error, processFile, reset } = useLossRun()
  const location = useLocation()
  const isMvrRoute = location.pathname === '/mvr'

  return (
    <div className="app-container">
      <Header />

      <main className={`main-content ${isMvrRoute ? 'main-content--wide' : ''}`}>
        <Routes>
          <Route path="/" element={<Navigate to="/lossrun" replace />} />
          
          <Route path="/lossrun" element={
            <div className="lossrun-view">
              {status === 'ready' && data ? (
                <ResultsDisplay data={data} onReset={reset} />
              ) : (
                <UploadZone onUpload={processFile} status={status} error={error} />
              )}
            </div>
          } />

          <Route path="/mvr" element={<MvrSummarizationView />} />
          
          <Route path="*" element={<Navigate to="/lossrun" replace />} />
        </Routes>
      </main>

      <Footer />
    </div>
  )
}

export default App
