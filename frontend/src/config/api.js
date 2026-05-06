const API_CONFIG = {
  LOGIN_SERVICE: {
    BASE_URL: '/api-proxy/login-service',
    LOGIN: '/login',
    REGISTER: '/register'
  },
  PAPER_MARKING_SERVICE: {
    BASE_URL: '/api-proxy/paper-marking-service',
    CORRECT: '/correct'
  },
  PAPER_COMPOSITION_SERVICE: {
    BASE_URL: '/api-proxy/paper-composition-service',
    GENERATE_QUIZ: '/generate_quiz'
  },
  ACHIEVEMENT_ANALYSIS_SERVICE: {
    BASE_URL: '/api-proxy/achievement-analysis-service',
    ANALYZE: '/analyze'
  },
  CODE_CORRECTION_SERVICE: {
    BASE_URL: '/api-proxy/code-correction-service',
    REVIEW_CODE: '/review_code',
    ENDPOINTS: {
      CHAT: '/api/mentor/chat',
      EXPLAIN: '/api/mentor/explain',
      PROMPT_CHECK: '/api/mentor/prompt_check',
      RESET: '/api/mentor/reset',
      HEALTH: '/health'
    }
  },
  PROMPT_ARENA_SERVICE: {
    BASE_URL: '/api-proxy/prompt-arena-service',
    ENDPOINTS: {
      NEW_QUEST: '/api/prompt_arena/new_quest',
      SIMULATE: '/api/prompt_arena/simulate',
      JUDGE: '/api/prompt_arena/judge',
      HEALTH: '/api/prompt_arena/health'
    }
  },
  STUDY_ASSISTANT_SERVICE: {
    BASE_URL: '/api-proxy/study-assistant-service',
    ENDPOINTS: {
      ASK: '/api/study_assistant/ask',
      HEALTH: '/api/study_assistant/health'
    }
  }
}

export function getApiUrl(service, endpoint) {
  const serviceConfig = API_CONFIG[service]
  if (!serviceConfig) {
    console.error(`Unknown service: ${service}`)
    return ''
  }
  return `${serviceConfig.BASE_URL}${serviceConfig.ENDPOINTS ? serviceConfig.ENDPOINTS[endpoint] : endpoint}`
}

export function getServiceUrl(serviceName) {
  const service = API_CONFIG[serviceName]
  if (!service) {
    console.error(`Unknown service: ${serviceName}`)
    return ''
  }
  return service.BASE_URL
}

export default API_CONFIG
