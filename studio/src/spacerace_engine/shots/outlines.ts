/**
 * Named map outlines for the map shot: { code: [lon, lat] rings }. To add a region, generate a file like
 * episodes/dc02_mercury/swStates.ts (Natural Earth, public domain) and register it here under a short name.
 */
import { SW_STATES } from '../episodes/dc02_mercury/swStates';

export type Outlines = Record<string, [number, number][][]>;

export const OUTLINES: Record<string, Outlines> = {
  'us-southwest': SW_STATES, // US-AZ, US-CA, US-ID, US-NV, US-OR, US-UT
};
