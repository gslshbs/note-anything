import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import MediaPreview from '../../components/MediaPreview';

describe('MediaPreview Component', () => {
  const mockOnRemove = jest.fn();

  beforeEach(() => {
    mockOnRemove.mockClear();
  });

  test('renders nothing when no media files', () => {
    const { container } = render(
      <MediaPreview mediaFiles={[]} onRemove={mockOnRemove} />
    );
    
    expect(container.firstChild).toBeNull();
  });

  test('renders nothing when mediaFiles is null', () => {
    const { container } = render(
      <MediaPreview mediaFiles={null} onRemove={mockOnRemove} />
    );
    
    expect(container.firstChild).toBeNull();
  });

  test('renders image files', () => {
    const imageFile = new File(['image content'], 'test.jpg', { type: 'image/jpeg' });
    
    render(
      <MediaPreview mediaFiles={[imageFile]} onRemove={mockOnRemove} />
    );
    
    expect(screen.getByRole('img')).toBeInTheDocument();
    expect(screen.getByRole('img')).toHaveAttribute('alt', 'preview-0');
  });

  test('renders video files', () => {
    const videoFile = new File(['video content'], 'test.mp4', { type: 'video/mp4' });
    
    render(
      <MediaPreview mediaFiles={[videoFile]} onRemove={mockOnRemove} />
    );
    
    const video = document.querySelector('video');
    expect(video).toBeInTheDocument();
    expect(video).toHaveAttribute('controls');
  });

  test('renders file name for unsupported file types', () => {
    const textFile = new File(['text content'], 'test.txt', { type: 'text/plain' });
    
    render(
      <MediaPreview mediaFiles={[textFile]} onRemove={mockOnRemove} />
    );
    
    expect(screen.getByText('test.txt')).toBeInTheDocument();
  });

  test('renders multiple files', () => {
    const imageFile = new File(['image content'], 'test.jpg', { type: 'image/jpeg' });
    const videoFile = new File(['video content'], 'test.mp4', { type: 'video/mp4' });
    const textFile = new File(['text content'], 'test.txt', { type: 'text/plain' });
    
    render(
      <MediaPreview 
        mediaFiles={[imageFile, videoFile, textFile]} 
        onRemove={mockOnRemove} 
      />
    );
    
    expect(screen.getByRole('img')).toBeInTheDocument();
    expect(document.querySelector('video')).toBeInTheDocument();
    expect(screen.getByText('test.txt')).toBeInTheDocument();
  });

  test('calls onRemove when delete button is clicked', async () => {
    const user = userEvent.setup();
    const imageFile = new File(['image content'], 'test.jpg', { type: 'image/jpeg' });
    
    render(
      <MediaPreview mediaFiles={[imageFile]} onRemove={mockOnRemove} />
    );
    
    const deleteButton = screen.getByRole('button');
    await user.click(deleteButton);
    
    expect(mockOnRemove).toHaveBeenCalledWith(0);
  });

  test('calls onRemove with correct index for multiple files', async () => {
    const user = userEvent.setup();
    const files = [
      new File(['image1'], 'test1.jpg', { type: 'image/jpeg' }),
      new File(['image2'], 'test2.jpg', { type: 'image/jpeg' }),
      new File(['image3'], 'test3.jpg', { type: 'image/jpeg' })
    ];
    
    render(
      <MediaPreview mediaFiles={files} onRemove={mockOnRemove} />
    );
    
    const deleteButtons = screen.getAllByRole('button');
    
    // Click second delete button
    await user.click(deleteButtons[1]);
    
    expect(mockOnRemove).toHaveBeenCalledWith(1);
  });

  test('has correct CSS classes', () => {
    const imageFile = new File(['image content'], 'test.jpg', { type: 'image/jpeg' });
    
    render(
      <MediaPreview mediaFiles={[imageFile]} onRemove={mockOnRemove} />
    );
    
    expect(screen.getByRole('img').closest('.media-preview-item')).toBeInTheDocument();
    expect(screen.getByRole('button')).toHaveClass('remove-media-button');
  });

  test('uses URL.createObjectURL for file preview', () => {
    const imageFile = new File(['image content'], 'test.jpg', { type: 'image/jpeg' });
    
    render(
      <MediaPreview mediaFiles={[imageFile]} onRemove={mockOnRemove} />
    );
    
    expect(global.URL.createObjectURL).toHaveBeenCalledWith(imageFile);
    // Check that image element exists and has been rendered
    expect(screen.getByRole('img')).toBeInTheDocument();
  });
});