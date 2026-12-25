// The booking page: sign in, choose a time, book. Compiled to app.js, which the browser runs.
import { book } from "./book.ts";

type Config = { api: string; client: string; region: string };

const find = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const say = (text: string) => { find("say").textContent = text; };
let token = ""; // kept in memory only, so it is gone when the page closes

async function signIn(config: Config, name: string, password: string): Promise<boolean> {
  const answer = await fetch(`https://cognito-idp.${config.region}.amazonaws.com/`, {
    method: "POST",
    headers: { "content-type": "application/x-amz-json-1.1", "x-amz-target": "AWSCognitoIdentityProviderService.InitiateAuth" },
    body: JSON.stringify({ AuthFlow: "USER_PASSWORD_AUTH", ClientId: config.client, AuthParameters: { USERNAME: name, PASSWORD: password } }),
  });
  if (!answer.ok) return false;
  token = (await answer.json()).AuthenticationResult?.AccessToken ?? "";
  return token !== "";
}

async function start(): Promise<void> {
  const found = await fetch("config.json");
  if (!found.ok) { say("config.json is missing. Run: source names.sh"); return; }
  const config: Config = await found.json();

  find<HTMLFormElement>("sign-in").addEventListener("submit", async (event) => {
    event.preventDefault();
    const password = find<HTMLInputElement>("password");
    const ok = await signIn(config, find<HTMLInputElement>("name").value, password.value).catch(() => false);
    password.value = "";
    find("booking").hidden = !ok;
    say(ok ? "You are signed in. Choose a time." : "The name or password is not right.");
  });

  find<HTMLFormElement>("booking").addEventListener("submit", async (event) => {
    event.preventDefault();
    say("One moment...");
    const answer = await book(config.api, token, find<HTMLSelectElement>("clinic").value, find<HTMLInputElement>("slot").value);
    say(answer.message);
  });
}

void start();
