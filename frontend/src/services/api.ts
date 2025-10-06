import axios from 'axios';
import { UsageRecord, UploadResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface DashboardStats {
  total_records: number;
  total_bytes: number;
  average_bytes: number;
  scheme_distribution: {
    basic: number;
    extended: number;
    hex: number;
  };
  unique_mncs: number;
  unique_cells: number;
  top_usage: Array<{
    id: number;
    record_id: number;
    bytes_used: number;
  }>;
}

export const api = {
  uploadFile: async (file: File, clientId?: string): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    
    const url = clientId 
      ? `${API_BASE_URL}/api/upload?client_id=${clientId}`
      : `${API_BASE_URL}/api/upload`;
    
    const response = await axios.post<UploadResponse>(url, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },
  
  getRecords: async (skip = 0, limit = 100): Promise<UsageRecord[]> => {
    const response = await axios.get<UsageRecord[]>(
      `${API_BASE_URL}/api/records?skip=${skip}&limit=${limit}`
    );
    return response.data;
  },
  
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response = await axios.get<DashboardStats>(
      `${API_BASE_URL}/api/dashboard/stats`
    );
    return response.data;
  },
  
  deleteAllRecords: async (): Promise<void> => {
    await axios.delete(`${API_BASE_URL}/api/records`);
  },
};
