import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const profilesApi = {
  list: () => api.get('/profiles').then(r => r.data) as Promise<any[]>,
  create: (data: any) => api.post('/profiles', data).then(r => r.data),
  get: (id: number) => api.get(`/profiles/${id}`).then(r => r.data),
  update: (id: number, data: any) => api.put(`/profiles/${id}`, data).then(r => r.data),
  setResumePath: (id: number, resumePath: string) =>
    api.put(`/profiles/${id}/resume-path`, { resume_path: resumePath }).then(r => r.data),
  uploadResume: (id: number, file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post(`/profiles/${id}/resume`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }).then(r => r.data)
  },
}

export const applicationsApi = {
  list: () => api.get('/applications').then(r => r.data),
  get: (id: number) => api.get(`/applications/${id}`).then(r => r.data),
}

export const pipelineApi = {
  run: (jobId: number, profileId: number) =>
    api.post('/pipeline/run', { job_id: jobId, profile_id: profileId }).then(r => r.data),
  approve: (appId: number, overrides: Record<string, string>) =>
    api.post(`/pipeline/${appId}/approve`, overrides).then(r => r.data),
}

export const jobsApi = {
  create: (url: string) => api.post('/jobs', { url }).then(r => r.data),
}

export const settingsApi = {
  get: () => api.get('/settings').then(r => r.data),
  update: (data: { openai_api_key?: string; confidence_threshold_warn?: number; confidence_threshold_block?: number }) =>
    api.post('/settings', data).then(r => r.data),
}
