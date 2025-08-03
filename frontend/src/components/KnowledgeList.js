import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Button,
  TextField,
  Box,
  Typography,
  Chip,
  Pagination,
  Alert,
  Fab
} from '@mui/material';
import {
  Edit as EditIcon,
  Delete as DeleteIcon,
  Close as CloseIcon,
  Save as SaveIcon,
  Cancel as CancelIcon
} from '@mui/icons-material';

const KnowledgeList = ({ open, onClose }) => {
  const [entries, setEntries] = useState([]);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [editingEntry, setEditingEntry] = useState(null);
  const [editContent, setEditContent] = useState('');
  const [editLocation, setEditLocation] = useState('');
  const [editCoordinates, setEditCoordinates] = useState('');
  const [message, setMessage] = useState({ type: '', text: '' });
  
  const entriesPerPage = 10;

  useEffect(() => {
    if (open) {
      loadEntries();
    }
  }, [open, page]);

  const loadEntries = async () => {
    setLoading(true);
    try {
      const skip = (page - 1) * entriesPerPage;
      const response = await fetch(`/api/knowledge?skip=${skip}&limit=${entriesPerPage}`);
      const data = await response.json();
      
      setEntries(data);
      // Calculate total pages (this would need to be returned from the API in a real implementation)
      setTotalPages(Math.ceil(data.length / entriesPerPage));
    } catch (error) {
      console.error('Failed to load knowledge entries:', error);
      setMessage({ type: 'error', text: 'Failed to load knowledge entries' });
    }
    setLoading(false);
  };

  const startEditing = (entry) => {
    setEditingEntry(entry.id);
    setEditContent(entry.content || '');
    setEditLocation(entry.location || '');
    setEditCoordinates(entry.coordinates || '');
  };

  const cancelEditing = () => {
    setEditingEntry(null);
    setEditContent('');
    setEditLocation('');
    setEditCoordinates('');
  };

  const saveEntry = async () => {
    if (!editingEntry) return;
    
    try {
      const response = await fetch(`/api/knowledge/${editingEntry}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          entry_id: editingEntry,
          content: editContent,
          location: editLocation || null,
          coordinates: editCoordinates || null,
        }),
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Knowledge entry updated successfully' });
        loadEntries();
        cancelEditing();
      } else {
        setMessage({ type: 'error', text: 'Update failed' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Update failed' });
    }
  };

  const deleteEntry = async (entryId) => {
    if (!window.confirm('Are you sure you want to delete this knowledge entry?')) {
      return;
    }

    try {
      const response = await fetch(`/api/knowledge/${entryId}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        setMessage({ type: 'success', text: 'Knowledge entry deleted successfully' });
        loadEntries();
      } else {
        setMessage({ type: 'error', text: 'Delete failed' });
      }
    } catch (error) {
      setMessage({ type: 'error', text: 'Delete failed' });
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return '';
    try {
      return new Date(dateString).toLocaleString('en-US');
    } catch {
      return dateString;
    }
  };

  const truncateText = (text, maxLength = 100) => {
    if (!text) return '';
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
  };

  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{ sx: { height: '80vh' } }}
    >
      <DialogTitle>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Typography variant="h6">Knowledge Base Entry Management</Typography>
          <IconButton onClick={onClose}>
            <CloseIcon />
          </IconButton>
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

        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', p: 3 }}>
            <Typography>Loading...</Typography>
          </Box>
        ) : (
          <>
            <List>
              {entries.map((entry) => (
                <ListItem 
                  key={entry.id} 
                  divider
                  sx={{ 
                    flexDirection: 'column', 
                    alignItems: 'stretch',
                    py: 2,
                    bgcolor: editingEntry === entry.id ? 'action.hover' : 'transparent'
                  }}
                >
                  {editingEntry === entry.id ? (
                    <Box sx={{ width: '100%' }}>
                      <TextField
                        fullWidth
                        multiline
                        rows={4}
                        label="Content"
                        value={editContent}
                        onChange={(e) => setEditContent(e.target.value)}
                        sx={{ mb: 2 }}
                      />
                      
                      <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
                        <TextField
                          label="Location"
                          value={editLocation}
                          onChange={(e) => setEditLocation(e.target.value)}
                          sx={{ flex: 1 }}
                        />
                        <TextField
                          label="Coordinates"
                          value={editCoordinates}
                          onChange={(e) => setEditCoordinates(e.target.value)}
                          sx={{ flex: 1 }}
                        />
                      </Box>
                      
                      <Box sx={{ display: 'flex', gap: 1, justifyContent: 'flex-end' }}>
                        <Button
                          startIcon={<SaveIcon />}
                          onClick={saveEntry}
                          color="primary"
                          variant="contained"
                          size="small"
                        >
                          Save
                        </Button>
                        <Button
                          startIcon={<CancelIcon />}
                          onClick={cancelEditing}
                          color="secondary"
                          size="small"
                        >
                          Cancel
                        </Button>
                      </Box>
                    </Box>
                  ) : (
                    <>
                      <ListItemText
                        primary={
                          <Box>
                            <Typography variant="body1" sx={{ mb: 1 }}>
                              {truncateText(entry.content)}
                            </Typography>
                            <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                              {entry.location && (
                                <Chip 
                                  label={`Location: ${entry.location}`} 
                                  size="small" 
                                  color="primary"
                                  variant="outlined"
                                />
                              )}
                              {entry.coordinates && (
                                <Chip 
                                  label={`Coordinates: ${entry.coordinates}`} 
                                  size="small" 
                                  color="secondary"
                                  variant="outlined"
                                />
                              )}
                              {entry.image_paths && entry.image_paths.length > 0 && (
                                <Chip 
                                  label={`Images: ${entry.image_paths.length}`} 
                                  size="small" 
                                  color="success"
                                  variant="outlined"
                                />
                              )}
                              {entry.video_paths && entry.video_paths.length > 0 && (
                                <Chip 
                                  label={`Videos: ${entry.video_paths.length}`} 
                                  size="small" 
                                  color="info"
                                  variant="outlined"
                                />
                              )}
                            </Box>
                          </Box>
                        }
                        secondary={
                          <Typography variant="caption" color="text.secondary">
                            Created: {formatDate(entry.created_at)}
                            {entry.updated_at && ` | Updated: ${formatDate(entry.updated_at)}`}
                          </Typography>
                        }
                      />
                      
                      <ListItemSecondaryAction>
                        <IconButton 
                          edge="end" 
                          onClick={() => startEditing(entry)}
                          title="Edit"
                        >
                          <EditIcon />
                        </IconButton>
                        <IconButton 
                          edge="end" 
                          onClick={() => deleteEntry(entry.id)}
                          title="Delete"
                          color="error"
                        >
                          <DeleteIcon />
                        </IconButton>
                      </ListItemSecondaryAction>
                    </>
                  )}
                </ListItem>
              ))}
            </List>

            {entries.length === 0 && !loading && (
              <Box sx={{ textAlign: 'center', py: 4 }}>
                <Typography color="text.secondary">
                  No entries in current knowledge base
                </Typography>
              </Box>
            )}

            {totalPages > 1 && (
              <Box sx={{ display: 'flex', justifyContent: 'center', mt: 2 }}>
                <Pagination 
                  count={totalPages} 
                  page={page} 
                  onChange={(e, newPage) => setPage(newPage)}
                  color="primary"
                />
              </Box>
            )}
          </>
        )}
      </DialogContent>
      
      <DialogActions>
        <Button onClick={onClose}>Close</Button>
      </DialogActions>
    </Dialog>
  );
};

export default KnowledgeList;