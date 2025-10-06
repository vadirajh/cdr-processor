import { useState } from 'react';
import { api } from '../services/api';
import { UsageRecord } from '../types';
import { useWebSocket, ProgressUpdate } from '../hooks/useWebSocket';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card';
import { Button } from './ui/Button';
import { Progress } from './ui/Progress';
import { Upload, FileText, CheckCircle2, XCircle, Loader2 } from 'lucide-react';
import { formatNumber } from '../lib/utils';

interface FileUploadProps {
  onUploadSuccess: (records: UsageRecord[]) => void;
  onUploadComplete: () => void;
}

export const FileUpload = ({ onUploadSuccess, onUploadComplete }: FileUploadProps) => {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const clientId = useState(() => Math.random().toString(36).substring(7))[0];
  const { progress, isConnected, resetProgress } = useWebSocket(clientId);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
      setSuccess(null);
      resetProgress();
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const response = await api.uploadFile(file, clientId);
      setSuccess(`Successfully processed ${response.records_processed} records`);
      onUploadSuccess(response.records);
      onUploadComplete();
      setFile(null);
      const fileInput = document.getElementById('file-input') as HTMLInputElement;
      if (fileInput) fileInput.value = '';
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload file');
    } finally {
      setLoading(false);
    }
  };

  const renderProgress = (progressData: ProgressUpdate) => {
    if (progressData.status === 'started' || progressData.status === 'processing') {
      return (
        <div className="space-y-3 animate-slide-in">
          <div className="flex items-center justify-between text-sm">
            <span className="font-medium">Processing file...</span>
            <span className="text-muted-foreground">
              {progressData.processed}/{progressData.total_lines} lines
            </span>
          </div>
          <Progress value={progressData.progress || 0} />
          <div className="text-xs text-muted-foreground">
            {progressData.progress?.toFixed(1)}% complete
          </div>
          {progressData.stats && (
            <div className="grid grid-cols-4 gap-2 pt-2">
              <div className="text-center p-2 bg-blue-50 rounded">
                <div className="text-xs text-blue-600 font-medium">Basic</div>
                <div className="text-sm font-bold text-blue-700">{progressData.stats.basic}</div>
              </div>
              <div className="text-center p-2 bg-purple-50 rounded">
                <div className="text-xs text-purple-600 font-medium">Extended</div>
                <div className="text-sm font-bold text-purple-700">{progressData.stats.extended}</div>
              </div>
              <div className="text-center p-2 bg-pink-50 rounded">
                <div className="text-xs text-pink-600 font-medium">Hex</div>
                <div className="text-sm font-bold text-pink-700">{progressData.stats.hex}</div>
              </div>
              <div className="text-center p-2 bg-red-50 rounded">
                <div className="text-xs text-red-600 font-medium">Errors</div>
                <div className="text-sm font-bold text-red-700">{progressData.stats.errors}</div>
              </div>
            </div>
          )}
        </div>
      );
    }

    if (progressData.status === 'saving') {
      return (
        <div className="space-y-3 animate-slide-in">
          <div className="flex items-center gap-2">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span className="text-sm font-medium">Saving to database...</span>
          </div>
          {progressData.saved && progressData.total && (
            <div className="text-xs text-muted-foreground">
              Saved {progressData.saved} of {progressData.total} records
            </div>
          )}
        </div>
      );
    }

    if (progressData.status === 'complete') {
      return (
        <div className="flex items-center gap-2 text-green-600 animate-slide-in">
          <CheckCircle2 className="h-5 w-5" />
          <span className="font-medium">
            Processing complete! {formatNumber(progressData.total_records || 0)} records saved
          </span>
        </div>
      );
    }

    return null;
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Upload className="h-5 w-5" />
          Upload CDR File
        </CardTitle>
        <CardDescription>
          Select a Call Detail Record file to parse and store usage data
          {!isConnected && <span className="text-yellow-600 ml-2">(Connecting...)</span>}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-center gap-3">
          <label
            htmlFor="file-input"
            className="flex items-center gap-2 px-4 py-2 border-2 border-dashed border-border rounded-lg cursor-pointer hover:border-primary transition-colors"
          >
            <FileText className="h-5 w-5 text-muted-foreground" />
            <span className="text-sm font-medium">
              {file ? file.name : 'Choose file...'}
            </span>
          </label>
          <input
            id="file-input"
            type="file"
            onChange={handleFileChange}
            accept=".txt"
            disabled={loading}
            className="hidden"
          />
          <Button
            onClick={handleUpload}
            disabled={!file || loading || !isConnected}
            className="flex items-center gap-2"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Uploading...
              </>
            ) : (
              <>
                <Upload className="h-4 w-4" />
                Upload
              </>
            )}
          </Button>
        </div>

        {progress && renderProgress(progress)}

        {error && (
          <div className="flex items-center gap-2 p-3 bg-destructive/10 text-destructive rounded-lg animate-slide-in">
            <XCircle className="h-5 w-5" />
            <span className="text-sm font-medium">{error}</span>
          </div>
        )}

        {success && !progress && (
          <div className="flex items-center gap-2 p-3 bg-green-50 text-green-700 rounded-lg animate-slide-in">
            <CheckCircle2 className="h-5 w-5" />
            <span className="text-sm font-medium">{success}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
};
