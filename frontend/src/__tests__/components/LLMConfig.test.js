import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import LLMConfig from '../../components/LLMConfig';

// Mock fetch
const mockFetch = (response, ok = true) => {
  global.fetch.mockResolvedValueOnce({
    ok,
    json: async () => response,
  });
};

describe('LLMConfig Component', () => {
  const mockOnClose = jest.fn();

  beforeEach(() => {
    global.fetch.mockClear();
    mockOnClose.mockClear();
  });

  test('renders when open', () => {
    mockFetch({
      base_url: 'https://api.openai.com/v1',
      model_name: 'gpt-3.5-turbo',
      api_key: 'test-key'
    });

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    expect(screen.getByText('LLM模型配置')).toBeInTheDocument();
  });

  test('does not render when closed', () => {
    render(<LLMConfig open={false} onClose={mockOnClose} />);
    
    expect(screen.queryByText('LLM模型配置')).not.toBeInTheDocument();
  });

  test('loads existing configuration on open', async () => {
    const config = {
      base_url: 'https://api.openai.com/v1',
      model_name: 'gpt-4',
      api_key: 'existing-key'
    };
    
    mockFetch(config);

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByDisplayValue('https://api.openai.com/v1')).toBeInTheDocument();
      expect(screen.getByDisplayValue('gpt-4')).toBeInTheDocument();
      expect(screen.getByDisplayValue('existing-key')).toBeInTheDocument();
    });
  });

  test('shows service templates', async () => {
    mockFetch({});

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('OpenAI')).toBeInTheDocument();
      expect(screen.getByText('Claude (Anthropic)')).toBeInTheDocument();
      expect(screen.getByText('Ollama (本地)')).toBeInTheDocument();
      expect(screen.getByText('Azure OpenAI')).toBeInTheDocument();
    });
  });

  test('applies template configuration', async () => {
    const user = userEvent.setup();
    mockFetch({});

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('Claude (Anthropic)')).toBeInTheDocument();
    });

    const claudeButton = screen.getByText('Claude (Anthropic)');
    await user.click(claudeButton);
    
    expect(screen.getByDisplayValue('https://api.anthropic.com/v1')).toBeInTheDocument();
    expect(screen.getByDisplayValue('claude-3-sonnet-20240229')).toBeInTheDocument();
  });

  test('handles form input changes', async () => {
    const user = userEvent.setup();
    mockFetch({
      base_url: '',
      model_name: '',
      api_key: ''
    });

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByLabelText('Base URL')).toBeInTheDocument();
    });

    const baseUrlInput = screen.getByLabelText('Base URL');
    const modelInput = screen.getByLabelText('模型名称');
    const apiKeyInput = screen.getByLabelText('API Key');
    
    await user.type(baseUrlInput, 'https://custom-api.com/v1');
    await user.type(modelInput, 'custom-model');
    await user.type(apiKeyInput, 'custom-key');
    
    expect(baseUrlInput).toHaveValue('https://custom-api.com/v1');
    expect(modelInput).toHaveValue('custom-model');
    expect(apiKeyInput).toHaveValue('custom-key');
  });

  test('saves configuration successfully', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    mockFetch({}); // Save config

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    await waitFor(() => {
      expect(global.fetch).toHaveBeenCalledWith('/api/llm-config', 
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
        })
      );
    });
  });

  test('shows success message after save', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    mockFetch({}); // Save config

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('LLM配置保存成功！')).toBeInTheDocument();
    });
  });

  test('closes dialog after successful save', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    mockFetch({}); // Save config

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    await waitFor(() => {
      expect(mockOnClose).toHaveBeenCalled();
    }, { timeout: 2000 });
  });

  test('handles save error', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    mockFetch({}, false); // Save config fails

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置失败')).toBeInTheDocument();
    });
  });

  test('shows advanced settings when expanded', async () => {
    const user = userEvent.setup();
    mockFetch({});

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('高级设置')).toBeInTheDocument();
    });

    const advancedButton = screen.getByText('高级设置');
    await user.click(advancedButton);
    
    expect(screen.getByText('配置说明：')).toBeInTheDocument();
    expect(screen.getByText(/OpenAI: 使用官方API/)).toBeInTheDocument();
  });

  test('closes dialog when cancel is clicked', async () => {
    const user = userEvent.setup();
    mockFetch({});

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('取消')).toBeInTheDocument();
    });

    const cancelButton = screen.getByText('取消');
    await user.click(cancelButton);
    
    expect(mockOnClose).toHaveBeenCalled();
  });

  test('shows loading state during save', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    
    // Mock a delayed response for save
    global.fetch.mockImplementationOnce(() => 
      new Promise(resolve => setTimeout(() => resolve({ ok: true, json: () => ({}) }), 1000))
    );

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    expect(screen.getByText('保存中...')).toBeInTheDocument();
    expect(saveButton).toBeDisabled();
  });

  test('dismisses alert messages', async () => {
    const user = userEvent.setup();
    mockFetch({}); // Load config
    mockFetch({}, false); // Save fails

    render(<LLMConfig open={true} onClose={mockOnClose} />);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置')).toBeInTheDocument();
    });

    // Trigger error
    const saveButton = screen.getByText('保存配置');
    await user.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('保存配置失败')).toBeInTheDocument();
    });

    // Close alert
    const closeButton = screen.getByLabelText('Close');
    await user.click(closeButton);
    
    expect(screen.queryByText('保存配置失败')).not.toBeInTheDocument();
  });
});