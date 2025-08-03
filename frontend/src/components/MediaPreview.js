import React from 'react';
import { 
  Box, 
  IconButton, 
  Typography 
} from '@mui/material';
import { 
  Delete as DeleteIcon 
} from '@mui/icons-material';

const MediaPreview = ({ mediaFiles, onRemove }) => {
  if (!mediaFiles || mediaFiles.length === 0) {
    return null;
  }

  return (
    <Box className="media-preview">
      {mediaFiles.map((file, index) => (
        <Box key={index} className="media-preview-item">
          {file.type.startsWith('image/') ? (
            <img src={URL.createObjectURL(file)} alt={`preview-${index}`} />
          ) : file.type.startsWith('video/') ? (
            <video src={URL.createObjectURL(file)} controls />
          ) : (
            <Typography variant="body2">{file.name}</Typography>
          )}
          <IconButton 
            size="small" 
            className="remove-media-button"
            onClick={() => onRemove(index)}
            title="Delete"
            aria-label="Delete"
          >
            <DeleteIcon fontSize="small" />
          </IconButton>
        </Box>
      ))}
    </Box>
  );
};

export default MediaPreview;
