// dawitsh.dev brief form. The site posts the form here; this Worker checks it and emails it
// to Dawit through Cloudflare Email Routing. The folder name starts with "_" so GitHub Pages
// doesn't publish it. Nothing secret lives in this file. Set these in Cloudflare instead:
//   SEND_EMAIL        a "Send email" binding (Email Routing has to be on for dawitsh.dev)
//   TO                a secret: the verified address that receives the briefs
//   TURNSTILE_SECRET  optional secret: when set, every form must pass a Turnstile check
import { EmailMessage } from "cloudflare:email";

const FROM = "forms@dawitsh.dev";
const SITE = "https://dawitsh.dev";
const ORIGINS = ["https://dawitsh.dev", "https://www.dawitsh.dev", "http://localhost:8765"];
const LIMITS = { name: 120, email: 200, company: 160, website: 300, need: 80, volume: 40, message: 5000 };
const EMAIL_RE = /^[^\s@<>()",;:\\]+@[^\s@<>()",;:\\]+\.[A-Za-z]{2,}$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    const cors = ORIGINS.includes(origin) ? { "Access-Control-Allow-Origin": origin, Vary: "Origin" } : {};

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: {
          ...cors,
          "Access-Control-Allow-Methods": "POST, OPTIONS",
          "Access-Control-Allow-Headers": "Content-Type, Accept",
          "Access-Control-Max-Age": "86400",
        },
      });
    }
    if (url.pathname !== "/brief") return new Response("Not found", { status: 404 });
    if (request.method !== "POST") return new Response("Send the form with POST.", { status: 405, headers: { Allow: "POST, OPTIONS" } });
    if (origin && !ORIGINS.includes(origin)) return reply(request, cors, 403, "This form only takes briefs from dawitsh.dev.");

    let data;
    try {
      data = await readForm(request);
    } catch {
      return reply(request, cors, 400, "The form didn't come through. Please try again.");
    }

    // Spam traps: a hidden field people never see, and forms sent faster than a person types.
    // Both get a normal "sent" answer so bots learn nothing, but nothing is emailed.
    if (data.get("company_url")) return reply(request, cors, 200, "ok");
    const started = Number(data.get("t") || 0);
    if (started && Date.now() - started < 3000) return reply(request, cors, 200, "ok");

    if (env.TURNSTILE_SECRET) {
      const passed = await turnstileOk(env.TURNSTILE_SECRET, data.get("cf-turnstile-response"), request.headers.get("CF-Connecting-IP"));
      if (!passed) return reply(request, cors, 403, "The spam check didn't pass. Please reload the page and try again.");
    }

    const f = {};
    for (const [key, max] of Object.entries(LIMITS)) f[key] = clean(data.get(key), max);
    if (!f.name || !f.message || !EMAIL_RE.test(f.email)) {
      return reply(request, cors, 422, "Please add your name, a working email and a few words about the ad.");
    }
    if (!env.TO || !env.SEND_EMAIL) return reply(request, cors, 503, "The form isn't switched on yet.");

    try {
      await env.SEND_EMAIL.send(new EmailMessage(FROM, env.TO, mime(f, env.TO)));
    } catch (e) {
      console.error("send failed", e);
      return reply(request, cors, 502, "The brief couldn't be sent just now.");
    }
    return reply(request, cors, 200, "ok");
  },
};

// The site sends FormData; anything else that posts JSON works too.
async function readForm(request) {
  const type = request.headers.get("Content-Type") || "";
  if (type.includes("application/json")) {
    const body = await request.json();
    return new Map(Object.entries(body).map(([k, v]) => [k, String(v ?? "")]));
  }
  const form = await request.formData();
  return new Map([...form.entries()].map(([k, v]) => [k, typeof v === "string" ? v : ""]));
}

function clean(value, max) {
  return String(value ?? "").replace(/\r\n?/g, "\n").replace(/[^\S\n]+/g, " ").trim().slice(0, max);
}

// Pages that post with JavaScript get JSON. A plain form post (no JavaScript) goes back to the site.
function reply(request, cors, status, message) {
  const ok = status === 200;
  if ((request.headers.get("Accept") || "").includes("application/json")) {
    return new Response(JSON.stringify({ ok, message: ok ? "Thanks, your brief is in. I'll reply by email." : message }), {
      status,
      headers: { ...cors, "Content-Type": "application/json; charset=utf-8" },
    });
  }
  return Response.redirect(`${SITE}/?brief=${ok ? "sent" : "error"}#contact`, 303);
}

async function turnstileOk(secret, token, ip) {
  if (!token) return false;
  const body = new FormData();
  body.append("secret", secret);
  body.append("response", token);
  if (ip) body.append("remoteip", ip);
  const res = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body });
  const out = await res.json().catch(() => ({}));
  return out.success === true;
}

// ---------- The email ----------
function b64(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin);
}

// Header words go out base64-encoded, so accents and emoji survive and nobody can add headers.
const word = (text) => `=?UTF-8?B?${b64(text.replace(/[\r\n]+/g, " "))}?=`;

function mime(f, to) {
  const when = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Africa/Addis_Ababa", dateStyle: "medium", timeStyle: "short",
  }).format(new Date());
  const lines = [
    "New brief from dawitsh.dev",
    "",
    `Name: ${f.name}`,
    `Email: ${f.email}`,
    f.company ? `Brand: ${f.company}` : null,
    f.website ? `Website or ad: ${f.website}` : null,
    f.need ? `What they need: ${f.need}` : null,
    f.volume ? `Ads a month: ${f.volume}` : null,
    "",
    "Message:",
    f.message,
    "",
    "Reply to this email to answer them directly.",
    `Sent ${when} (Addis Ababa time).`,
  ].filter((l) => l !== null);
  const body = b64(lines.join("\r\n")).replace(/.{76}/g, "$&\r\n");
  const subject = `New brief from ${f.name}${f.company ? ` (${f.company})` : ""}`;
  return [
    `From: ${word("dawitsh.dev brief form")} <${FROM}>`,
    `To: <${to}>`,
    `Reply-To: ${word(f.name)} <${f.email}>`,
    `Subject: ${word(subject)}`,
    `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@dawitsh.dev>`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=utf-8",
    "Content-Transfer-Encoding: base64",
    "",
    body,
  ].join("\r\n");
}
