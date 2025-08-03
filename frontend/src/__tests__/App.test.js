import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from '../App';

// Mock fetch responses
const mockFetch = (response) => {
  global.fetch.mockResolvedValueOnce({
    ok: true,
    json: async () => response,
  });
};

describe('App Component', () => {
  beforeEach(() => {
    // Reset fetch mock
    global.fetch.mockClear();
  });

  test('renders the main interface', async () => {
    mockFetch([]); // Mock empty knowledge bases response
    
    render(<App />);
    
    expect(screen.getByText('Note Anything')).toBeInTheDocument();
    expect(screen.getByText('Add New Record')).toBeInTheDocument();
    expect(screen.getByText('Query Knowledge Base')).toBeInTheDocument();
  });

  test('creates new knowledge base', async () => {
    const user = userEvent.setup();
    
    // Mock responses
    mockFetch([]); // Initial load
    mockFetch({ id: 'kb1', name: 'Knowledge Base-123', description: 'New Knowledge Base' }); // Create KB
    mockFetch([{ id: 'kb1', name: 'Knowledge Base-123' }]); // Refresh list
    
    render(<App />);
    
    const createButton = screen.getByText('Create Knowledge Base');
    await user.click(createButton);
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/knowledge-bases', 
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
        })
      );
    });
  });

  test('handles text input for new entry', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const textInput = screen.getByPlaceholderText('Enter content to record...');
    await user.type(textInput, 'This is a test entry');
    
    expect(textInput).toHaveValue('This is a test entry');
  });

  test('handles location and coordinates input', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const locationInput = screen.getByPlaceholderText('Location info (optional)');
    const coordinatesInput = screen.getByPlaceholderText('Coordinates info (optional)');
    
    await user.type(locationInput, 'San Francisco');
    await user.type(coordinatesInput, '37.7749,-122.4194');
    
    expect(locationInput).toHaveValue('San Francisco');
    expect(coordinatesInput).toHaveValue('37.7749,-122.4194');
  });

  test('voice input functionality', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const voiceButton = screen.getByText('Voice Input');
    await user.click(voiceButton);
    
    // Should change to "Stop Recording"
    expect(screen.getByText('Stop Recording')).toBeInTheDocument();
    
    // Wait for mock speech recognition to complete
    await waitFor(() => {
      expect(screen.getByText('Voice Input')).toBeInTheDocument();
    }, { timeout: 500 });
  });

  test('get current location', async () => {
    const user = userEvent.setup();
    mockFetch([]); // Initial load
    
    // Create a more robust geolocation mock for this test
    const mockGeolocation = {
      getCurrentPosition: jest.fn((success) => {
        // Use immediate callback to ensure sync behavior in test
        success({
          coords: {
            latitude: 37.7749,
            longitude: -122.4194
          }
        });
      })
    };

    // Replace the global mock for this test
    Object.defineProperty(global.navigator, 'geolocation', {
      value: mockGeolocation,
      configurable: true
    });
    
    render(<App />);
    
    const locationButton = screen.getByText('Get Location');
    
    await act(async () => {
      await user.click(locationButton);
      // Give a moment for the state update
      await new Promise(resolve => setTimeout(resolve, 100));
    });
    
    // Wait for geolocation to complete and UI to update
    await waitFor(() => {
      const coordinatesInput = screen.getByPlaceholderText('Coordinates info (optional)');
      expect(coordinatesInput).toHaveValue('37.7749,-122.4194');
    }, { timeout: 5000 });
  });

  test('file upload handling', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const file = new File(['test image'], 'test.jpg', { type: 'image/jpeg' });
    const imageInput = screen.getByLabelText('Add Images');
    
    await act(async () => {
      await user.upload(imageInput, file);
    });
    
    // Should show media preview
    await waitFor(() => {
      expect(screen.getByRole('img')).toBeInTheDocument();
    });
  });

  test('save knowledge entry', async () => {
    const user = userEvent.setup();
    mockFetch([]); // Initial load
    mockFetch({ id: 'entry1', message: 'Knowledge entry added successfully' }); // Save entry
    
    render(<App />);
    
    // Fill out form
    const textInput = screen.getByPlaceholderText('Enter content to record...');
    await act(async () => {
      await user.type(textInput, 'Test entry content');
    });
    
    const saveButton = screen.getByText('Save Record');
    await act(async () => {
      await user.click(saveButton);
    });
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/knowledge', 
        expect.objectContaining({
          method: 'POST',
        })
      );
    });
  });

  test('query knowledge base', async () => {
    const user = userEvent.setup();
    mockFetch([]); // Initial load
    mockFetch({
      query: 'test query',
      response: 'Test response',
      references: [{ id: 'ref1', content: 'Reference content' }]
    });
    
    render(<App />);
    
    const queryInput = screen.getByPlaceholderText('Enter query content...');
    await act(async () => {
      await user.type(queryInput, 'test query');
    });
    
    const queryButton = screen.getByRole('button', { name: /send/i });
    await act(async () => {
      await user.click(queryButton);
    });
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/query', 
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: 'test query' })
        })
      );
    });
  });

  test('opens LLM configuration dialog', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const settingsButton = screen.getByTitle('LLM Configuration');
    await act(async () => {
      await user.click(settingsButton);
    });
    
    expect(screen.getByText('LLM Model Configuration')).toBeInTheDocument();
  });

  test('opens knowledge list dialog', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const listButton = screen.getByTitle('Knowledge Entry Management');
    await act(async () => {
      await user.click(listButton);
    });
    
    expect(screen.getByText('Knowledge Base Entry Management')).toBeInTheDocument();
  });

  test('handles knowledge base switching', async () => {
    const user = userEvent.setup();
    // Mock the initial knowledge bases fetch
    mockFetch([
      { id: 'kb1', name: 'Knowledge Base 1' },
      { id: 'kb2', name: 'Knowledge Base 2' }
    ]);
    
    render(<App />);
    
    await waitFor(() => {
      expect(screen.getByText('Knowledge Base 1')).toBeInTheDocument();
    });
    
    // Mock the switch API call
    mockFetch({}); 
    
    const selectElement = screen.getByRole('combobox');
    
    await act(async () => {
      await user.click(selectElement);
    });
    
    // Find and click the option
    const option = await screen.findByText('Knowledge Base 2');
    await act(async () => {
      await user.click(option);
    });
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/knowledge-bases/switch', 
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ kb_id: 'kb2' })
        })
      );
    });
  });

  test('handles API errors gracefully', async () => {
    const user = userEvent.setup();
    
    // Mock failed response
    global.fetch.mockRejectedValueOnce(new Error('Network error'));
    
    render(<App />);
    
    // Should not crash, might show error state or fallback
    expect(screen.getByText('Note Anything')).toBeInTheDocument();
  });

  test('removes uploaded media files', async () => {
    const user = userEvent.setup();
    mockFetch([]);
    
    render(<App />);
    
    const file = new File(['test image'], 'test.jpg', { type: 'image/jpeg' });
    const imageInput = screen.getByLabelText('Add Images');
    
    await act(async () => {
      await user.upload(imageInput, file);
    });
    
    // Find and click remove button
    await waitFor(async () => {
      const removeButton = screen.getByTitle('Delete');
      await act(async () => {
        await user.click(removeButton);
      });
    });
    
    await waitFor(() => {
      expect(screen.queryByRole('img')).not.toBeInTheDocument();
    });
  });
});