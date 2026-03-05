import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const uploadFile = async (file, dataType) => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("data_type", dataType);

  const response = await api.post("/upload/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });

  return response.data;
};

export const generateTabular = async (
  fileId,
  numSamples = 1000,
  config = null
) => {
  const response = await api.post("/generate/tabular", {
    file_id: fileId,
    num_samples: numSamples,
    config: config,
  });

  return response.data;
};

export const generateTimeSeries = async (
  fileId,
  numSamples = 1000,
  config = null
) => {
  const response = await api.post("/generate/time-series", {
    file_id: fileId,
    num_samples: numSamples,
    config: config,
  });

  return response.data;
};

export const generateText = async (
  fileId,
  numSamples = 1000,
  config = null
) => {
  const response = await api.post("/generate/text", {
    file_id: fileId,
    num_samples: numSamples,
    config: config,
  });

  return response.data;
};

export const generateImage = async (fileId, numSamples = 1000, config = null) => {
  const response = await api.post("/generate/image", {
    file_id: fileId,
    num_samples: numSamples,
    config: config,
  });

  return response.data;
};

export const autoTunePrivacy = async (
  fileId,
  dataType,
  modelType,
  targetColumn = null
) => {
  const response = await api.post("/privacy/auto-tune", {
    file_id: fileId,
    data_type: dataType,
    model_type: modelType,
    target_column: targetColumn,
  });

  return response.data;
};

export const getEvaluationMetrics = async (
  fileId,
  syntheticFileId,
  targetColumn = null
) => {
  const response = await api.get("/evaluation/metrics", {
    params: {
      file_id: fileId,
      synthetic_file_id: syntheticFileId,
      target_column: targetColumn,
    },
  });

  return response.data;
};

export const downloadFile = (fileId) => {
  return `${API_BASE_URL}/download/${fileId}`;
};

export default api;
