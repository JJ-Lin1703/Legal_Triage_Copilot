export interface ApiResponse<T> {
  success: boolean
  data: T
  message: string
}

export interface ProjectStat {
  value: string
  unit: string
  label: string
  note: string
}

export interface Innovation {
  index: string
  title: string
  content: string
}

export interface RoadmapItem {
  phase: string
  time: string
  title: string
  content: string
}

export interface ProjectOverview {
  title: string
  short_title: string
  subtitle: string
  institution: string
  program: string
  discipline: string
  leader: string
  advisor: string
  period: string
  description: string
  keywords: string[]
  stats: ProjectStat[]
  innovations: Innovation[]
  roadmap: RoadmapItem[]
  outcomes: string[]
  disclaimer: string
}

export interface DutyItem {
  id: string
  code: string
  title: string
  nature: string
  nature_label: string
  convertibility: number
  summary: string
  note: string
  citation_id: string
}

export interface DutyLayer {
  id: string
  index: string
  name: string
  subtitle: string
  question: string
  summary: string
  conversion: number
  conversion_label: string
  principle: string
  items: DutyItem[]
}

export interface ReviewStep {
  id: string
  index: string
  name: string
  en: string
  question: string
  description: string
  output: string
  detail: string
}

export interface Scenario {
  id: string
  name: string
  description: string
  risk: string
  risk_label: string
}

export interface LossType {
  id: string
  name: string
  description: string
  tag: string
}

export interface ForeseeabilityOption {
  id: string
  name: string
  description: string
}

export interface TechMeasure {
  id: string
  name: string
  short: string
  description: string
  weight: number
}

export interface TriageOptions {
  scenarios: Scenario[]
  loss_types: LossType[]
  foreseeability_options: ForeseeabilityOption[]
  duty_layers: DutyLayer[]
  tech_measures: TechMeasure[]
  review_steps: ReviewStep[]
  scenario_thresholds: Record<string, number>
  scenario_weights: Record<string, Record<string, number>>
}

export type ScenarioId = 'education' | 'medical' | 'finance' | 'legal' | 'general'
export type LossTypeId = 'pure_economic' | 'rights_infringement' | 'mixed'
export type PromptLevel = 'none' | 'general' | 'prominent'
export type ForeseeabilityLevel = 'high' | 'medium' | 'low'

export interface ContractSelection {
  accuracy_notice: boolean
  risk_warning: boolean
  liability_limit: boolean
  service_commitment: boolean
}

export interface TechSelection {
  retrieval_augmented: boolean
  source_citation: boolean
  confidence_signal: boolean
  human_review: boolean
  fact_check: boolean
  prominent_disclaimer: boolean
  content_label: boolean
  red_team: boolean
}

export interface RelianceInfo {
  user_relied: boolean
  verification_possible: boolean
  prompted: PromptLevel
}

export interface CausationInfo {
  foreseeability: ForeseeabilityLevel
  intervening_factor: boolean
}

export interface TriageRequest {
  case_name: string
  scenario: ScenarioId
  loss_type: LossTypeId
  loss_amount: number | null
  loss_description: string
  statutory_ids: string[]
  contract: ContractSelection
  tech: TechSelection
  reliance: RelianceInfo
  causation: CausationInfo
  notes: string
}

export type ChecklistStatus = 'satisfied' | 'partial' | 'missing'
export type VerdictTone = 'fault' | 'doubt' | 'clear'

export interface Verdict {
  code: 'established' | 'doubting' | 'not_established'
  label: string
  summary: string
  confidence: number
  tone: VerdictTone
}

export interface DimensionScore {
  key: string
  label: string
  value: number
  stance: string
  note: string
}

export interface DutyRow {
  id: string
  layer: string
  layer_name: string
  code: string
  title: string
  nature_label: string
  convertibility: number
  converted: boolean
  invoked: boolean
  note: string
}

export interface ChecklistItem {
  id: string
  step: 'loss' | 'duty' | 'breach' | 'causation'
  step_label: string
  item: string
  status: ChecklistStatus
  note: string
  basis: string
}

export interface ReasoningStep {
  step: string
  index: string
  title: string
  text: string
  conclusion: string
}

export interface Citation {
  id: string
  title: string
  source: string
  category: string
  snippet: string
}

export interface TechGap {
  id: string
  name: string
  weight: number
  adopted: boolean
}

export interface TriageReport {
  report_id: string
  generated_at: string
  case_name: string
  framework_version: string
  verdict: Verdict
  dimensions: DimensionScore[]
  duty_matrix: DutyRow[]
  tech_coverage: {
    score: number
    threshold: number
    gaps: TechGap[]
  }
  checklist: ChecklistItem[]
  checklist_summary: Record<ChecklistStatus, number>
  reasoning: ReasoningStep[]
  citations: Citation[]
  risk_notes: string[]
  disclaimer: string
}

export interface SearchHit {
  id: string
  title: string
  category: string
  category_label: string
  source: string
  article: string
  tags: string[]
  summary: string
  snippet: string
  score: number
  related_step: string
}

export interface SearchResponse {
  query: string
  category: string
  total: number
  took_ms: number
  hits: SearchHit[]
  suggested_queries: string[]
}

export interface KnowledgeStats {
  total: number
  counts: Record<string, number>
  categories: { id: string; name: string }[]
  suggested_queries: string[]
  engine: string
}

export interface KnowledgeDoc {
  id: string
  title: string
  category: string
  category_label: string
  source: string
  article: string
  tags: string[]
  summary: string
  content: string
  key_points: string[]
  related_step: string
  citation: string
}

export interface CaseSection {
  id: string
  index: string
  title: string
  content: string
}

export interface FeaturedCase {
  id: string
  badge: string
  title: string
  court: string
  date: string
  cause: string
  gist: string
  holding: string
  sections: CaseSection[]
  quotes: { text: string; note: string }[]
  three_layers: { layer: string; content: string }[]
  checklist: string[]
}

export interface CaseSample {
  id: string
  badge: string
  title: string
  court: string
  date: string
  tags: string[]
  summary: string
  result: string
  tone: VerdictTone
  dimensions: Record<string, string>
}

export interface CaseList {
  featured: FeaturedCase
  samples: CaseSample[]
}
