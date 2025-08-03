import React from 'react';
import { render, screen } from '@testing-library/react';
import QueryResult from '../../components/QueryResult';

describe('QueryResult Component', () => {
  const mockResponse = "This is a test response from the AI.";
  const mockReferences = [
    {
      id: 'ref1',
      content: 'This is the first reference content',
      location: 'San Francisco, CA',
      coordinates: '37.7749,-122.4194',
      image_paths: ['image1.jpg', 'image2.png'],
      video_paths: ['video1.mp4']
    },
    {
      id: 'ref2',
      content: 'This is the second reference content',
      location: null,
      coordinates: null,
      image_paths: [],
      video_paths: []
    }
  ];

  test('renders response text', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    expect(screen.getByText(mockResponse)).toBeInTheDocument();
  });

  test('renders references section', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    expect(screen.getByText('相关记录')).toBeInTheDocument();
  });

  test('renders reference content', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    expect(screen.getByText('This is the first reference content')).toBeInTheDocument();
    expect(screen.getByText('This is the second reference content')).toBeInTheDocument();
  });

  test('renders location information when available', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    expect(screen.getByText('位置: San Francisco, CA')).toBeInTheDocument();
  });

  test('renders coordinates when location is not available', () => {
    const referencesWithCoordinatesOnly = [
      {
        id: 'ref1',
        content: 'Content with coordinates only',
        location: null,
        coordinates: '40.7128,-74.0060',
        image_paths: [],
        video_paths: []
      }
    ];
    
    render(
      <QueryResult 
        response={mockResponse} 
        references={referencesWithCoordinatesOnly} 
      />
    );
    
    expect(screen.getByText('位置: 40.7128,-74.0060')).toBeInTheDocument();
  });

  test('does not render location section when neither location nor coordinates available', () => {
    const referencesWithoutLocation = [
      {
        id: 'ref1',
        content: 'Content without location',
        location: null,
        coordinates: null,
        image_paths: [],
        video_paths: []
      }
    ];
    
    render(
      <QueryResult 
        response={mockResponse} 
        references={referencesWithoutLocation} 
      />
    );
    
    expect(screen.queryByText(/位置:/)).not.toBeInTheDocument();
  });

  test('renders images when image_paths available', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    const images = screen.getAllByRole('img');
    expect(images).toHaveLength(2); // Two images from first reference
    
    expect(images[0]).toHaveAttribute('src', '/media/image1.jpg');
    expect(images[0]).toHaveAttribute('alt', '参考图片-0');
    expect(images[1]).toHaveAttribute('src', '/media/image2.png');
    expect(images[1]).toHaveAttribute('alt', '参考图片-1');
  });

  test('renders videos when video_paths available', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    const videos = document.querySelectorAll('video');
    expect(videos).toHaveLength(1); // One video from first reference
    
    expect(videos[0]).toHaveAttribute('src', '/media/video1.mp4');
    expect(videos[0]).toHaveAttribute('controls');
  });

  test('does not render media section when no media available', () => {
    const referencesWithoutMedia = [
      {
        id: 'ref1',
        content: 'Content without media',
        location: 'Test Location',
        coordinates: null,
        image_paths: [],
        video_paths: []
      }
    ];
    
    render(
      <QueryResult 
        response={mockResponse} 
        references={referencesWithoutMedia} 
      />
    );
    
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    expect(screen.queryByRole('video')).not.toBeInTheDocument();
  });

  test('handles empty references array', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={[]} 
      />
    );
    
    expect(screen.getByText(mockResponse)).toBeInTheDocument();
    expect(screen.getByText('相关记录')).toBeInTheDocument();
    // Should not crash with empty references
  });

  test('handles references without image_paths and video_paths properties', () => {
    const referencesWithoutMediaProps = [
      {
        id: 'ref1',
        content: 'Content without media properties',
        location: 'Test Location'
      }
    ];
    
    render(
      <QueryResult 
        response={mockResponse} 
        references={referencesWithoutMediaProps} 
      />
    );
    
    expect(screen.getByText('Content without media properties')).toBeInTheDocument();
    expect(screen.queryByRole('img')).not.toBeInTheDocument();
    expect(screen.queryByRole('video')).not.toBeInTheDocument();
  });

  test('extracts filename correctly from media paths', () => {
    const referencesWithFullPaths = [
      {
        id: 'ref1',
        content: 'Content with full paths',
        image_paths: ['/full/path/to/image.jpg', 'media/subfolder/image2.png'],
        video_paths: ['/another/path/video.mp4']
      }
    ];
    
    render(
      <QueryResult 
        response={mockResponse} 
        references={referencesWithFullPaths} 
      />
    );
    
    const images = screen.getAllByRole('img');
    const videos = document.querySelectorAll('video');
    
    expect(images[0]).toHaveAttribute('src', '/media/image.jpg');
    expect(images[1]).toHaveAttribute('src', '/media/image2.png');
    expect(videos[0]).toHaveAttribute('src', '/media/video.mp4');
  });

  test('applies correct styling to media elements', () => {
    render(
      <QueryResult 
        response={mockResponse} 
        references={mockReferences} 
      />
    );
    
    const mediaContainer = document.querySelector('.reference-media');
    expect(mediaContainer).toBeInTheDocument();
    
    const images = screen.getAllByRole('img');
    images.forEach(img => {
      expect(img.style.maxWidth).toBe('200px');
      expect(img.style.maxHeight).toBe('150px');
      expect(img.style.objectFit).toBe('cover');
      expect(img.style.borderRadius).toBe('4px');
    });
    
    const videos = document.querySelectorAll('video');
    videos.forEach(video => {
      expect(video.style.maxWidth).toBe('300px');
      expect(video.style.maxHeight).toBe('200px');
      expect(video.style.borderRadius).toBe('4px');
    });
  });
});