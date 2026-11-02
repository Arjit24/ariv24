// Contact form relay for ariv24.com. The Django app POSTs each message here with a shared secret, and the
// Worker emails it to TO_ADDRESS through Cloudflare Email Routing (send_email binding). The binding only
// delivers to verified destination addresses, so this can't be used to mail anyone else. Nothing is stored
// or logged.
import { EmailMessage } from "cloudflare:email";

const MAX_FIELD = 6000;

// One header line: strip CR/LF so a value can't add headers, and encode non-ASCII (RFC 2047).
function header(value) {
  const clean = String(value).replace(/[\r\n]+/g, " ").trim();
  if (/^[\x20-\x7e]*$/.test(clean)) return clean;
  const bytes = new TextEncoder().encode(clean);
  return `=?UTF-8?B?${btoa(String.fromCharCode(...bytes))}?=`;
}

function base64Lines(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/.{1,76}/g, "$&\r\n");
}

export function buildRaw({ from, to, replyTo, subject, text }) {
  const domain = from.split("@")[1];
  return [
    `From: Ariv24 contact form <${from}>`,
    `To: ${to}`,
    `Reply-To: ${header(replyTo)}`,
    `Subject: ${header(subject)}`,
    `Date: ${new Date().toUTCString()}`,
    `Message-ID: <${crypto.randomUUID()}@${domain}>`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=utf-8",
    "Content-Transfer-Encoding: base64",
    "",
    base64Lines(text),
  ].join("\r\n");
}

// Constant-time comparison for the shared secret.
function sameSecret(a, b) {
  if (!a || !b || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

const EMAIL_RE = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+$/;

export default {
  async fetch(request, env) {
    if (request.method !== "POST") return new Response("Method not allowed", { status: 405 });
    const auth = request.headers.get("Authorization") || "";
    if (!sameSecret(auth.replace(/^Bearer /, ""), env.CONTACT_SECRET)) {
      return new Response("Unauthorized", { status: 401 });
    }

    let data;
    try {
      data = await request.json();
    } catch {
      return new Response("Bad request", { status: 400 });
    }
    const { subject, text, reply_to: replyTo } = data || {};
    if (
      typeof subject !== "string" || typeof text !== "string" || typeof replyTo !== "string" ||
      !subject || !text || subject.length > 200 || text.length > MAX_FIELD || !EMAIL_RE.test(replyTo)
    ) {
      return new Response("Bad request", { status: 400 });
    }

    const raw = buildRaw({ from: env.FROM_ADDRESS, to: env.TO_ADDRESS, replyTo, subject, text });
    try {
      await env.SEND.send(new EmailMessage(env.FROM_ADDRESS, env.TO_ADDRESS, raw));
    } catch {
      return new Response("Send failed", { status: 502 });
    }
    return new Response(null, { status: 204 });
  },
};
