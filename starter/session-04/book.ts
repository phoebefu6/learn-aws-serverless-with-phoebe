// Session 4, second build: the part of the booking page that calls your function.
// TypeScript is JavaScript with types: "clinic: string" means that clinic must be text.
// The page around it (sign-in, form, messages) is in lab/web/app.ts.

export type Answer = { ok: boolean; message: string };

/** Turn a status code from session 1 into words for the patient. */
export function explain(status: number, problems: string[] = []): string {
  // TODO: one sentence each for 200, 400 (list the problems), 401, 409, and anything else
  throw new Error("not written yet");
}

/** Send one booking. `send` is the browser's fetch, or a stand-in during tests. Never throws. */
export async function book(api: string, token: string, clinic: string, slot: string, send: typeof fetch = fetch): Promise<Answer> {
  // TODO: POST {clinic, slot} as JSON to api + "/bookings", with the header authorization: "Bearer " + token
  throw new Error("not written yet");
}
