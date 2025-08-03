import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Box,
  Typography,
  Alert,
  IconButton,
  Collapse
} from '@mui/material';
import {
  Settings as SettingsIcon,
  ExpandMore as ExpandMoreIcon,
  ExpandLess as ExpandLessIcon
} from '@mui/icons-material';

const LLMConfig = ({ open, onClose }) => {
  const [config, setConfig] = useState({
    base_url: 'https://api.openai.com/v1',
    model_name: 'gpt-3.5-turbo',
    api_key: ''
  });
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState({ type: '', text: '' });
  const [showAdvanced, setShowAdvanced] = useState(false);

  // Predefined service templates
  const serviceTemplates = {
    openai: {
      base_url: 'https://api.openai.com/v1',
      model_name: 'gpt-3.5-turbo',
      name: 'OpenAI'
    },
    claude: {
      base_url: 'https://api.anthropic.com/v1',
      model_name: 'claude-3-sonnet-20240229',
      name: 'Claude (Anthropic)'
    },
    ollama: {
      base_url: 'http://localhost:11434/v1',
      model_name: 'llama2',
      name: 'Ollama (Local)'
    },
    azure: {
      base_url: 'https://your-resource.openai.azure.com/',
      model_name: 'your-deployment-name',
      name: 'Azure OpenAI'
    }
  };

  useEffect(() => {
    if (open) {
      loadConfig();
    }
  }, [open]);

  const loadConfig = async () => {
    try {
      const response = await fetch('/api/llm-config');
      const data = await response.json();
      setConfig(data);
    } catch (error) {
      console.error('Failed to load configuration:', error);
      setMessage({ type: 'error', text: 'Failed to load configuration' });
    }
  };

  const saveConfig = async () => {
    setLoading(true);
    setMessage({ type: '', text: '' });
    
    try {
      const response = await fetch('/api/llm-config', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      });
      
      if (response.ok) {
        setMessage({ type: 'success', text: 'LLM configuration saved successfully!' });
        setTimeout(() => {
          onClose();
        }, 1500);
      } else {
        setMessage({ type: 'error', text: 'Failed to save configuration' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Failed to save configuration' });
    }
    
    setLoading(false);
  };

  const applyTemplate = (template) => {
    setConfig(prev => ({
      ...prev,
      base_url: template.base_url,
      model_name: template.model_name
    }));
  };

  const handleChange = (field, value) => {
    setConfig(prev => ({
      ...prev,
      [field]: value
    }));
  };

  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      maxWidth="sm"
      fullWidth
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
          <SettingsIcon />
          <Typography variant="h6">LLM Model Configuration</Typography>
        </Box>
      </DialogTitle>
      
      <DialogContent>
        {message.text && (
          <Alert 
            severity={message.type} 
            sx={{ mb: 2 }}
            onClose={() => setMessage({ type: '', text: '' })}
          >
            {message.text}
          </Alert>
        )}

        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle2" gutterBottom>
            Quick Configuration Templates:
          </Typography>
          <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
            {Object.entries(serviceTemplates).map(([key, template]) => (
              <Button
                key={key}
                size="small"
                variant="outlined"
                onClick={() => applyTemplate(template)}
              >
                {template.name}
              </Button>
            ))}
          </Box>
        </Box>

        <TextField
          fullWidth
          label="Base URL"
          value={config.base_url}
          onChange={(e) => handleChange('base_url', e.target.value)}
          margin="normal"
          helperText="API endpoint URL for LLM service"
        />

        <TextField
          fullWidth
          label="模型名称"
          value={config.model_name}
          onChange={(e) => handleChange('model_name', e.target.value)}
          margin="normal"
          helperText="Name of the model to use"
        />

        <TextField
          fullWidth
          label="API Key"
          type="password"
          value={config.api_key}
          onChange={(e) => handleChange('api_key', e.target.value)}
          margin="normal"
          helperText="Your API key (sensitive information, please keep secure)"
        />

        <Box sx={{ mt: 2 }}>
          <Button
            onClick={() => setShowAdvanced(!showAdvanced)}
            startIcon={showAdvanced ? <ExpandLessIcon /> : <ExpandMoreIcon />}
            size="small"
          >
            Advanced Settings
          </Button>
          
          <Collapse in={showAdvanced}>
            <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
              <Typography variant="body2" color="text.secondary">
                Configuration Guide:
              </Typography>
              <ul style={{ fontSize: '0.875rem', color: '#666', marginTop: '8px' }}>
                <li>OpenAI: Uses official API, requires valid API key</li>
                <li>Claude: Uses Anthropic's Claude model</li>
                <li>Ollama: Locally running open-source models</li>
                <li>Azure OpenAI: Enterprise-grade Azure service</li>
              </ul>
            </Box>
          </Collapse>
        </Box>
      </DialogContent>
      
      <DialogActions>
        <Button onClick={onClose}>
          Cancel
        </Button>
        <Button 
          onClick={saveConfig}
          variant="contained"
          disabled={loading}
        >
          {loading ? 'Saving...' : 'Save Configuration'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default LLMConfig;