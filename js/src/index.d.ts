export declare const API_URL: string;
export declare const REDEEM_URL: string;
export declare const DEFAULT_MAX_AGE: number;

export type Region = "America" | "Europe" | "Asia" | "TW/HK/MO";

export interface ActiveCode {
  code: string;
  /** For example "Polychrome ×60, Denny ×6,666" */
  rewards: string;
  polychromes: number;
  /** YYYY-MM-DD, the day the code was first seen */
  discoveredDate: string | null;
  /** ISO time or date, only when a source states it */
  expiresAt: string | null;
  /** Servers the code is limited to; empty means every server */
  regions: Region[];
  /** Set when the code was test-redeemed on a real account */
  verified: { at: string; server: string } | null;
  sources: string[];
  /** Official redemption page with the code filled in */
  redeemUrl: string;
}

export interface ExpiredCode {
  code: string;
  rewards: string;
  polychromes: number;
  discoveredDate: string | null;
  expiredDate: string | null;
  sources: string[];
}

export interface Codes {
  active: ActiveCode[];
  expired: ExpiredCode[];
  totalPolychromes: number;
  updatedAt: Date | null;
}

export interface Options {
  /** How long a cached answer is reused, in ms. Default 5 minutes; 0 always fetches. */
  maxAge?: number;
  url?: string;
  fetch?: typeof fetch;
  signal?: AbortSignal;
}

export declare function getCodes(options?: Options): Promise<Codes>;
export declare function getActiveCodes(options?: Options & { region?: Region }): Promise<ActiveCode[]>;
export declare function getExpiredCodes(options?: Options): Promise<ExpiredCode[]>;
export declare function redeemUrl(code: string): string;
export declare function parse(raw: unknown): Codes;
export declare function clearCache(): void;
