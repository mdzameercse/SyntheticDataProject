import React, { useState } from 'react';
import { uploadFile } from '../services/api';

const UploadSection = ({ onUploadSuccess }) => {
  const [file, setFile] = useState(null);
  const [dataType, setDataType] = useState('tabular');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState(null);
  const [topRows, setTopRows] = useState([]);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setStatus(null);
      setTopRows([]);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setStatus({ type: 'error', message: 'Please select a file' });
      return;
    }

    setLoading(true);
    setStatus({ type: 'info', message: 'Uploading file...' });

    try {
      const result = await uploadFile(file, dataType);
      setStatus({ type: 'success', message: 'File uploaded successfully!' });
      onUploadSuccess({
        fileId: result.file_id,
        filepath: result.filepath,
        metadata: result.metadata,
        dataType: dataType,
      });

      // Show top 20 rows
      const rows = await fetchTopRows(result.filepath);
      setTopRows(rows);

    } catch (error) {
      setStatus({
        type: 'error',
        message: error.response?.data?.detail || 'Upload failed',
      });
    } finally {
      setLoading(false);
    }
  };

  // Fetch top 20 rows from CSV using browser FileReader
  const fetchTopRows = async (filepath) => {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = (e) => {
        const text = e.target.result;
        const lines = text.split('\n');
        const headers = lines[0].split(',');
        const dataRows = lines.slice(1, 11).map(line => {
          const values = line.split(',');
          const obj = {};
          headers.forEach((h, i) => { obj[h] = values[i] });
          return obj;
        });
        resolve(dataRows);
      };
      reader.readAsText(file);
    });
  };

  return (
    <div className="card">
      <h2>Upload Dataset</h2>
      
      <div className="input-group">
        <label>Data Type</label>
        <select value={dataType} onChange={(e) => setDataType(e.target.value)}>
          <option value="tabular">Tabular (CSV)</option>
          <option value="time-series">Time-Series (CSV)</option>
          <option value="image">Image (CSV of flattened pixels)</option>
        </select>
      </div>

      <div className="file-upload" onClick={() => document.getElementById('file-input').click()}>
        <input
          id="file-input"
          type="file"
          accept=".csv"
          onChange={handleFileChange}
        />
        {file ? (
          <div>
            <p>Selected: {file.name}</p>
            <p>Size: {(file.size / 1024).toFixed(2)} KB</p>
          </div>
        ) : (
          <div>
            <p>Click to select file</p>
            <p style={{ fontSize: '0.9em', color: '#666', marginTop: '10px' }}>
              CSV files only
            </p>
          </div>
        )}
      </div>

      {status && <div className={`status ${status.type}`}>{status.message}</div>}

      <button className="button" onClick={handleUpload} disabled={loading || !file}>
        {loading ? 'Uploading...' : 'Upload File'}
      </button>

      {topRows.length > 0 && (
        <div style={{ overflowX: 'auto', marginTop: '20px' }}>
          <h3>Top 10 Rows</h3>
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
    </div>
  );
};

export default UploadSection;

// import React, { useState } from 'react';
// import { uploadFile } from '../services/api';

// const UploadSection = ({ onUploadSuccess }) => {
//   const [files, setFiles] = useState([]);
//   const [dataType, setDataType] = useState('tabular');
//   const [loading, setLoading] = useState(false);
//   const [status, setStatus] = useState(null);
//   const [topRows, setTopRows] = useState([]);
//   const [imagePreviews, setImagePreviews] = useState([]);

//   const handleFileChange = (e) => {
//     const selectedFiles = Array.from(e.target.files);
//     setFiles(selectedFiles);
//     setStatus(null);
//     setTopRows([]);
//     setImagePreviews([]);

//     if (dataType === 'image') {
//       const previews = selectedFiles.map((file) =>
//         URL.createObjectURL(file)
//       );
//       setImagePreviews(previews);
//     }
//   };

//   const handleUpload = async () => {
//     if (files.length === 0) {
//       setStatus({ type: 'error', message: 'Please select file(s)' });
//       return;
//     }

//     setLoading(true);
//     setStatus({ type: 'info', message: 'Uploading...' });

//     try {
//       const result = await uploadFile(files, dataType);

//       setStatus({ type: 'success', message: 'Upload successful' });

//       onUploadSuccess({
//         fileId: result.file_id || result.image_ids,
//         dataType,
//       });

//       // CSV preview only
//       if (dataType !== 'image') {
//         const reader = new FileReader();
//         reader.onload = (e) => {
//           const lines = e.target.result.split('\n');
//           if (lines.length < 2) return;

//           const headers = lines[0].split(',');
//           const rows = lines.slice(1, 11).map((line) => {
//             const values = line.split(',');
//             const obj = {};
//             headers.forEach((h, i) => {
//               obj[h] = values[i];
//             });
//             return obj;
//           });
//           setTopRows(rows);
//         };
//         reader.readAsText(files[0]);
//       }

//     } catch (error) {
//       // 🔥 SAFE ERROR HANDLING (NO REACT CRASH)
//       let message = 'Upload failed';

//       const detail = error?.response?.data?.detail;

//       if (typeof detail === 'string') {
//         message = detail;
//       } else if (Array.isArray(detail)) {
//         message = detail.map((d) => d.msg).join(', ');
//       } else if (typeof detail === 'object' && detail !== null) {
//         message = detail.msg || JSON.stringify(detail);
//       }

//       setStatus({ type: 'error', message });
//     } finally {
//       setLoading(false);
//     }
//   };

//   return (
//     <div className="card">
//       <h2>Upload Dataset</h2>

//       <div className="input-group">
//         <label>Data Type</label>
//         <select
//           value={dataType}
//           onChange={(e) => {
//             setDataType(e.target.value);
//             setFiles([]);
//             setTopRows([]);
//             setImagePreviews([]);
//             setStatus(null);
//           }}
//         >
//           <option value="tabular">Tabular (CSV)</option>
//           <option value="time-series">Time-Series (CSV)</option>
//           <option value="image">Image Dataset</option>
//         </select>
//       </div>

//       <input
//         type="file"
//         multiple={dataType === 'image'}
//         accept={dataType === 'image' ? 'image/*' : '.csv'}
//         onChange={handleFileChange}
//       />

//       {status && (
//         <div className={`status ${status.type}`}>
//           {status.message}
//         </div>
//       )}

//       <button
//         className="button"
//         onClick={handleUpload}
//         disabled={loading}
//       >
//         {loading ? 'Uploading...' : 'Upload'}
//       </button>

//       {/* CSV Preview */}
//       {topRows.length > 0 && (
//         <div style={{ marginTop: '20px', overflowX: 'auto' }}>
//           <h3>Top 10 Rows</h3>
//           <table style={{ width: '100%', borderCollapse: 'collapse' }}>
//             <thead>
//               <tr>
//                 {Object.keys(topRows[0]).map((h) => (
//                   <th
//                     key={h}
//                     style={{ border: '1px solid #ddd', padding: '8px' }}
//                   >
//                     {h}
//                   </th>
//                 ))}
//               </tr>
//             </thead>
//             <tbody>
//               {topRows.map((row, i) => (
//                 <tr key={i}>
//                   {Object.values(row).map((val, j) => (
//                     <td
//                       key={j}
//                       style={{ border: '1px solid #ddd', padding: '8px' }}
//                     >
//                       {val}
//                     </td>
//                   ))}
//                 </tr>
//               ))}
//             </tbody>
//           </table>
//         </div>
//       )}

//       {/* Image Preview */}
//       {dataType === 'image' && imagePreviews.length > 0 && (
//         <div style={{ marginTop: '20px' }}>
//           <h3>Image Preview</h3>
//           <div
//             style={{
//               display: 'grid',
//               gridTemplateColumns: 'repeat(5, 1fr)',
//               gap: '10px',
//             }}
//           >
//             {imagePreviews.map((src, i) => (
//               <img
//                 key={i}
//                 src={src}
//                 alt="preview"
//                 style={{ width: '100%', borderRadius: '6px' }}
//               />
//             ))}
//           </div>
//         </div>
//       )}
//     </div>
//   );
// };

// export default UploadSection;
