export type ExpressionType = 'original' | 'critical' | 'translation' | 'commentary';
export type LicenseStatus = 'public_domain' | 'open_license' | 'restricted' | 'owned_unverified';
export type Verification = 'VERBATIM_OK' | 'NOT_FOUND';

export interface EvidenceHit {
  urn: string;
  logical_passage: string;
  expression_id: string;
  expression_type: ExpressionType;
  language: string;
  license_status: LicenseStatus;
  work_title: string;
  translator: string | null;
  license_evidence: string;
  quote: string;
  char_start: number;
  char_end: number;
  verification: Verification;
  counterparts: EvidenceHit[];
}

export interface QueryGroup {
  route: string;
  hits: EvidenceHit[];
}

export interface QuerySuccess {
  status: 'ok';
  degraded: boolean;
  groups: QueryGroup[];
  conflict_note: string | null;
}

export interface QueryRefusal {
  status: 'refusal';
  reason: string;
  message: string;
  gap_recorded: boolean;
}

export type QueryResponse = QuerySuccess | QueryRefusal;

export interface ContextPassage {
  logical_passage: string;
  body: string;
  char_start: number;
  char_end: number;
}

export interface ContextResponse {
  expression_id: string;
  logical_passage: string;
  highlight: { start: number | null; end: number | null };
  passages: ContextPassage[];
}
