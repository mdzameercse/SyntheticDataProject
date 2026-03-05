// import React, { useState } from 'react';
// import { generateTabular, generateTimeSeries, generateText, generateImage } from '../services/api';

// const GenerateSection = ({ uploadedFile, onGenerateSuccess }) => {
//   const [generationType, setGenerationType] = useState('tabular');
//   const [numSamples, setNumSamples] = useState(1000);
//   const [loading, setLoading] = useState(false);
//   const [status, setStatus] = useState(null);
//   const [result, setResult] = useState(null);

//   const handleGenerate = async () => {
//     if (!uploadedFile && generationType !== 'image') {
//       setStatus({ type: 'error', message: 'Please upload a file first' });
//       return;
//     }

//     setLoading(true);
//     setStatus({ type: 'info', message: 'Generating synthetic data... This may take a while.' });

//     try {
//       let result;
//       const fileId = uploadedFile?.fileId || 'mnist';

//       switch (generationType) {
//         case 'tabular':
//           result = await generateTabular(fileId, numSamples);
//           break;
//         case 'time-series':
//           result = await generateTimeSeries(fileId, numSamples);
//           break;
//         case 'text':
//           result = await generateText(fileId, numSamples);
//           break;
//         case 'image':
//           result = await generateImage(numSamples);
//           break;
//         default:
//           throw new Error('Invalid generation type');
//       }

//       setStatus({ type: 'success', message: 'Synthetic data generated successfully!' });
//       setResult(result);
//       onGenerateSuccess({
//         fileId: result.file_id,
//         type: generationType,
//         numSamples: result.num_samples || numSamples,
//       });
//     } catch (error) {
//       setStatus({
//         type: 'error',
//         message: error.response?.data?.detail || 'Generation failed',
//       });
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div className="card">
//       <h2>Generate Synthetic Data</h2>

//       {!uploadedFile && generationType !== 'image' && (
//         <div className="status info">
//           Please upload a file in the Upload Data tab first.
//         </div>
//       )}

//       <div className="input-group">
//         <label>Generation Type</label>
//         <select value={generationType} onChange={(e) => setGenerationType(e.target.value)}>
//           <option value="tabular">Tabular (CTGAN)</option>
//           <option value="time-series">Time-Series (TimeGAN)</option>
//           <option value="text">Text (GPT-2 + LoRA)</option>
//           <option value="image">Image (DCGAN - MNIST)</option>
//         </select>
//       </div>

//       {generationType !== 'image' && (
//         <div className="input-group">
//           <label>Number of Samples</label>
//           <input
//             type="number"
//             value={numSamples}
//             onChange={(e) => setNumSamples(parseInt(e.target.value))}
//             min="1"
//             max="10000"
//           />
//         </div>
//       )}

//       {generationType === 'image' && (
//         <div className="input-group">
//           <label>Number of Images (max 64)</label>
//           <input
//             type="number"
//             value={numSamples}
//             onChange={(e) => setNumSamples(Math.min(64, parseInt(e.target.value)))}
//             min="1"
//             max="64"
//           />
//         </div>
//       )}

//       {status && (
//         <div className={`status ${status.type}`}>
//           {status.message}
//         </div>
//       )}

//       {result && (
//         <div className="status success">
//           <p>Generated {result.num_samples || numSamples} samples</p>
//           <p>File ID: {result.file_id}</p>
//           <a
//             href={`http://localhost:8000/download/${result.file_id}`}
//             target="_blank"
//             rel="noopener noreferrer"
//             className="button button-secondary"
//             style={{ display: 'inline-block', marginTop: '10px' }}
//           >
//             Download Synthetic Data
//           </a>
//         </div>
//       )}

//       <button
//         className="button"
//         onClick={handleGenerate}
//         disabled={loading || (!uploadedFile && generationType !== 'image')}
//       >
//         {loading ? 'Generating...' : 'Generate Synthetic Data'}
//       </button>
//     </div>
//   );
// };

// export default GenerateSection;


import React, { useState } from 'react';
import { generateTabular, generateTimeSeries, generateImage } from '../services/api';

