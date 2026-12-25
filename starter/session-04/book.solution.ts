// Session 4, second build: the part of the booking page that calls your function.
// TypeScript is JavaScript with types: "clinic: string" means that clinic must be text.
// The page around it (sign-in, form, messages) is in lab/web/app.ts.

export type Answer = { ok: boolean; message: string };

/** Turn a status code from session 1 into words for the patient. */
export function explain(status: number, problems: string[] = []): string {
  if (status === 200) return "Booked. A text message will follow.";
  if (status === 400) return "Please check: " + problems.join(", ");
  if (status === 401) return "Please sign in again.";
  if (status === 409) return "That time has just been taken. Please choose another.";
  return "Something went wrong on our side. Please call the clinic.";
}

/** Send one booking. `send` is the browser's fetch, or a stand-in during tests. Never throws. */
export async function book(api: string, token: string, clinic: string, slot: string, send: typeof fetch = fetch): Promise<Answer> {
  try {
    const answer = await send(api + "/bookings", {
      method: "POST",
      headers: { "content-type": "application/json", authorization: "Bearer " + token },
      body: JSON.stringify({ clinic, slot }),
    });
    const data = await answer.json().catch(() => ({}));
    return { ok: answer.ok, message: explain(answer.status, data.problems ?? []) };
  } catch {
    return { ok: false, message: "We could not reach the clinic. Please check your connection." };
  }
}
