import React from 'react';
import { 
  Box, 
  Typography, 
  List, 
  ListItem, 
  ListItemText, 
  Divider,
  Paper,
  Button
} from '@mui/material';
import MediaPreview from './MediaPreview';

const QueryResult = ({ response, references }) => {
  // Function to render media files from references
  const renderMedia = (ref) => {
    if (!ref.image_paths && !ref.video_paths) return null;
    
    const images = ref.image_paths || [];
    const videos = ref.video_paths || [];
    
    return (
      <Box className="reference-media" sx={{ mt: 1 }}>
        {images.map((imagePath, index) => (
          <img 
            key={`img-${index}`}
            src={`/media/${imagePath.split('/').pop()}`} 
            alt={`Reference image-${index}`}
            style={{
              maxWidth: '200px',
              maxHeight: '150px',
              objectFit: 'cover',
              borderRadius: '4px',
              marginRight: '8px',
              marginBottom: '8px'
            }}
          />
        ))}
        {videos.map((videoPath, index) => (
          <video 
            key={`vid-${index}`}
            src={`/media/${videoPath.split('/').pop()}`}
            controls
            style={{
              maxWidth: '300px',
              maxHeight: '200px',
              borderRadius: '4px',
              marginRight: '8px',
              marginBottom: '8px'
            }}
          />
        ))}
      </Box>
    );
  };

  // Function to render location information
  const renderLocation = (ref) => {
    if (!ref.location && !ref.coordinates) return null;
    
    return (
      <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
        Location: {ref.location || ref.coordinates}
      </Typography>
    );
  };

  return (
    <Box>
      <Paper elevation={1} sx={{ p: 2, mb: 2 }}>
        <Typography variant="body1">
          {response}
        </Typography>
      </Paper>
      
      <Divider sx={{ mb: 2 }} />
      
      <Typography variant="h6" gutterBottom>
        Related Records
      </Typography>
      
      <List>
        {references.map((ref) => (
          <ListItem key={ref.id} divider sx={{ flexDirection: 'column', alignItems: 'flex-start' }}>
            <ListItemText 
              primary={ref.content} 
            />
            {renderLocation(ref)}
            {renderMedia(ref)}
          </ListItem>
        ))}
      </List>
    </Box>
  );
};

export default QueryResult;
