import type { Lens } from './types';
import { management } from './management';
import { security } from './security';
import { business } from './business';

// Order = order of the doors on the landing page after Engineering (which is the landing page itself).
export const lenses: Lens[] = [management, security, business];
export type { Lens, Beat } from './types';
export { securityControls } from './security';
