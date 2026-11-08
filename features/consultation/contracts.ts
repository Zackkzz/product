export const QUESTION_LIMIT = 1000;
export const DECISION_LIMIT = 1500;

export type Phase = "library" | "history" | "differentials" | "examination" | "investigations" | "debrief";
export type InferenceSource = "scx";
export type Message = { role: "owner" | "student"; text: string; source?: InferenceSource; messageId?: string };
export type Differential = { diagnosis: string; evidence: string };
export type Investigation = { id: string; label: string };
export type InvestigationResult = Investigation & { result: string };
export type Finding = { label: string; title: string; description: string };
export type CaseSummary = {
  id: string;
  name: string;
  species: string;
  breed: string;
  ageYears: number;
  sex: string;
  presentingConcern: string;
  openingStatement: string;
  suggestedQuestions: string[];
  investigations: Investigation[];
};
export type CaseData = CaseSummary & {
  attemptId: string;
  openingMessageId?: string;
  voiceEnabled?: boolean;
  inferenceModel: string | null;
  inferenceMode: string;
};
export type Score = { total: number; max: number; indicators: { label: string; met: boolean; analysis?: string; evidence?: { source: string; quote: string }[] }[] };
export type Feedback = { score: Score; teachingPoint: string; teachingCaveat: string; personalizedFeedback: string; feedbackSource: InferenceSource; coverageSource: InferenceSource };
