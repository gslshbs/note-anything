// jest-dom adds custom jest matchers for asserting on DOM nodes.
// allows you to do things like:
// expect(element).toHaveTextContent(/react/i)
// learn more: https://github.com/testing-library/jest-dom
import '@testing-library/jest-dom';

// Suppress console warnings for test environment
const originalError = console.error;
const originalWarn = console.warn;

beforeAll(() => {
  console.error = (...args) => {
    if (
      typeof args[0] === 'string' &&
      (args[0].includes('Warning: An update to') ||
       args[0].includes('act(...)')|| 
       args[0].includes('FormControl') ||
       args[0].includes('ReactDOMTestUtils.act') ||
       args[0].includes('Warning: A component is changing a controlled input') ||
       args[0].includes('Reverse geocoding error') ||
       args[0].includes('Failed to load configuration') ||
       args[0].includes('Failed to load knowledge entries') ||
       args[0].includes('Error fetching knowledge bases'))
    ) {
      return;
    }
    originalError.call(console, ...args);
  };
  
  console.warn = (...args) => {
    if (
      typeof args[0] === 'string' &&
      args[0].includes('componentWillReceiveProps')
    ) {
      return;
    }
    originalWarn.call(console, ...args);
  };
});

afterAll(() => {
  console.error = originalError;
  console.warn = originalWarn;
});

// Mock Web Speech API
global.SpeechRecognition = class MockSpeechRecognition {
  constructor() {
    this.continuous = false;
    this.interimResults = false;
    this.lang = 'zh-CN';
    this.onresult = null;
    this.onerror = null;
    this.onend = null;
  }
  
  start() {
    // Simulate successful recognition
    setTimeout(() => {
      if (this.onresult) {
        this.onresult({
          results: [{
            0: { transcript: 'Mock speech recognition result' }
          }]
        });
      }
    }, 100);
  }
  
  stop() {
    if (this.onend) {
      setTimeout(() => this.onend(), 50);
    }
  }
};

global.webkitSpeechRecognition = global.SpeechRecognition;

// Mock Geolocation API
global.navigator.geolocation = {
  getCurrentPosition: jest.fn().mockImplementation((success, error) => {
    // Use setTimeout to ensure proper async timing
    setTimeout(() => {
      try {
        success({
          coords: {
            latitude: 37.7749,
            longitude: -122.4194
          }
        });
      } catch (e) {
        if (error) error(e);
      }
    }, 100);
  })
};

// Mock fetch
global.fetch = jest.fn();

// Mock URL.createObjectURL
global.URL.createObjectURL = jest.fn(() => 'mocked-blob-url');
global.URL.revokeObjectURL = jest.fn();