// ---------------------------------------------------------------------------
// Layer8 Operator — Shared Types
// ---------------------------------------------------------------------------

export type IntentType =
  | "query"
  | "command"
  | "analysis"
  | "remediation"
  | "report"
  | "coordination";

export type ModeType =
  | "interactive"
  | "autonomous"
  | "shadow"
  | "maintenance";

export type RiskScore = "low" | "medium" | "high" | "critical";

export type AuthorityLevel =
  | "readonly"
  | "suggest"
  | "execute"
  | "override";

export type ServiceStatus =
  | "healthy"
  | "degraded"
  | "unhealthy"
  | "unknown"
  | "maintenance";

export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system" | "tool";
  content: string;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface ChatResponse {
  message: ChatMessage;
  intent: IntentType;
  mode: ModeType;
  riskScore: RiskScore;
  authorityLevel: AuthorityLevel;
  suggestedActions?: string[];
  traceId: string;
}

export interface AuditEvent {
  id: string;
  traceId: string;
  actor: string;
  action: string;
  resource: string;
  status: "allowed" | "denied" | "error";
  authorityLevel: AuthorityLevel;
  riskScore: RiskScore;
  timestamp: string;
  metadata?: Record<string, unknown>;
}

export interface OperationalMemory {
  id: string;
  traceId: string;
  sessionId: string;
  category: "conversation" | "action" | "observation" | "decision" | "alert";
  content: string;
  importance: number;
  embeddingsId?: string;
  createdAt: string;
  expiresAt?: string;
}

export interface ConsoleState {
  mode: ModeType;
  intent: IntentType;
  riskThreshold: RiskScore;
  authority: AuthorityLevel;
  activeServices: Array<{
    name: string;
    status: ServiceStatus;
    lastChecked: string;
  }>;
  operationalContext: Record<string, unknown>;
}
