import React from 'react';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, errorMessage: '' };
  }

  static getDerivedStateFromError(error) {
    return {
      hasError: true,
      errorMessage: error?.message || 'Unknown rendering error',
    };
  }

  componentDidCatch(error, errorInfo) {
    console.error('React rendering error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="fatal-screen">
          <div className="card fatal-card">
            <p className="eyebrow">Render Failure</p>
            <h2>React hit a runtime error.</h2>
            <p>{this.state.errorMessage}</p>
            <p>Open the browser console for the full stack trace.</p>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
