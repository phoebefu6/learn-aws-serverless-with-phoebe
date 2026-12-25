// Run: node --experimental-strip-types --test book.test.ts
// Against the worked answer: BOOK=./book.solution.ts node --experimental-strip-types --test book.test.ts
import assert from "node:assert/strict";
import { test } from "node:test";

const { book, explain } = await import(process.env.BOOK ?? "./book.ts");
const reply = (status: number, data: unknown) => async () => new Response(JSON.stringify(data), { status });

test("each status has its own words", () => {
  const all = [200, 400, 401, 409, 500].map((s) => explain(s, ["slot is required"]));
  assert.equal(new Set(all).size, 5);
  assert.match(all[1], /slot is required/);
  assert.equal(explain(502), explain(500));
});

test("it sends the token and the booking", async () => {
  let url = "", options: any = {};
  const send = async (u: any, o: any) => { url = u; options = o; return new Response("{}", { status: 200 }); };
  const answer = await book("https://api.example", "TOKEN", "Mill Lane", "2027-01-11T09:40", send);
  assert.equal(url, "https://api.example/bookings");
  assert.equal(options.method, "POST");
  assert.equal(new Headers(options.headers).get("authorization"), "Bearer TOKEN");
  assert.deepEqual(JSON.parse(options.body), { clinic: "Mill Lane", slot: "2027-01-11T09:40" });
  assert.equal(answer.ok, true);
});

test("a taken slot is not a success", async () => {
  const answer = await book("https://api.example", "T", "Mill Lane", "x", reply(409, { error: "slot is not free" }) as any);
  assert.deepEqual(answer, { ok: false, message: explain(409) });
});

test("no connection gives words, not a crash", async () => {
  const answer = await book("https://api.example", "T", "Mill Lane", "x", (async () => { throw new TypeError("offline"); }) as any);
  assert.equal(answer.ok, false);
  assert.ok(answer.message.length > 0);
});