const GenerateSection = ({ uploadedFile, onGenerateSuccess }) => {
  const [generationType, setGenerationType] = useState('tabular');
  const [numSamples, setNumSamples] = useState(1000);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [result, setResult] = useState(null);
  const [topRows, setTopRows] = useState([]);

  const handleGenerate = async () => {
    if (!uploadedFile && generationType !== 'image') {
      setStatus({ type: 'error', message: 'Please upload a file first' });
      return;
    }

    setLoading(true);
    setStatus({ type: 'info', message: 'Generating synthetic data... This may take a while.' });
    setTopRows([]);

    try {
      let result;
      const fileId = uploadedFile?.fileId || 'mnist';

      switch (generationType) {
        case 'tabular':
          result = await generateTabular(fileId, numSamples);
          break;
        case 'time-series':
          result = await generateTimeSeries(fileId, numSamples);
          break;
        case 'image':
          result = await generateImage(numSamples);
          break;
        default:
          throw new Error('Invalid generation type');
      }

      setStatus({ type: 'success', message: 'Synthetic data generated successfully!' });
      setResult(result);
      onGenerateSuccess({
        fileId: result.file_id,
        type: generationType,
        numSamples: result.num_samples || numSamples,
      });

      // Fetch top 10 rows of generated CSV data (tabular/time-series)
      if (generationType !== 'image') {
        const generatedFile = await fetchGeneratedFile(result.file_id);
        setTopRows(generatedFile.slice(0, 10));
      }

    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Generation failed',
      });
    } finally {
      setLoading(false);
    }
  };

  // Fetch generated CSV file from backend and convert to JSON rows
  const fetchGeneratedFile = async (fileId) => {
    const response = await fetch(`http://localhost:8000/download/${fileId}`);
    const text = await response.text();
    const lines = text.split('\n').filter(line => line.trim() !== '');
    const headers = lines[0].split(',');
    const dataRows = lines.slice(1).map(line => {
      const values = line.split(',');
      const obj = {};
      headers.forEach((h, i) => { obj[h] = values[i] });
      return obj;
    });
    return dataRows;
  };

  return (
    <div className="card">
      <h2>Generate Synthetic Data</h2>

      {!uploadedFile && generationType !== 'image' && (
        <div className="status info">
          Please upload a file in the Upload Data tab first.
        </div>
      )}

      <div className="input-group">
        <label>Generation Type</label>
        <select value={generationType} onChange={(e) => setGenerationType(e.target.value)}>
          <option value="tabular">Tabular (CTGAN)</option>
          <option value="time-series">Time-Series (TimeGAN)</option>
          <option value="image">Image (DCGAN - MNIST)</option>
        </select>
      </div>

      {generationType !== 'image' && (
        <div className="input-group">
          <label>Number of Samples</label>
          <input
            type="number"
            value={numSamples}
            onChange={(e) => setNumSamples(parseInt(e.target.value))}
            min="1"
            max="10000"
          />
        </div>
      )}

      {generationType === 'image' && (
        <div className="input-group">
          <label>Number of Images (max 64)</label>
          <input
            type="number"
            value={numSamples}
            onChange={(e) => setNumSamples(Math.min(64, parseInt(e.target.value)))}
            min="1"
            max="64"
          />
        </div>
      )}

      {status && <div className={`status ${status.type}`}>{status.message}</div>}

      {result && (
        <div className="status success" style={{ marginTop: '10px' }}>
          <p>Generated {result.num_samples || numSamples} samples</p>
          <p>File ID: {result.file_id}</p>
          <a
            href={`http://localhost:8000/download/${result.file_id}`}
            target="_blank"
            rel="noopener noreferrer"
            className="button button-secondary"
            style={{ display: 'inline-block', marginTop: '10px' }}
          >
            Download Synthetic Data
          </a>
        </div>
      )}

      {/* Top 10 rows of generated data */}
      {topRows.length > 0 && (
        <div style={{ overflowX: 'auto', marginTop: '20px' }}>
          <h3>Top 10 Generated Rows</h3>
          <table style={{ borderCollapse: 'collapse', width: '100%' }}>
            <thead>
              <tr>
                {Object.keys(topRows[0]).map((col) => (
                  <th key={col} style={{ border: '1px solid #ddd', padding: '8px', whiteSpace: 'nowrap', textAlign: 'left' }}>
                    {col}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {topRows.map((row, idx) => (
                <tr key={idx}>
                  {Object.values(row).map((val, i) => (
                    <td key={i} style={{ border: '1px solid #ddd', padding: '8px', whiteSpace: 'nowrap' }}>
                      {val}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <button
        className="button"
        onClick={handleGenerate}
        disabled={loading || (!uploadedFile && generationType !== 'image')}
      >
        {loading ? 'Generating...' : 'Generate Synthetic Data'}
      </button>
    </div>
  );
};

export default GenerateSection;




