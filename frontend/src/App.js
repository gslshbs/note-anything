import React, { useState, useEffect } from 'react';
import { 
  Container, 
  Typography, 
  Box, 
  AppBar, 
  Toolbar, 
  Button, 
  TextField, 
  Paper, 
  List, 
  ListItem, 
  ListItemText,
  Divider,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  MenuItem,
  Select,
  InputLabel,
  FormControl
} from '@mui/material';
import { 
  Mic as MicIcon, 
  PhotoCamera as PhotoCameraIcon, 
  Videocam as VideocamIcon, 
  LocationOn as LocationOnIcon,
  Send as SendIcon,
  Delete as DeleteIcon
} from '@mui/icons-material';
import { 
  Settings as SettingsIcon,
  List as ListIcon 
} from '@mui/icons-material';
import MediaPreview from './components/MediaPreview';
import LLMConfig from './components/LLMConfig';
import KnowledgeList from './components/KnowledgeList';
import './App.css';

function App() {
  const [knowledgeBases, setKnowledgeBases] = useState([]);
  const [currentKB, setCurrentKB] = useState(null);

  const [query, setQuery] = useState('');
  const [response, setResponse] = useState('');
  const [references, setReferences] = useState([]);
  const [newEntryContent, setNewEntryContent] = useState('');
  const [newEntryLocation, setNewEntryLocation] = useState('');
  const [newEntryCoordinates, setNewEntryCoordinates] = useState('');
  const [images, setImages] = useState([]);
  const [videos, setVideos] = useState([]);

  const [openQueryDialog, setOpenQueryDialog] = useState(false);
  const [openLLMConfig, setOpenLLMConfig] = useState(false);
  const [openKnowledgeList, setOpenKnowledgeList] = useState(false);
  const [openCreateKBDialog, setOpenCreateKBDialog] = useState(false);
  const [newKBName, setNewKBName] = useState('');
  const [newKBDescription, setNewKBDescription] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [isQueryRecording, setIsQueryRecording] = useState(false);
  const [recognition, setRecognition] = useState(null);
  const [queryRecognition, setQueryRecognition] = useState(null);
  
  const removeImage = (index) => {
    setImages(prev => prev.filter((_, i) => i !== index));
  };
  
  const removeVideo = (index) => {
    setVideos(prev => prev.filter((_, i) => i !== index));
  };

  // Initialize speech recognition for content input
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      
      // Content input recognition
      const recognitionInstance = new SpeechRecognition();
      recognitionInstance.continuous = false;
      recognitionInstance.interimResults = false;
      recognitionInstance.lang = 'en-US';
      
      recognitionInstance.onstart = () => {
        console.log('Speech recognition started');
      };
      
      recognitionInstance.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        console.log('Recognition result:', transcript);
        setNewEntryContent(prev => {
          const newContent = prev ? prev + ' ' + transcript : transcript;
          return newContent;
        });
        setIsRecording(false);
      };
      
      recognitionInstance.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsRecording(false);
        
        let errorMessage = 'Speech recognition failed';
        switch (event.error) {
          case 'no-speech':
            errorMessage = 'No speech detected, please try again';
            break;
          case 'audio-capture':
            errorMessage = 'Cannot access microphone, please check permissions';
            break;
          case 'not-allowed':
            errorMessage = 'Microphone permission denied, please allow microphone access in browser settings';
            break;
          case 'network':
            errorMessage = 'Network error, please check your connection';
            break;
          case 'aborted':
            errorMessage = 'Speech recognition was interrupted';
            break;
          default:
            errorMessage = `Speech recognition failed: ${event.error}`;
        }
        alert(errorMessage);
      };
      
      recognitionInstance.onend = () => {
        console.log('Speech recognition ended');
        setIsRecording(false);
      };
      
      setRecognition(recognitionInstance);

      // Query input recognition
      const queryRecognitionInstance = new SpeechRecognition();
      queryRecognitionInstance.continuous = false;
      queryRecognitionInstance.interimResults = false;
      queryRecognitionInstance.lang = 'en-US';
      
      queryRecognitionInstance.onstart = () => {
        console.log('Query speech recognition started');
      };
      
      queryRecognitionInstance.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        console.log('Query recognition result:', transcript);
        setQuery(prev => {
          const newQuery = prev ? prev + ' ' + transcript : transcript;
          return newQuery;
        });
        setIsQueryRecording(false);
      };
      
      queryRecognitionInstance.onerror = (event) => {
        console.error('Query speech recognition error:', event.error);
        setIsQueryRecording(false);
        
        let errorMessage = 'Speech recognition failed';
        switch (event.error) {
          case 'no-speech':
            errorMessage = 'No speech detected, please try again';
            break;
          case 'audio-capture':
            errorMessage = 'Cannot access microphone, please check permissions';
            break;
          case 'not-allowed':
            errorMessage = 'Microphone permission denied, please allow microphone access in browser settings';
            break;
          case 'network':
            errorMessage = 'Network error, please check your connection';
            break;
          case 'aborted':
            errorMessage = 'Speech recognition was interrupted';
            break;
          default:
            errorMessage = `Speech recognition failed: ${event.error}`;
        }
        alert(errorMessage);
      };
      
      queryRecognitionInstance.onend = () => {
        console.log('Query speech recognition ended');
        setIsQueryRecording(false);
      };
      
      setQueryRecognition(queryRecognitionInstance);
    } else {
      console.warn('Browser does not support speech recognition');
    }
  }, []);

  // Fetch knowledge bases on component mount
  useEffect(() => {
    fetchKnowledgeBases();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchKnowledgeBases = async () => {
    try {
      const response = await fetch('/api/knowledge-bases');
      const data = await response.json();
      setKnowledgeBases(data);
      if (data.length > 0 && !currentKB) {
        // Automatically switch to the first knowledge base
        await switchKnowledgeBase(data[0].id);
      }
    } catch (error) {
      console.error('Error fetching knowledge bases:', error);
    }
  };

  const createKnowledgeBase = async (name, description) => {
    try {
      const response = await fetch('/api/knowledge-bases', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name, description }),
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        alert(`Failed to create knowledge base: ${errorData.detail || 'Unknown error'}`);
        return;
      }
      
      const data = await response.json();
      // Switch to the newly created knowledge base
      await switchKnowledgeBase(data.id);
      fetchKnowledgeBases();
      alert(`Knowledge base "${name}" created successfully!`);
      return data;
    } catch (error) {
      console.error('Error creating knowledge base:', error);
      alert('Failed to create knowledge base, please check network connection');
    }
  };

  const handleCreateKB = async () => {
    if (!newKBName.trim()) {
      alert('Please enter knowledge base name');
      return;
    }
    
    await createKnowledgeBase(newKBName, newKBDescription);
    setOpenCreateKBDialog(false);
    setNewKBName('');
    setNewKBDescription('');
  };

  const switchKnowledgeBase = async (kbId) => {
    try {
      const response = await fetch('/api/knowledge-bases/switch', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ kb_id: kbId }),
      });
      if (response.ok) {
        const kb = knowledgeBases.find(k => k.id === kbId);
        setCurrentKB(kb);
      }
    } catch (error) {
      console.error('Error switching knowledge base:', error);
    }
  };

  const deleteKnowledgeBase = async (kbId) => {
    if (!window.confirm('Are you sure you want to delete this knowledge base? This action cannot be undone.')) {
      return;
    }

    try {
      const response = await fetch(`/api/knowledge-bases/${kbId}`, {
        method: 'DELETE',
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        alert(`Failed to delete knowledge base: ${errorData.detail || 'Unknown error'}`);
        return;
      }
      
      // Refresh knowledge bases list
      await fetchKnowledgeBases();
      
      // If the deleted KB was the current one, switch to another one
      if (currentKB && currentKB.id === kbId) {
        setCurrentKB(null);
        if (knowledgeBases.length > 1) {
          const remainingKBs = knowledgeBases.filter(kb => kb.id !== kbId);
          if (remainingKBs.length > 0) {
            await switchKnowledgeBase(remainingKBs[0].id);
          }
        }
      }
      
      alert('Knowledge base deleted successfully!');
    } catch (error) {
      console.error('Error deleting knowledge base:', error);
      alert('Failed to delete knowledge base, please check network connection');
    }
  };

  const addKnowledgeEntry = async () => {
    try {
      const formData = new FormData();
      formData.append('content', newEntryContent);
      formData.append('location', newEntryLocation);
      formData.append('coordinates', newEntryCoordinates);
      
      // Correctly add multiple image files
      images.forEach((image) => {
        formData.append('images', image);
      });
      
      // Correctly add multiple video files
      videos.forEach((video) => {
        formData.append('videos', video);
      });

      const response = await fetch('/api/knowledge', {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        console.error('Server error:', errorData);
        alert(`Save failed: ${errorData.detail || 'Unknown error'}`);
        return;
      }
      
      await response.json();
      alert('Entry saved successfully!');
      setNewEntryContent('');
      setNewEntryLocation('');
      setNewEntryCoordinates('');
      setImages([]);
      setVideos([]);
    } catch (error) {
      console.error('Error adding knowledge entry:', error);
      alert('Save failed, please check network connection');
    }
  };

  const queryKnowledge = async () => {
    try {
      const response = await fetch('/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ query }),
      });
      
              const result = await response.json();
        setResponse(result.response);
        setReferences(result.references);
        setOpenQueryDialog(true);
    } catch (error) {
      console.error('Error querying knowledge:', error);
    }
  };

  const handleImageUpload = (event) => {
    const files = Array.from(event.target.files);
    setImages(prev => [...prev, ...files]);
  };

  const handleVideoUpload = (event) => {
    const files = Array.from(event.target.files);
    setVideos(prev => [...prev, ...files]);
  };

  const startVoiceRecording = async () => {
    if (!recognition) {
      alert('Your browser does not support speech recognition');
      return;
    }
    
    if (isRecording) {
      return;
    }

    try {
      // Request microphone permission
      await navigator.mediaDevices.getUserMedia({ audio: true });
      setIsRecording(true);
      recognition.start();
    } catch (error) {
      console.error('Microphone permission denied:', error);
      alert('Please allow microphone permission to use voice input');
    }
  };

  const stopVoiceRecording = () => {
    if (recognition && isRecording) {
      recognition.stop();
      setIsRecording(false);
    }
  };

  const startQueryVoiceRecording = async () => {
    if (!queryRecognition) {
      alert('Your browser does not support speech recognition');
      return;
    }
    
    if (isQueryRecording) {
      return;
    }

    try {
      // Request microphone permission
      await navigator.mediaDevices.getUserMedia({ audio: true });
      setIsQueryRecording(true);
      queryRecognition.start();
    } catch (error) {
      console.error('Microphone permission denied:', error);
      alert('Please allow microphone permission to use voice input');
    }
  };

  const stopQueryVoiceRecording = () => {
    if (queryRecognition && isQueryRecording) {
      queryRecognition.stop();
      setIsQueryRecording(false);
    }
  };

  const getCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          setNewEntryCoordinates(`${latitude},${longitude}`);
          // Optionally, reverse geocode to get address
          reverseGeocode(latitude, longitude);
        },
        (error) => {
          console.error('Geolocation error:', error);
          alert('Unable to get location information');
        }
      );
    } else {
      alert('Your browser does not support geolocation');
    }
  };

  const reverseGeocode = async (lat, lng) => {
    try {
      // Using a simple reverse geocoding service
      const response = await fetch(`https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=${lat}&longitude=${lng}&localityLanguage=zh`);
      const data = await response.json();
      if (data.locality || data.city) {
        setNewEntryLocation(data.locality || data.city);
      }
    } catch (error) {
      console.error('Reverse geocoding error:', error);
    }
  };

  return (
    <Box sx={{ flexGrow: 1 }}>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
            Note Anything
          </Typography>
          <FormControl sx={{ minWidth: 120, mr: 2 }}>
            <InputLabel>Knowledge Base</InputLabel>
            <Select
              value={currentKB ? currentKB.id : ''}
              label="Knowledge Base"
              onChange={(e) => switchKnowledgeBase(e.target.value)}
            >
              {knowledgeBases.map((kb) => (
                <MenuItem key={kb.id} value={kb.id}>
                  {kb.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          {currentKB && (
            <IconButton 
              color="error"
              onClick={() => deleteKnowledgeBase(currentKB.id)}
              title="Delete Knowledge Base"
              sx={{ mr: 1 }}
            >
              <DeleteIcon />
            </IconButton>
          )}
          <Button 
            color="inherit" 
            onClick={() => setOpenCreateKBDialog(true)}
          >
            Create New KB
          </Button>
          <IconButton 
            color="inherit"
            onClick={() => setOpenKnowledgeList(true)}
            title="Knowledge Entry Management"
          >
            <ListIcon />
          </IconButton>
          <IconButton 
            color="inherit"
            onClick={() => setOpenLLMConfig(true)}
            title="LLM Configuration"
          >
            <SettingsIcon />
          </IconButton>
        </Toolbar>
      </AppBar>
      
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
          <Typography variant="h5" gutterBottom>
            Add New Entry
          </Typography>
          <TextField
            fullWidth
            multiline
            rows={4}
            variant="outlined"
            placeholder="Enter content to record..."
            value={newEntryContent}
            onChange={(e) => setNewEntryContent(e.target.value)}
            sx={{ mb: 2 }}
          />
          
          <TextField
            fullWidth
            variant="outlined"
            placeholder="Location (optional)"
            value={newEntryLocation}
            onChange={(e) => setNewEntryLocation(e.target.value)}
            sx={{ mb: 2 }}
          />
          
          <TextField
            fullWidth
            variant="outlined"
            placeholder="Coordinates (optional)"
            value={newEntryCoordinates}
            onChange={(e) => setNewEntryCoordinates(e.target.value)}
            sx={{ mb: 2 }}
          />
          
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <input
              accept="image/*"
              style={{ display: 'none' }}
              id="image-upload"
              multiple
              type="file"
              onChange={handleImageUpload}
            />
            <label htmlFor="image-upload">
              <Button 
                variant="contained" 
                component="span" 
                startIcon={<PhotoCameraIcon />}
              >
                Add Images
              </Button>
            </label>
            
            <input
              accept="video/*"
              style={{ display: 'none' }}
              id="video-upload"
              multiple
              type="file"
              onChange={handleVideoUpload}
            />
            <label htmlFor="video-upload">
              <Button 
                variant="contained" 
                component="span" 
                startIcon={<VideocamIcon />}
              >
                Add Videos
              </Button>
            </label>
            
            <Button 
              variant="contained" 
              startIcon={<LocationOnIcon />}
              onClick={getCurrentLocation}
            >
              Get Location
            </Button>
            
            <Button 
              variant="contained" 
              startIcon={<MicIcon />}
              onClick={isRecording ? stopVoiceRecording : startVoiceRecording}
              color={isRecording ? "error" : "primary"}
            >
              {isRecording ? "Stop Recording" : "Voice Input"}
            </Button>
          </Box>
          
          {(images.length > 0 || videos.length > 0) && (
            <Box sx={{ mb: 2 }}>
              <MediaPreview mediaFiles={images} onRemove={removeImage} />
              <MediaPreview mediaFiles={videos} onRemove={removeVideo} />
            </Box>
          )}
          
          <Button 
            variant="contained" 
            color="primary" 
            fullWidth
            onClick={addKnowledgeEntry}
          >
            Save Entry
          </Button>
        </Paper>
        
        <Paper elevation={3} sx={{ p: 3 }}>
          <Typography variant="h5" gutterBottom>
            Query Knowledge Base
          </Typography>
          <Box sx={{ display: 'flex', mb: 2 }}>
            <TextField
              fullWidth
              variant="outlined"
              placeholder="Enter your query..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
            <IconButton 
              color="primary" 
              sx={{ ml: 1 }}
              onClick={isQueryRecording ? stopQueryVoiceRecording : startQueryVoiceRecording}
              aria-label="voice input"
              title={isQueryRecording ? "Stop recording" : "Voice input"}
            >
              <MicIcon color={isQueryRecording ? "error" : "primary"} />
            </IconButton>
            <IconButton 
              color="primary" 
              sx={{ ml: 1 }}
              onClick={queryKnowledge}
              aria-label="send"
            >
              <SendIcon />
            </IconButton>
          </Box>
        </Paper>
        

        
        {/* Query Response Dialog */}
        <Dialog 
          open={openQueryDialog} 
          onClose={() => setOpenQueryDialog(false)}
          maxWidth="md"
          fullWidth
        >
          <DialogTitle>Query Results</DialogTitle>
          <DialogContent>
            <Typography variant="body1" sx={{ mb: 2 }}>
              {response}
            </Typography>
            
            <Divider sx={{ mb: 2 }} />
            
            <Typography variant="h6" gutterBottom>
              Related Entries
            </Typography>
            <List>
              {references.map((ref) => (
                <ListItem key={ref.id} divider>
                  <ListItemText 
                    primary={ref.content} 
                    secondary={ref.location || ref.coordinates}
                  />
                </ListItem>
              ))}
            </List>
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenQueryDialog(false)}>Close</Button>
          </DialogActions>
        </Dialog>

        {/* Knowledge List Dialog */}
        <KnowledgeList 
          open={openKnowledgeList}
          onClose={() => setOpenKnowledgeList(false)}
        />

        {/* Create Knowledge Base Dialog */}
        <Dialog 
          open={openCreateKBDialog} 
          onClose={() => setOpenCreateKBDialog(false)}
          maxWidth="sm"
          fullWidth
        >
          <DialogTitle>Create New Knowledge Base</DialogTitle>
          <DialogContent>
            <TextField
              autoFocus
              margin="dense"
              label="Knowledge Base Name"
              fullWidth
              variant="outlined"
              value={newKBName}
              onChange={(e) => setNewKBName(e.target.value)}
              sx={{ mb: 2 }}
            />
            <TextField
              margin="dense"
              label="Description (optional)"
              fullWidth
              multiline
              rows={3}
              variant="outlined"
              value={newKBDescription}
              onChange={(e) => setNewKBDescription(e.target.value)}
            />
          </DialogContent>
          <DialogActions>
            <Button onClick={() => setOpenCreateKBDialog(false)}>Cancel</Button>
            <Button onClick={handleCreateKB} variant="contained">Create</Button>
          </DialogActions>
        </Dialog>

        {/* LLM Configuration Dialog */}
        <LLMConfig 
          open={openLLMConfig}
          onClose={() => setOpenLLMConfig(false)}
        />
      </Container>
    </Box>
  );
}

export default App;
