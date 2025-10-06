import { useState, useEffect } from 'react';
import { FileUpload } from './components/FileUpload';
import { RecordsTable } from './components/RecordsTable';
import { Dashboard } from './components/Dashboard';
import { api } from './services/api';
import { UsageRecord } from './types';
import { Button } from './components/ui/Button';
import { RefreshCw, Trash2, BarChart3, Table2 } from 'lucide-react';

type View = 'dashboard' | 'records';

function App() {
  const [records, setRecords] = useState<UsageRecord[]>([]);
  const [loading, setLoading] = useState(false);
  const [view, setView] = useState<View>('dashboard');

  const fetchRecords = async () => {
    setLoading(true);
    try {
      const data = await api.getRecords(0, 1000);
      setRecords(data);
    } catch (error) {
      console.error('Failed to fetch records:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadSuccess = (newRecords: UsageRecord[]) => {
    setRecords((prev) => [...newRecords, ...prev]);
  };

  const handleClearAll = async () => {
    if (window.confirm('Are you sure you want to delete all records?')) {
      try {
        await api.deleteAllRecords();
        setRecords([]);
      } catch (error) {
        console.error('Failed to delete records:', error);
      }
    }
  };

  useEffect(() => {
    fetchRecords();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-100">
      {/* Header */}
      <header className="bg-white border-b shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                CDR Processing System
              </h1>
              <p className="mt-1 text-sm text-gray-600">
                Call Detail Record analysis and visualization platform
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Button
                variant={view === 'dashboard' ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setView('dashboard')}
                className="flex items-center gap-2"
              >
                <BarChart3 className="h-4 w-4" />
                Dashboard
              </Button>
              <Button
                variant={view === 'records' ? 'primary' : 'outline'}
                size="sm"
                onClick={() => setView('records')}
                className="flex items-center gap-2"
              >
                <Table2 className="h-4 w-4" />
                Records
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* Upload Section */}
          <FileUpload 
            onUploadSuccess={handleUploadSuccess}
            onUploadComplete={fetchRecords}
          />

          {/* Action Buttons */}
          <div className="flex items-center gap-3">
            <Button
              onClick={fetchRecords}
              disabled={loading}
              variant="secondary"
              className="flex items-center gap-2"
            >
              <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
              {loading ? 'Loading...' : 'Refresh'}
            </Button>
            <Button
              onClick={handleClearAll}
              disabled={records.length === 0}
              variant="destructive"
              className="flex items-center gap-2"
            >
              <Trash2 className="h-4 w-4" />
              Clear All Records
            </Button>
            <div className="ml-auto text-sm text-muted-foreground">
              {records.length} record{records.length !== 1 ? 's' : ''} loaded
            </div>
          </div>

          {/* Content View */}
          {view === 'dashboard' ? (
            <Dashboard key={records.length} />
          ) : (
            <RecordsTable records={records} />
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-12 border-t bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-600">
            CDR Processing System • Built with React, FastAPI, and PostgreSQL
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
