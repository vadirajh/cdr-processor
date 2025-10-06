import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { RecordsTable } from './RecordsTable';
import { UsageRecord } from '../types';

describe('RecordsTable Component', () => {
  it('shows empty state when no records', () => {
    render(<RecordsTable records={[]} />);
    expect(screen.getByText(/No records yet/i)).toBeInTheDocument();
  });

  it('displays records in table', () => {
    const mockRecords: UsageRecord[] = [
      {
        id: 1,
        record_id: 123,
        mnc: null,
        bytes_used: 5000,
        dmcc: null,
        cellid: null,
        ip: null,
      },
    ];

    render(<RecordsTable records={mockRecords} />);
    
    expect(screen.getByText('123')).toBeInTheDocument();
    expect(screen.getByText('4.88 KB')).toBeInTheDocument(); // Fixed: 5000 bytes = 4.88 KB
  });

  it('shows correct parsing type badges', () => {
    const mockRecords: UsageRecord[] = [
      { id: 1, record_id: 123, mnc: null, bytes_used: 5000, dmcc: null, cellid: null, ip: null },
      { id: 2, record_id: 1234, mnc: 100, bytes_used: 1024, dmcc: 'a03', cellid: 10001, ip: null },
      { id: 3, record_id: 7296, mnc: 182, bytes_used: 4, dmcc: null, cellid: 31404, ip: '192.168.0.1' },
    ];

    render(<RecordsTable records={mockRecords} />);
    
    expect(screen.getByText('Basic')).toBeInTheDocument();
    expect(screen.getByText('Extended')).toBeInTheDocument();
    expect(screen.getByText('Hex')).toBeInTheDocument();
  });

  it('formats bytes correctly in table', () => {
    const mockRecords: UsageRecord[] = [
      { id: 1, record_id: 1, mnc: null, bytes_used: 1024, dmcc: null, cellid: null, ip: null },
      { id: 2, record_id: 2, mnc: null, bytes_used: 1048576, dmcc: null, cellid: null, ip: null },
    ];

    render(<RecordsTable records={mockRecords} />);
    
    expect(screen.getByText('1 KB')).toBeInTheDocument();
    expect(screen.getByText('1 MB')).toBeInTheDocument();
  });

  it('displays null values as dashes', () => {
    const mockRecords: UsageRecord[] = [
      { id: 1, record_id: 123, mnc: null, bytes_used: 5000, dmcc: null, cellid: null, ip: null },
    ];

    render(<RecordsTable records={mockRecords} />);
    
    // The component renders "-" for null values
    const cells = screen.getAllByText('-');
    expect(cells.length).toBeGreaterThan(0);
  });
});
