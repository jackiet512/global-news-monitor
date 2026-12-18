import { WorkerEntrypoint } from "cloudflare:workers";
import core from "./index.js";

const paths = new Map([
  ["/", "GET"], ["/api/news", "GET"], ["/api/reports", "GET"],
  ["/api/pulse", "GET"], ["/api/collect", "POST"],
]);

// The named entrypoint is reachable only over the service binding, not via workers.dev.
export class QuantNews extends WorkerEntrypoint {
  async fetch(request) {
    const url = new URL(request.url);
    const method = paths.get(url.pathname);
    if (!method || request.method !== method) {
      return new Response(null, { status: method ? 405 : 404 });
    }
    const response = await core.fetch(request, this.env);
    if (url.pathname !== "/" || !response.ok) return response;
    // The existing page uses a small, fixed collection of absolute API literals.
    const page = (await response.text()).replaceAll("'/api/", "'/global-news/api/");
    return new Response(page, response);
  }
}

export default {
  scheduled(controller, env, ctx) { return core.scheduled(controller, env, ctx); },
  fetch(request, env) {
    const path = new URL(request.url).pathname;
    // Deliberately opt in only after integrated production and collector checks.
    if (env.QUANT_ONLY_NEWS === "1" && !(path === "/api/ingest" && request.method === "POST")) {
      if (path === "/" && request.method === "GET") {
        return Response.redirect("https://quant-platform.jackiet-fan.workers.dev/", 302);
      }
      return new Response(null, { status: 404, headers: { "Cache-Control": "no-store" } });
    }
    return core.fetch(request, env);
  },
};
