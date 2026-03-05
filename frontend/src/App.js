import React, { useState } from 'react';
import './App.css';

import UploadSection from './components/UploadSection';
import GenerateSection from './components/GenerateSection';
import PrivacyTuneSection from './components/PrivacyTuneSection';
import EvaluationSection from './components/EvaluationSection';
import VisualizationSection from './components/VisualizationSection';

function App() {
  const [activeTab, setActiveTab] = useState('upload');
  const [uploadedFile, setUploadedFile] = useState(null);
  const [syntheticFile, setSyntheticFile] = useState(null);
  const [privacyResults, setPrivacyResults] = useState(null);
  const [evaluationResults, setEvaluationResults] = useState(null);

  return (
    <div className="App">
      <div className="header">
        <h1>Privacy-Preserving Synthetic Data Generator</h1>
        <p>Multi-Domain Synthetic Data Generation with AutoML</p>
      </div>

      <div className="container">
        {/* Tabs */}
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'upload' ? 'active' : ''}`}
            onClick={() => setActiveTab('upload')}
          >
            Upload Data
          </button>

          <button
            className={`tab ${activeTab === 'generate' ? 'active' : ''}`}
            onClick={() => setActiveTab('generate')}
          >
            Generate
          </button>

          <button
            className={`tab ${activeTab === 'privacy' ? 'active' : ''}`}
            onClick={() => setActiveTab('privacy')}
          >
            Privacy Tuning
          </button>

          <button
            className={`tab ${activeTab === 'evaluate' ? 'active' : ''}`}
            onClick={() => setActiveTab('evaluate')}
          >
            Evaluation
          </button>

          <button
            className={`tab ${activeTab === 'visualize' ? 'active' : ''}`}
            onClick={() => setActiveTab('visualize')}
          >
            Visualizations
          </button>
        </div>

        {/* Tab Content */}
        <div className={`tab-content ${activeTab === 'upload' ? 'active' : ''}`}>
          <UploadSection
            onUploadSuccess={(fileData) => {
              setUploadedFile(fileData);
              setActiveTab('generate');
            }}
          />
        </div>

        <div className={`tab-content ${activeTab === 'generate' ? 'active' : ''}`}>
          <GenerateSection
            uploadedFile={uploadedFile}
            onGenerateSuccess={(fileData) => {
              setSyntheticFile(fileData);
              setActiveTab('evaluate');
            }}
          />
        </div>

        <div className={`tab-content ${activeTab === 'privacy' ? 'active' : ''}`}>
          <PrivacyTuneSection
            uploadedFile={uploadedFile}
            onTuneSuccess={(results) => {
              setPrivacyResults(results);
            }}
          />
        </div>

        <div className={`tab-content ${activeTab === 'evaluate' ? 'active' : ''}`}>
          <EvaluationSection
            uploadedFile={uploadedFile}
            syntheticFile={syntheticFile}
            onEvaluateSuccess={(results) => {
              setEvaluationResults(results);
            }}
          />
        </div>

        <div className={`tab-content ${activeTab === 'visualize' ? 'active' : ''}`}>
          <VisualizationSection
            uploadedFile={uploadedFile}
            syntheticFile={syntheticFile}
            privacyResults={privacyResults}
            evaluationResults={evaluationResults}
          />
        </div>
      </div>
    </div>
  );
}

export default App;
