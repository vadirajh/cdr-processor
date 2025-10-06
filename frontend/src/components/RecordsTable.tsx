import { UsageRecord } from '../types';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/Card';
import { Table2 } from 'lucide-react';
import { formatBytes, formatNumber } from '../lib/utils';

interface RecordsTableProps {
  records: UsageRecord[];
}

export const RecordsTable = ({ records }: RecordsTableProps) => {
  if (records.length === 0) {
    return (
      <Card>
        <CardContent className="flex flex-col items-center justify-center h-64 text-center">
          <Table2 className="h-12 w-12 text-muted-foreground mb-4" />
          <p className="text-lg font-medium text-muted-foreground">No records yet</p>
          <p className="text-sm text-muted-foreground">Upload a CDR file to get started</p>
        </CardContent>
      </Card>
    );
  }

  const getSchemeLabel = (recordId: number) => {
    const lastDigit = recordId % 10;
    if (lastDigit === 4) return { label: 'Extended', color: 'bg-purple-100 text-purple-700' };
    if (lastDigit === 6) return { label: 'Hex', color: 'bg-pink-100 text-pink-700' };
    return { label: 'Basic', color: 'bg-blue-100 text-blue-700' };
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Table2 className="h-5 w-5" />
          CDR Records
        </CardTitle>
        <CardDescription>
          Showing {formatNumber(records.length)} record{records.length !== 1 ? 's' : ''}
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b bg-muted/50">
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  DB ID
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  Record ID
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  Type
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  MNC
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  Data Usage
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  DMCC
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  Cell ID
                </th>
                <th className="h-12 px-4 text-left align-middle font-medium text-muted-foreground">
                  IP Address
                </th>
              </tr>
            </thead>
            <tbody>
              {records.map((record, index) => {
                const scheme = getSchemeLabel(record.record_id);
                return (
                  <tr
                    key={record.id}
                    className={`border-b transition-colors hover:bg-muted/50 ${
                      index % 2 === 0 ? 'bg-background' : 'bg-muted/20'
                    }`}
                  >
                    <td className="p-4 align-middle font-mono text-sm">{record.id}</td>
                    <td className="p-4 align-middle font-mono text-sm font-medium">
                      {record.record_id}
                    </td>
                    <td className="p-4 align-middle">
                      <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${scheme.color}`}>
                        {scheme.label}
                      </span>
                    </td>
                    <td className="p-4 align-middle font-mono text-sm">
                      {record.mnc ?? <span className="text-muted-foreground">-</span>}
                    </td>
                    <td className="p-4 align-middle font-medium">
                      {formatBytes(record.bytes_used)}
                    </td>
                    <td className="p-4 align-middle font-mono text-sm">
                      {record.dmcc ?? <span className="text-muted-foreground">-</span>}
                    </td>
                    <td className="p-4 align-middle font-mono text-sm">
                      {record.cellid ?? <span className="text-muted-foreground">-</span>}
                    </td>
                    <td className="p-4 align-middle font-mono text-sm">
                      {record.ip ?? <span className="text-muted-foreground">-</span>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
};
