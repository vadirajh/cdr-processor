import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { FileUpload } from './FileUpload';

describe('FileUpload Component', () => {
  it('renders upload button', () => {
    render(
      <FileUpload 
        onUploadSuccess={vi.fn()} 
        onUploadComplete={vi.fn()} 
      />
    );
    
    expect(screen.getByText(/Upload CDR File/i)).toBeInTheDocument();
  });

  it('shows file name after selection', async () => {
    const user = userEvent.setup();
    render(
      <FileUpload 
        onUploadSuccess={vi.fn()} 
        onUploadComplete={vi.fn()} 
      />
    );

    const file = new File(['test content'], 'test.txt', { type: 'text/plain' });
    const input = screen.getByLabelText(/choose file/i);
    
    await user.upload(input, file);
    
    await waitFor(() => {
      expect(screen.getByText(/test.txt/i)).toBeInTheDocument();
    });
  });

  it('disables upload button when no file selected', () => {
    render(
      <FileUpload 
        onUploadSuccess={vi.fn()} 
        onUploadComplete={vi.fn()} 
      />
    );

    const uploadButton = screen.getByRole('button', { name: /upload/i });
    expect(uploadButton).toBeDisabled();
  });
});
